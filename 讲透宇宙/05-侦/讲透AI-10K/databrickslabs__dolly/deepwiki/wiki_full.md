# Page: Overview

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

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the architecture of the Dolly model, specifically focusing on the dolly-v2-12b variant and how it builds upon the EleutherAI Pythia model foundation. It covers the model's structural components, parameters, and architectural design. For information about training the model, see [Training System](#2), and for information about running inference with the model, see [Inference System](#4).

## Model Overview

Dolly-v2-12b is an instruction-following large language model (LLM) created by Databricks that is built by fine-tuning EleutherAI's Pythia-12b model on the databricks-dolly-15k dataset. The model is designed to follow natural language instructions across various capability domains including brainstorming, classification, closed QA, generation, information extraction, open QA, and summarization.

```mermaid
graph LR
    subgraph "Model Lineage"
        A["EleutherAI Pythia-12b"] -->|"Instruction Fine-tuning"| B["Dolly-v2-12b"]
    end
    
    subgraph "Fine-tuning Data"
        C["databricks-dolly-15k"] -->|"Instruction-Response Pairs"| B
    end
```

Sources: [README.md:3-8](), [README.md:16-18]()

## Base Model Architecture

The Dolly model family is derived from EleutherAI's Pythia models, which are decoder-only transformer language models inspired by the GPT architecture. The base Pythia-12b model has the following characteristics:

- 12 billion parameters
- Decoder-only transformer architecture
- Trained on The Pile dataset (similar to other GPT-style models)
- Pre-trained with a causal language modeling objective (predicting the next token)

```mermaid
graph TD
    subgraph "Pythia Base Architecture"
        A["Input Tokens"] --> B["Embedding Layer"]
        B --> C["Transformer Decoder Blocks (N layers)"]
        C --> D["Layer Normalization"]
        D --> E["Linear Output Layer"]
        E --> F["Final Output Probabilities"]
    end

    subgraph "Transformer Decoder Block"
        G["Self-Attention"] --> H["Feed Forward Network"]
        G --> I["Layer Normalization"]
        I --> H
        H --> J["Layer Normalization"]
    end
```

Sources: [README.md:16-18]()

## Dolly Model Variants

The Dolly model family includes multiple variants of different sizes:

| Model Name | Parameters | Base Model | Description |
|------------|------------|------------|-------------|
| dolly-v2-12b | 12 billion | pythia-12b | The largest and most capable model in the family |
| dolly-v2-7b | 7 billion | pythia-6.9b | Medium-sized model with good performance-efficiency balance |
| dolly-v2-3b | 3 billion | pythia-2.8b | Smaller model for more resource-constrained environments |

All Dolly models share the same general architecture, differing primarily in the number of parameters, which affects the number of layers and hidden dimensions in the transformer architecture.

Sources: [README.md:75-77]()

## Instruction Tuning Architecture

Dolly models are created through instruction fine-tuning of Pythia base models. This process involves:

1. Starting with a pre-trained Pythia model
2. Fine-tuning on the databricks-dolly-15k dataset containing instruction-response pairs
3. Using specific prompt formatting templates to structure the input for the model
4. Optimizing the model parameters to minimize the difference between its output and the human-written responses

```mermaid
flowchart LR
    subgraph "Instruction Fine-tuning Pipeline"
        A["Pythia Pre-trained Model"] --> B["Format Instructions using Templates"]
        C["databricks-dolly-15k Dataset"] --> B
        B --> D["Train Model to Generate Responses"]
        D --> E["Dolly-v2 Instruction-tuned Model"]
    end
    
    subgraph "Prompt Formats"
        F["PROMPT_NO_INPUT_FORMAT\n(Instructions Only)"] --> B
        G["PROMPT_WITH_INPUT_FORMAT\n(Instructions + Context)"] --> B
    end
```

Sources: [README.md:4-8]()

## Technical Implementation

The Dolly model is implemented using the Hugging Face Transformers library. The model is accessible through the Hugging Face model hub and can be loaded using standard Transformers APIs:

```mermaid
graph TD
    subgraph "Model Implementation Architecture"
        A["HuggingFace Transformers Library"] --> B["AutoModelForCausalLM"]
        B --> C["Dolly-v2-12b Model"]
        A --> D["AutoTokenizer"]
        D --> E["Dolly-v2-12b Tokenizer"]
        C & E --> F["InstructionTextGenerationPipeline"]
        F --> G["Generated Responses"]
    end
```

Sources: [README.md:56-61]()

## Memory and Precision Configurations

Depending on the hardware used, Dolly models can be loaded and run with different precision configurations that affect memory usage and performance:

| GPU Type | Model Size | Recommended Configuration | Notes |
|----------|------------|---------------------------|-------|
| A100 | 12B | BF16 precision | Default configuration, best performance |
| A10 | 12B | 8-bit quantization + CPU offloading | Reduced memory usage with slight quality impact |
| A10 | 6.9B/2.8B | Default configuration | Works without special settings |
| V100 | All sizes | FP16 precision | Required for compatibility |

These configurations are particularly important for both inference and training scenarios, as they determine the hardware requirements for using the model.

```mermaid
flowchart TD
    A["Hardware Selection"] --> B{"GPU Type"}
    B -->|"A100 GPUs"| C["BF16 Precision"]
    B -->|"A10 GPUs"| D["8-bit Quantization for 12B\nNormal config for smaller models"]
    B -->|"V100 GPUs"| E["FP16 Precision"]
    
    C & D & E --> F["Dolly Model Loading"]
    F --> G["Inference or Training"]
```

Sources: [README.md:69-86](), [README.md:102-138]()

## Relationship to Training System

The model architecture interfaces with the training system through specific configuration files optimized for different GPU types:

```mermaid
flowchart LR
    subgraph "Model Architecture Integration with Training"
        A["Dolly Model Architecture"] --> B["DeepSpeed Configuration"]
        B --> C["a100_config.json"]
        B --> D["a10_config.json"]
        B --> E["v100_config.json"]
        C & D & E --> F["train_dolly.py"]
        F --> G["Fine-tuned Dolly Model"]
    end
```

Sources: [README.md:88-93](), [README.md:102-138]()

## Capabilities and Limitations

The Dolly model architecture inherits strengths and limitations from both its base architecture (Pythia) and its fine-tuning process:

| Capabilities | Limitations |
|--------------|-------------|
| Instruction following | Struggles with syntactically complex prompts |
| Text generation | Limited mathematical operations |
| Question answering | Factual errors possible |
| Summarization | Difficulty with dates and times |
| Brainstorming | Potential for hallucination |
| Classification | Limited stylistic mimicry |
| Information extraction | No sense of humor |

These capabilities and limitations are directly related to the model architecture, the size of the model, and the nature of the instruction tuning process.

Sources: [README.md:22-31]()

## Code Implementation References

The model architecture is primarily implemented through the Hugging Face Transformers library, with the training process orchestrated through the train_dolly.py script and its supporting modules:

```mermaid
graph TD
    subgraph "Code Implementation"
        A["train_dolly.py"] --> B["training.trainer"]
        A --> C["training.generate"]
        A --> D["training.consts"]
        B & C --> E["transformers Library"]
        E --> F["Pythia Base Model"]
        E --> G["Dolly-v2 Model"]
    end
```

This architecture highlights how the codebase interfaces with the model through the Transformers library, with specialized modules handling training and generation functionality.

Sources: [README.md:56-67]()

---

# Page: Installation & Requirements

# Installation & Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [run_pytest.sh](run_pytest.sh)

</details>



This page documents the installation process and system requirements for the Dolly repository, which is used for fine-tuning large language models (LLMs) for instruction following. This guide covers dependencies, hardware configurations, and setup procedures for both training and inference. For information about the model architecture, see [Model Architecture](#1.1), and for details on the training system, refer to [Training System](#2).

## System Requirements

### Hardware Requirements

Dolly has different hardware requirements depending on the model size and whether you're training or performing inference:

```mermaid
flowchart LR
    A["Hardware Requirements"] --> B["Training"]
    A --> C["Inference"]
    
    B --> D["A100 GPUs"]
    B --> E["A10 GPUs"]
    B --> F["V100 GPUs"]
    
    D --> G["All model sizes (recommended)"]
    E --> H["6.9B and 2.8B models"]
    F --> I["6.9B and 2.8B models with modifications"]
    
    C --> J["A100 GPUs: All models"]
    C --> K["A10 GPUs: All models (8-bit for 12B)"]
    C --> L["V100 GPUs: All models (FP16)"]
```

#### Memory Requirements by Model Size and Hardware:

| Model Size | A100 (40/80GB) | A10 (24GB) | V100 (16/32GB) |
|------------|----------------|------------|----------------|
| 12B        | ✅ Full precision | ⚠️ 8-bit quantization needed | ⚠️ Limited functionality |
| 6.9B       | ✅ Full precision | ✅ Full precision | ✅ FP16 precision |
| 2.8B       | ✅ Full precision | ✅ Full precision | ✅ FP16 precision |

Sources: [README.md:69-86](), [README.md:94-139]()

### Software Dependencies

Dolly requires the following key Python packages:

```mermaid
graph TD
    A["Software Dependencies"] --> B["Core Dependencies"]
    A --> C["Development Dependencies"]
    
    B --> D["transformers (≥4.28.1, <5)"]
    B --> E["torch (≥1.13.1, <2)"]
    B --> F["deepspeed (≥0.8.3, <0.9)"]
    B --> G["datasets (≥2.10.0, <3)"]
    B --> H["accelerate (≥0.16.0, <1)"]
    B --> I["click (≥8.0.4, <9)"]
    B --> J["langchain (≥0.0.139)"]
    
    C --> K["pytest (==7.1.2)"]
    C --> L["pytest-cov (==3.0.0)"]
    C --> M["torchvision (==0.14.1)"]
    
    D -.-> N["Used by train_dolly.py for model loading"]
    E -.-> O["Used for tensor operations"]
    F -.-> P["Used for distributed training"]
    G -.-> Q["Used to load Dolly-15k dataset"]
```

Sources: [requirements.txt:1-7](), [requirements_dev.txt:1-4]()

## Installation Process

### Basic Installation

To install Dolly for training or inference:

1. Clone the repository
   ```bash
   git clone https://github.com/databrickslabs/dolly.git
   cd dolly
   ```

2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

3. For Databricks users:
   - Add the `dolly` repo under Repos (URL: `https://github.com/databrickslabs/dolly.git`)
   - Use a `13.x ML (includes Apache Spark 3.4.0, GPU, Scala 2.12)` or later cluster

Sources: [README.md:89-92]()

### Development Environment Setup

For local development and testing:

1. Set up Python environment (version 3.8.13 recommended)
   ```bash
   pyenv local 3.8.13
   python -m venv .venv
   . .venv/bin/activate
   ```

2. Install development dependencies
   ```bash
   pip install -r requirements_dev.txt
   ```

3. Run tests
   ```bash
   ./run_pytest.sh
   ```

Sources: [README.md:142-149](), [run_pytest.sh:1-10]()

## Hardware-Specific Configurations

Dolly provides different configuration files optimized for various GPU types:

```mermaid
flowchart TD
    A["Hardware Configurations"] --> B["a100_config.json"]
    A --> C["a10_config.json"]
    A --> D["v100_config.json"]
    
    B --> E["BF16 Precision"]
    B --> F["Default batch sizes"]
    
    C --> G["8-bit quantization for 12B model"]
    C --> H["CPU offloading for optimizers"]
    C --> I["Reduced batch sizes"]
    
    D --> J["FP16 Precision"]
    D --> K["CPU offloading for optimizers"]
    D --> L["Smallest batch sizes"]
    
    E -.-> M["train_dolly.py uses these settings"]
    G -.-> M
    J -.-> M
```

Sources: [README.md:94-139]()

### A100 GPU Configuration

- Preferred configuration for all model sizes
- BF16 precision for optimal training
- Example inference setup:
  ```python
  from transformers import pipeline
  import torch
  
  instruct_pipeline = pipeline(model="databricks/dolly-v2-12b", 
                              torch_dtype=torch.bfloat16, 
                              trust_remote_code=True, 
                              device_map="auto")
  ```

Sources: [README.md:106-111](), [README.md:56-61]()

### A10 GPU Configuration

- Suitable for 6.9B and 2.8B parameter models
- For 12B model:
  - Requires 8-bit quantization for inference
  - Uses CPU offloading during training
  - Reduced batch sizes (set to 3)
- Example inference setup for 12B model on A10:
  ```python
  # Install bitsandbytes package first
  from transformers import pipeline
  import torch
  
  instruct_pipeline = pipeline(model="databricks/dolly-v2-12b", 
                              torch_dtype=torch.bfloat16,
                              trust_remote_code=True, 
                              device_map="auto",
                              model_kwargs={'load_in_8bit': True})
  ```

Sources: [README.md:112-128](), [README.md:74-81]()

### V100 GPU Configuration

- Works with 6.9B and 2.8B parameter models
- Limited functionality for 12B model
- Always uses FP16 precision instead of BF16
- Employs CPU offloading during training
- Uses reduced batch sizes (set to 3)
- Example inference setup:
  ```python
  from transformers import pipeline
  import torch
  
  instruct_pipeline = pipeline(model="databricks/dolly-v2-12b", 
                              torch_dtype=torch.float16,  # Note: float16 not bfloat16
                              trust_remote_code=True, 
                              device_map="auto")
  ```

Sources: [README.md:129-139](), [README.md:82-86]()

## Training Configuration System

```mermaid
flowchart LR
    A["train_dolly.py"] --> B["GPU Configuration Selection"]
    B --> C["a100_config.json"]
    B --> D["a10_config.json"] 
    B --> E["v100_config.json"]
    
    C & D & E --> F["DeepSpeed Configuration"]
    F --> G["Zero Optimizer Settings"]
    F --> H["Precision Settings"]
    F --> I["Batch Size Settings"]
    
    G --> J["ZeRO Stage 3"]
    G --> K["CPU Offloading (A10/V100)"]
    
    H --> L["BF16 (A100)"]
    H --> M["FP16 (V100)"]
    
    A --> N["Install Dependencies"]
    A --> O["Training Parameters"]
    N & O & F --> P["Training Process"]
```

Sources: [README.md:94-139]()

## Verification and Testing

After installation, you can verify your setup by:

1. Running the unit tests (for developers):
   ```bash
   ./run_pytest.sh
   ```

2. Testing basic model inference:
   ```python
   from transformers import pipeline
   import torch
   
   # Adjust parameters based on your GPU type (see above sections)
   instruct_pipeline = pipeline(model="databricks/dolly-v2-12b", 
                               torch_dtype=torch.bfloat16, 
                               trust_remote_code=True, 
                               device_map="auto")
   
   # Test with a simple instruction
   response = instruct_pipeline("Explain to me the difference between nuclear fission and fusion.")
   print(response)
   ```

Sources: [README.md:50-68](), [run_pytest.sh:1-10]()

## Common Issues and Troubleshooting

- **Out of Memory Errors**: 
  - For 12B models on A10s, ensure you're using 8-bit quantization
  - For V100s, always use FP16 precision
  - Reduce batch sizes if needed
  
- **Missing Dependencies**: 
  - For A10 with 8-bit quantization, ensure `bitsandbytes` package is installed
  
- **GPU Not Found**: 
  - Verify CUDA installation and visibility to PyTorch
  - Check that the selected hardware configuration matches your actual GPU

Sources: [README.md:69-86](), [README.md:94-139]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_dolly.py](train_dolly.py)
- [training/trainer.py](training/trainer.py)

</details>



## Purpose and Scope

The Training System in the Dolly repository provides a complete pipeline for fine-tuning large language models (specifically EleutherAI's Pythia models) on instruction-following data. This system handles the entire process from data preparation through model training to evaluation and saving of the fine-tuned model.

For information about using the trained models for inference, see the [Inference System](#4) page. For details about hardware-specific configurations, see the [Hardware Configurations](#3) page.

## System Architecture Overview

The training system consists of a main script (`train_dolly.py`) that orchestrates the training process, and a core training module (`training/trainer.py`) that implements the training logic. The system is designed to work with different GPU types (A100, A10, V100) and uses DeepSpeed for distributed training.

```mermaid
flowchart TD
    A["train_dolly.py"] --> B["Configuration Setup"]
    B --> C["Hardware Configuration"]
    C --> D["DeepSpeed Config Files"]
    B --> E["Training Parameters"]
    D & E --> F["training.trainer.train()"]
    F --> G["load_model()"]
    F --> H["load_training_dataset()"]
    G & H --> I["Trainer.train()"]
    I --> J["trainer.save_model()"]
    J --> K["generate_response()"]
```

Sources: [train_dolly.py:57-202](), [training/trainer.py:182-288]()

## Data Flow

The following diagram illustrates how data flows through the training system:

```mermaid
flowchart LR
    A["databricks-dolly-15k Dataset"] --> B["load_training_dataset()"]
    B --> C["PROMPT_WITH_INPUT_FORMAT/PROMPT_NO_INPUT_FORMAT"]
    C --> D["preprocess_dataset()"]
    D --> E["preprocess_batch()"]
    E --> F["tokenizer()"]
    F --> G["Dataset.train_test_split()"]
    G --> H["DataCollatorForCompletionOnlyLM"]
    H --> I["Trainer"]
    I --> J["train()"]
```

Sources: [training/trainer.py:88-117](), [training/trainer.py:148-179](), [training/trainer.py:224-230]()

## Core Components

### 1. Train Script

The `train_dolly.py` script is the entry point for the training system. It handles:
- Configuration setup and parameter processing
- GPU hardware selection and configuration
- DeepSpeed configuration selection
- Training launch
- Model loading and testing after training

```mermaid
flowchart TD
    A["train_dolly.py"] --> B["Parse Parameters"]
    B --> C["Set Output Directories"]
    C --> D["Select GPU Configuration"]
    D --> E["Configure Batch Size"]
    E --> F["Launch DeepSpeed"]
    F --> G["training.trainer Module"]
    G --> H["Generate Test Responses"]
```

Sources: [train_dolly.py:57-77](), [train_dolly.py:121-132](), [train_dolly.py:155-171]()

### 2. Trainer Module

The `training/trainer.py` module contains the core training logic:
- Dataset loading and preprocessing
- Model and tokenizer loading and configuration
- Training execution with DeepSpeed integration
- Model evaluation and saving

```mermaid
flowchart TD
    A["training.trainer"] --> B["load_training_dataset()"]
    A --> C["load_tokenizer()"]
    A --> D["load_model()"]
    A --> E["preprocess_dataset()"]
    A --> F["train()"]
    B & C & D & E --> F
    F --> G["Trainer.train()"]
    G --> H["Trainer.save_model()"]
```

Sources: [training/trainer.py:88-117](), [training/trainer.py:120-145](), [training/trainer.py:182-288]()

### 3. Data Preparation

The system processes the training data in several steps:

```mermaid
flowchart LR
    A["databricks-dolly-15k"] --> B["load_training_dataset()"]
    B --> C["Format with Templates"]
    C --> D["Add Text Field"]
    D --> E["preprocess_dataset()"]
    E --> F["Tokenization"]
    F --> G["Filter Truncated Records"]
    G --> H["Dataset Shuffle"]
    H --> I["Train/Test Split"]
```

Sources: [training/trainer.py:88-117](), [training/trainer.py:148-179]()

The system uses different prompt formats for instructions with and without input context:

| Format Type | Template | Usage |
|-------------|----------|-------|
| No Input    | `PROMPT_NO_INPUT_FORMAT` | For instructions without additional context |
| With Input  | `PROMPT_WITH_INPUT_FORMAT` | For instructions with additional context |

Sources: [training/trainer.py:98-116]()

### 4. Custom Data Collator

The system uses a custom data collator that ensures the model is only trained to predict the response part of the prompt:

```mermaid
flowchart TD
    A["DataCollatorForCompletionOnlyLM"] --> B["Inherit from DataCollatorForLanguageModeling"]
    B --> C["Override torch_call()"]
    C --> D["Find response_token_ids"]
    D --> E["Mask tokens before response"]
    E --> F["Return modified batch"]
```

Sources: [training/trainer.py:48-77]()

The data collator works by:
1. Finding the starting position of the response token in each input sequence
2. Setting the loss mask (`labels`) to `-100` for all tokens before the response
3. This ensures the model is only trained to predict the tokens in the response, not the instruction or input

### 5. DeepSpeed Integration

The system uses DeepSpeed for distributed training:

```mermaid
flowchart LR
    A["GPU Selection"] --> B{"gpu_family"}
    B -->|"a100"| C["a100_config.json"]
    B -->|"a10"| D["a10_config.json"]
    B -->|"v100"| E["v100_config.json"]
    C & D & E --> F["deepspeed Command"]
    F --> G["training.trainer Module"]
    G --> H["TrainingArguments.deepspeed"]
```

Sources: [train_dolly.py:121-132](), [train_dolly.py:155-171](), [training/trainer.py:242-265]()

The DeepSpeed configuration includes:
- ZeRO optimization for memory efficiency
- Precision format (BF16, FP16) based on GPU family
- Gradient accumulation settings
- Optimizer settings

## Training Parameters and Configuration

The system supports numerous training parameters and configuration options:

| Parameter | Description | Default | Source |
|-----------|-------------|---------|--------|
| `input_model` | Pretrained model to fine-tune | `EleutherAI/pythia-12b` | [train_dolly.py:70-73]() |
| `num_gpus` | Number of GPUs to use | Auto-detected | [train_dolly.py:74]() |
| `local_training_root` | Local directory for training outputs | `/local_disk0/dolly_training` | [train_dolly.py:96-104]() |
| `dbfs_output_root` | DBFS directory for outputs | `/dbfs/dolly_training` | [train_dolly.py:106-108]() |
| `gpu_family` | GPU type (a100, a10, v100) | `a100` | [train_dolly.py:78]() |
| `epochs` | Number of training epochs | 2 | [train_dolly.py:159]() |
| `batch_size` | Per-device batch size | GPU-dependent | [train_dolly.py:127-132]() |
| `lr` | Learning rate | 5e-6 | [train_dolly.py:170]() |
| `bf16` | Whether to use BF16 precision | GPU-dependent | [train_dolly.py:141-144]() |

Sources: [train_dolly.py:57-77](), [training/trainer.py:291-323]()

## Hardware-Specific Configurations

The system has specialized configurations for different GPU types:

| GPU Type | Configuration File | Batch Size | Precision | Other Settings |
|----------|-------------------|------------|-----------|----------------|
| A100 | `a100_config.json` | 6 | BF16 | ZeRO Stage 3 |
| A10 | `a10_config.json` | 4 | BF16 | ZeRO Stage 3, 8-bit quantization |
| V100 | `v100_config.json` | 3 | FP16 | ZeRO Stage 3, CPU offloading |

Sources: [train_dolly.py:121-144]()

## Training Process Flow

The end-to-end training process follows these steps:

```mermaid
flowchart TD
    A["train_dolly.py (Main Script)"] --> B["Parse Parameters"]
    B --> C["Select GPU Config"]
    C --> D["Configure Batch Size"]
    D --> E["Launch DeepSpeed"]
    E --> F["training.trainer.train()"]
    F --> G["Set Seed"]
    G --> H["Load Model & Tokenizer"]
    H --> I["Preprocess Dataset"]
    I --> J["Create Train/Test Split"]
    J --> K["Create DataCollator"]
    K --> L["Set TrainingArguments"]
    L --> M["Initialize Trainer"]
    M --> N["Execute Trainer.train()"]
    N --> O["Save Model"]
    O --> P["Load Model for Testing"]
    P --> Q["Generate Sample Responses"]
```

Sources: [train_dolly.py:155-202](), [training/trainer.py:182-288]()

## Key Algorithm: Completion-Only Language Modeling

One of the most important technical aspects of the training system is the implementation of completion-only language modeling through the custom `DataCollatorForCompletionOnlyLM` class. This approach ensures the model is only trained to predict the response part of the prompt, not the instruction itself.

When processing each batch, the collator:

1. Takes a batch of tokenized examples
2. Identifies where the response starts in each sequence by finding the `RESPONSE_KEY_NL` token
3. Sets all label values before this token to `-100`, which tells PyTorch to ignore these tokens in the loss calculation
4. This forces the model to learn only to predict the response tokens, not the instruction tokens

This technique is crucial for instruction tuning as it allows the model to focus exclusively on generating appropriate responses to instructions rather than learning to repeat the instructions themselves.

Sources: [training/trainer.py:48-77]()

## Using the Training System

To use the training system, you can run the `train_dolly.py` script in a Databricks notebook or as a standalone script with DeepSpeed:

```bash
deepspeed --num_gpus=8 \
    --module training.trainer \
    --input-model EleutherAI/pythia-12b \
    --deepspeed config/a100_config.json \
    --epochs 2 \
    --local-output-dir /path/to/output \
    --dbfs-output-dir /dbfs/path/to/output \
    --per-device-train-batch-size 6 \
    --per-device-eval-batch-size 6 \
    --logging-steps 10 \
    --save-steps 200 \
    --eval-steps 50 \
    --warmup-steps 50 \
    --lr 5e-6 \
    --bf16 true
```

Source: [train_dolly.py:155-171]()

The training system will:
1. Load the specified pretrained model
2. Fine-tune it on the databricks-dolly-15k dataset
3. Save checkpoints during training
4. Save the final model to the specified output directories
5. Load the model for testing and generate sample responses

For more information on the specific training script parameters, see the [Training Script](#2.1) page. For details about the training dataset, see the [Training Data](#2.3) page.

---

# Page: Training Script

# Training Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_dolly.py](train_dolly.py)

</details>



## Purpose and Overview

This document details the main training script (`train_dolly.py`) that orchestrates the fine-tuning of language models in the Dolly system. The script serves as the primary entry point for launching model training with DeepSpeed, handling configuration, parameter management, and the execution of the training process. For details about the actual training logic implementation, see [Trainer Module](#2.2).

The training script fine-tunes EleutherAI Pythia models (such as pythia-2.8b, pythia-6.9b, or pythia-12b) on the databricks-dolly-15k dataset to create instruction-following language models.

## Script Components and Flow

The training script consists of several key components that work together to set up and execute the training process:

```mermaid
flowchart TD
    A["train_dolly.py"] --> B["Parameter Management"]
    A --> C["Directory Configuration"]
    A --> D["Hardware Configuration"]
    A --> E["DeepSpeed Execution"]
    A --> F["Model Testing"]
    
    B --> B1["Widget Parameters"]
    B --> B2["Environment Variables"]
    
    C --> C1["Local Training Path"]
    C --> C2["DBFS Output Path"]
    C --> C3["Checkpoint Directory"]
    
    D --> D1["GPU Family Detection"]
    D --> D2["Config File Selection"]
    D --> D3["Batch Size Configuration"]
    
    E --> E1["DeepSpeed Command"]
    E --> E2["Training Module Call"]
    
    F --> F1["Model Loading"]
    F --> F2["Response Generation"]
    
    D1 -->|"Selects"| D2
    D1 -->|"Determines"| D3
    E1 -->|"Executes"| E2
    B1 & C3 & D2 & D3 -->|"Feed into"| E1
```

Sources: [train_dolly.py:57-145](), [train_dolly.py:155-171](), [train_dolly.py:175-202]()

## Parameter Management System

The script uses Databricks widgets to collect user inputs for various training parameters. These parameters control the training process, model selection, and hardware configuration.

### Key Parameters

| Parameter | Description | Default/Example |
|-----------|-------------|----------------|
| `input_model` | Base model to fine-tune | EleutherAI/pythia-6.9b |
| `num_gpus` | Number of GPUs to use | Optional |
| `local_training_root` | Local directory for training | /local_disk0/dolly_training |
| `dbfs_output_root` | DBFS output directory | /dbfs/dolly_training |
| `experiment_id` | Custom identifier for the experiment | Optional |
| `gpu_family` | GPU type for optimization | a100, a10, or v100 |

Sources: [train_dolly.py:73-78](), [train_dolly.py:85-90]()

### Parameter Flow and Configuration

```mermaid
flowchart TD
    A["User Input via Widgets"] --> B["Parameter Processing"]
    B --> C["Directory Setup"]
    B --> D["Hardware Configuration"]
    B --> E["DeepSpeed Parameters"]
    
    C --> C1["local_output_dir"]
    C --> C2["dbfs_output_dir"]
    C --> C3["tensorboard_display_dir"]
    
    D --> D1["GPU Family Detection"]
    D1 -->|"a100"| D2["BF16 + Batch Size 6"]
    D1 -->|"a10"| D3["BF16 + Batch Size 4"]
    D1 -->|"v100"| D4["FP16 + Batch Size 3"]
    
    D1 --> D5["Config File Selection"]
    D5 --> D6["a100_config.json/a10_config.json/v100_config.json"]
    
    E --> E1["DeepSpeed Command Construction"]
    
    C1 & C2 & C3 & D2 & D3 & D4 & D6 --> E1
    E1 --> F["Training Execution"]
```

Sources: [train_dolly.py:92-126](), [train_dolly.py:127-144]()

## Directory Configuration

The script sets up several directories for training outputs and checkpoints:

1. **Local Training Root**: Used for storing checkpoints and intermediate files
   - Default: `/local_disk0/dolly_training` or `~/dolly_training`

2. **DBFS Output Root**: Used for storing persistent model outputs
   - Default: `/dbfs/dolly_training`

3. **Checkpoint Directory**: Named with model name and timestamp
   - Format: `dolly__[experiment_id]__YYYY-MM-DDTHH:MM:SS`

4. **TensorBoard Directory**: For visualizing training metrics
   - Located at `{local_output_dir}/runs`

Sources: [train_dolly.py:92-119]()

## Hardware Configuration

The script automatically configures training parameters based on the selected GPU family:

### GPU-Specific Settings

| GPU Family | Batch Size | Precision | Config File |
|------------|------------|-----------|------------|
| a100 | 6 | BF16 | a100_config.json |
| a10 | 4 | BF16 | a10_config.json |
| v100 | 3 | FP16 | v100_config.json |

The configuration files contain DeepSpeed-specific settings optimized for each GPU type, including ZeRO optimization stages, offloading parameters, and precision settings.

Sources: [train_dolly.py:122-144]()

## Training Execution

The script launches the training process using DeepSpeed, passing the configured parameters to the training module.

### DeepSpeed Command Structure

```
deepspeed [num_gpus_flag] \
    --module training.trainer \
    --input-model {input_model} \
    --deepspeed {deepspeed_config} \
    --epochs 2 \
    --local-output-dir {local_output_dir} \
    --dbfs-output-dir {dbfs_output_dir} \
    --per-device-train-batch-size {batch_size} \
    --per-device-eval-batch-size {batch_size} \
    --logging-steps 10 \
    --save-steps 200 \
    --save-total-limit 20 \
    --eval-steps 50 \
    --warmup-steps 50 \
    --test-size 200 \
    --lr 5e-6 \
    --bf16 {true/false}
```

This command invokes the `training.trainer` module with the specified parameters, which handles the actual training logic.

Sources: [train_dolly.py:155-171]()

## Training Data Flow

The training script orchestrates the flow of data and models throughout the training process:

```mermaid
flowchart LR
    A["EleutherAI/pythia Models"] --> B["train_dolly.py"]
    C["databricks-dolly-15k Dataset"] --> D["training.trainer Module"]
    
    B -->|"Configures & Launches"| D
    D -->|"Fine-tunes"| E["Trained Dolly Model"]
    E -->|"Saved to"| F["dbfs_output_dir"]
    
    G["DeepSpeed"] -->|"Accelerates"| D
    H["TensorBoard"] -->|"Monitors"| D
    
    B -->|"Loads"| I["training.generate"]
    F -->|"Loaded by"| I
    I -->|"Tests"| J["Example Generations"]
```

Sources: [train_dolly.py:65-71](), [train_dolly.py:155-171](), [train_dolly.py:175-202]()

## Model Testing

After training, the script demonstrates the capabilities of the fine-tuned model by:

1. Loading the model and tokenizer using `load_model_tokenizer_for_generate` from the `training.generate` module
2. Setting appropriate pipeline parameters based on GPU family
3. Generating responses for a set of example instructions

Example instructions include:
- Writing a love letter
- Creating an announcement tweet
- Drafting an advertisement
- Explaining scientific concepts
- Creating a book recommendation list

Sources: [train_dolly.py:175-202]()

## Integration with Dolly System Components

The training script serves as a central orchestrator in the Dolly system, connecting various components:

```mermaid
flowchart TD
    A["train_dolly.py"] --> B["training.trainer"]
    A --> C["training.generate"]
    A --> D["training.consts"]
    
    E["Config Files"] -->|"a100/a10/v100_config.json"| A
    
    B -->|"Uses"| F["Transformers Library"]
    B -->|"Loads"| G["databricks-dolly-15k"]
    
    A -->|"Configures"| H["DeepSpeed"]
    H -->|"Accelerates"| B
    
    A -->|"Configures"| I["TensorBoard"]
    I -->|"Monitors"| B
    
    C -->|"Loads"| J["Trained Model"]
    B -->|"Produces"| J
    
    K["GPU Hardware"] -->|"Determines"| E
```

Sources: [train_dolly.py:65-71](), [train_dolly.py:122-144](), [train_dolly.py:155-171](), [train_dolly.py:175-177]()

## Running the Training Script

The training script is designed to be run within a Databricks notebook environment. The process involves:

1. Setting parameters via widgets
2. Installing necessary NVIDIA libraries
3. Installing Python requirements
4. Configuring logging and directories
5. Launching the training process with DeepSpeed
6. Testing the trained model with example prompts

Since this is a notebook-based script, users typically do not need to run it from the command line but instead execute the cells in sequence within the Databricks environment.

Sources: [train_dolly.py:32-45](), [train_dolly.py:48](), [train_dolly.py:57-64](), [train_dolly.py:155-171](), [train_dolly.py:175-202]()

---

# Page: Trainer Module

# Trainer Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/trainer.py](training/trainer.py)

</details>



## Purpose and Scope

The Trainer Module is the core component of the Dolly training system that implements the fine-tuning logic for instruction-following language models. This module encapsulates the entire training pipeline, from data loading and preprocessing to model configuration and training execution. It provides the underlying infrastructure to efficiently fine-tune EleutherAI's Pythia models using the databricks-dolly-15k dataset.

For information about the main training script that uses this module, see [Training Script](#2.1). For details about the training data format, see [Training Data](#2.3).

## Module Overview

The Trainer Module is implemented in [training/trainer.py]() and contains all the necessary components to:

1. Load and preprocess the instruction-tuning dataset
2. Configure and load the base language model and tokenizer
3. Prepare the data for training using custom collation strategies
4. Execute the training process with DeepSpeed integration
5. Save and evaluate the resulting model

The module is designed to support different hardware configurations and model sizes, with optimizations for memory efficiency and training speed.

```mermaid
flowchart TB
    subgraph "Trainer Module Components"
        A["Data Loading & Preprocessing"]
        B["Model & Tokenizer Initialization"]
        C["Custom Data Collation"]
        D["Training Execution"]
        E["Model Evaluation & Saving"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

Sources: [training/trainer.py:88-179](), [training/trainer.py:182-288]()

## Key Components

The Trainer Module consists of several key components that work together to enable efficient fine-tuning of language models.

### Custom Data Collator

The `DataCollatorForCompletionOnlyLM` class extends Hugging Face's `DataCollatorForLanguageModeling` to implement a custom data collation strategy specifically designed for instruction tuning.

```mermaid
classDiagram
    class DataCollatorForLanguageModeling {
        +torch_call(examples)
    }
    class DataCollatorForCompletionOnlyLM {
        +torch_call(examples)
    }
    DataCollatorForLanguageModeling <|-- DataCollatorForCompletionOnlyLM
    
    note for DataCollatorForCompletionOnlyLM "Makes loss function ignore tokens\nbefore the response section"
```

This custom collator is critical for instruction tuning as it modifies the loss calculation to only consider the response part of the prompt-response pair. It sets the loss weight to -100 (which is ignored by PyTorch's loss functions) for all tokens up through the response key, ensuring the model is trained only on generating the response and not on regurgitating the instruction.

Sources: [training/trainer.py:48-77]()

### Data Processing Functions

The module includes several functions for data loading and preprocessing:

```mermaid
flowchart LR
    A["load_training_dataset()"] --> B["load_dataset()"]
    C["preprocess_dataset()"] --> A
    C --> D["preprocess_batch()"]
    E["get_model_tokenizer()"] --> F["load_tokenizer()"]
    E --> G["load_model()"]
```

These functions handle:
- Loading the dataset from Hugging Face's datasets library
- Formatting the instruction-response pairs with appropriate templates
- Tokenizing the formatted text
- Filtering out truncated records to ensure all examples have complete instruction-response pairs
- Shuffling the dataset for training

Sources: [training/trainer.py:80-178]()

### Training Function

The `train` function is the central orchestrator of the training process, handling:

1. Setting up the training environment (seed, device configuration)
2. Loading and preparing the model and tokenizer
3. Preprocessing the dataset
4. Configuring training parameters
5. Initializing the Hugging Face Trainer
6. Executing the training process
7. Saving the trained model

Sources: [training/trainer.py:182-288]()

## Data Flow Pipeline

The following diagram illustrates how data flows through the Trainer Module during the training process:

```mermaid
flowchart TD
    A["Dolly-15k Dataset"] --> B["load_training_dataset()"]
    B --> C["Format with Instruction Templates"]
    C --> D["preprocess_dataset()"]
    D --> E["Tokenization"]
    E --> F["Filter Truncated Records"]
    F --> G["Split into Train/Test Sets"]
    G --> H["Create DataCollator"]
    H --> I["Hugging Face Trainer"]
    
    J["Base Pythia Model"] --> K["load_model()"]
    L["load_tokenizer()"] --> M["Tokenizer Configuration"]
    K & M --> N["get_model_tokenizer()"]
    N --> I
    
    I --> O["Train Model"]
    O --> P["Save Model Checkpoints"]
    O --> Q["Evaluation"]
```

The process begins with loading the databricks-dolly-15k dataset, which contains instruction-response pairs. These pairs are formatted using templates (with or without context input), tokenized, and prepared for training. In parallel, the base Pythia model and its tokenizer are loaded and configured. The Hugging Face Trainer then handles the training process, including periodic evaluation and checkpoint saving.

Sources: [training/trainer.py:88-179](), [training/trainer.py:182-288]()

## Special Data Handling

A key aspect of the Trainer Module is its handling of instruction-response pairs, which requires special processing for effective instruction tuning.

### Prompt Formatting

The module uses predefined prompt formats from the `training.consts` module to structure the instruction-response pairs:

```mermaid
flowchart TD
    A["Raw Dataset Record"] --> B{"Has Context?"}
    B -->|Yes| C["Apply PROMPT_WITH_INPUT_FORMAT"]
    B -->|No| D["Apply PROMPT_NO_INPUT_FORMAT"]
    C & D --> E["Tokenize Formatted Text"]
    E --> F["Training Data"]
```

For instructions with additional context (input), the `PROMPT_WITH_INPUT_FORMAT` template is used. For instructions without context, the `PROMPT_NO_INPUT_FORMAT` template is applied. This ensures consistent formatting of the training data.

Sources: [training/trainer.py:93-116]()

### Response-Only Loss Calculation

The custom `DataCollatorForCompletionOnlyLM` implements a critical technique for instruction tuning:

```mermaid
flowchart LR
    A["Tokenized Examples"] --> B["Standard Collation"]
    B --> C["Find Response Token Start"]
    C --> D["Mask Pre-Response Tokens"]
    D --> E["Modified Labels Tensor"]
    E --> F["Training Batch"]
```

This technique ensures that during training, the loss calculation only considers the tokens in the response part of the instruction-response pair, effectively teaching the model to generate appropriate responses to given instructions rather than memorizing the entire prompt.

Sources: [training/trainer.py:48-77]()

## Integration with DeepSpeed and Training Parameters

The Trainer Module integrates with DeepSpeed for efficient distributed training and provides extensive configuration options for the training process.

```mermaid
flowchart TD
    A["Training Parameters"] --> B["TrainingArguments"]
    C["DeepSpeed Config"] --> B
    D["Hardware Settings"] --> B
    E["Model & Data"] --> F["Trainer Initialization"]
    B --> F
    F --> G["Execute Training"]
    G --> H["Save Model"]
```

Key configurable parameters include:
- Learning rate and batch sizes
- Number of training epochs
- Evaluation and checkpoint frequency
- Hardware optimization flags (bf16/fp16, gradient checkpointing)
- DeepSpeed configuration for distributed training

Sources: [training/trainer.py:241-265](), [training/trainer.py:269-276]()

## CLI Interface

The module provides a command-line interface using the Click library, making it easy to run training jobs with different parameters:

```mermaid
flowchart LR
    A["CLI Arguments"] --> B["main() Function"]
    B --> C["train() Function"]
    C --> D["Training Process"]
```

The CLI allows configuration of all important training parameters, including:
- Input and output model paths
- Training hyperparameters (learning rate, batch size, epochs)
- Hardware optimization settings
- Dataset selection

Sources: [training/trainer.py:291-322]()

## Technical Implementation Details

### Model Loading and Configuration

The module handles loading and configuring the base model and tokenizer, including:
- Adding special tokens for instruction tuning
- Configuring the tokenizer's padding behavior
- Determining the model's maximum sequence length
- Resizing token embeddings to accommodate new special tokens

The model loading process supports gradient checkpointing for memory efficiency, which is crucial when training large models on limited hardware.

Sources: [training/trainer.py:120-145]()

### Dataset Processing and Validation

The module implements several validation steps to ensure training quality:
- Verifying that all records have both instructions and responses
- Filtering out truncated records that would result in incomplete instruction-response pairs
- Shuffling the dataset with a fixed seed for reproducibility
- Splitting the dataset into training and evaluation sets

These steps help ensure consistent and high-quality training data for the instruction tuning process.

Sources: [training/trainer.py:148-179]()

## Usage in the Training Pipeline

The Trainer Module is used by the main training script to execute the instruction tuning process:

```mermaid
flowchart LR
    A["train_dolly.py"] --> B["GPU Configuration Selection"]
    B --> C["DeepSpeed Configuration"]
    C --> D["trainer.train() Function"]
    D --> E["Training Process"]
    E --> F["Saved Dolly Model"]
```

This integration allows the training script to focus on high-level configuration and orchestration, while the Trainer Module handles the technical details of the training process.

Sources: [training/trainer.py:182-288]()

---

# Page: Training Data

# Training Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)

</details>



This document details the training data used for instruction-tuning the Dolly models. It focuses on the databricks-dolly-15k dataset, its structure, how to access it, and how it's integrated into the training pipeline. For information about the training process itself, see [Trainer Module](#2.2). For details on how prompts are formatted during training, see [Prompt Formats](#2.4).

## Overview of databricks-dolly-15k

The databricks-dolly-15k dataset is the primary training data used for instruction-tuning the Dolly language models. This dataset contains approximately 15,000 records of instruction-response pairs specifically designed for fine-tuning language models to follow human instructions.

The dataset was originally included with the Dolly repository but has been moved to Hugging Face for easier distribution and access.

Sources: [data/README.md]()

## Dataset Structure and Contents

The databricks-dolly-15k dataset is stored in JSONL (JSON Lines) format, with each line representing a single instruction-response example. Each record in the dataset contains the following fields:

| Field | Description | Required |
|-------|-------------|----------|
| `instruction` | The instruction given to the model | Yes |
| `response` | The expected response from the model | Yes |
| `category` | The category or type of the instruction | Yes |
| `context` | Additional context for the instruction | No |

The dataset covers a variety of instruction categories, enabling the model to learn to respond to different types of instructions and tasks.

## Dataset in the Training Pipeline

### Data Flow Diagram

The following diagram illustrates how the databricks-dolly-15k dataset is used in the Dolly training pipeline:

```mermaid
flowchart LR
    A["HuggingFace\ndatabricks-dolly-15k"] --> B["training.trainer\nDataset Loading"]
    B --> C["Preprocessing & Formatting\n(training.consts)"]
    C --> D["Tokenization"]
    D --> E["DeepSpeed Training\n(train_dolly.py)"]
    
    F["EleutherAI\nPythia Base Model"] --> E
    E --> G["Dolly-v2 Model"]
```

Sources: [data/README.md]()

### Data Processing Details

This diagram shows how individual dataset records are processed for training:

```mermaid
flowchart TD
    A["Dataset Record"] --> B["instruction"]
    A --> C["response"]
    A --> D["context (optional)"]
    
    B --> E{"Has context?"}
    E -->|"No"| F["PROMPT_NO_INPUT_FORMAT"]
    E -->|"Yes"| G["PROMPT_WITH_INPUT_FORMAT"]
    D --> G
    
    F & G --> H["Formatted Prompt"]
    H --> I["Tokenized Input"]
    C --> J["Target Output"]
    
    I & J --> K["Training Sample"]
```

Sources: [data/README.md]()

## Accessing the Dataset

The databricks-dolly-15k dataset is hosted on Hugging Face and can be accessed in several ways:

1. Using the Hugging Face `datasets` library:
```python
from datasets import load_dataset
dataset = load_dataset("databricks/databricks-dolly-15k")
```

2. Directly accessing the JSONL file at the Hugging Face repository:
   - URL: https://huggingface.co/datasets/databricks/databricks-dolly-15k/blob/main/databricks-dolly-15k.jsonl

3. When running the Dolly training script, the dataset is automatically loaded as part of the training process.

Sources: [data/README.md]()

## Integration with Training Process

The databricks-dolly-15k dataset is central to the instruction-tuning process for Dolly models. The training system applies specific prompt templates to each record based on whether it includes context:

1. For instructions without context (`PROMPT_NO_INPUT_FORMAT`):
```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Response:
{response}
```

2. For instructions with context (`PROMPT_WITH_INPUT_FORMAT`):
```
Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{instruction}

### Input:
{context}

### Response:
{response}
```

These formatted examples teach the model to understand instructions and generate appropriate responses for a wide variety of tasks.

Sources: [data/README.md]()

---

# Page: Prompt Formats

# Prompt Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/consts.py](training/consts.py)

</details>



## Purpose and Scope

This document details the prompt formats used in the Dolly system for both training and inference. Prompt formats are the structured templates that define how instructions, inputs, and responses are formatted for language model training and generation. These formats ensure consistency across the training dataset and provide the model with clear patterns to learn from. For information about the training dataset itself, see [Training Data](#2.3).

## Prompt Components

The Dolly system uses several key components to structure prompts, defined in the constants module.

```mermaid
graph TD
    subgraph "Prompt Components"
        A["INTRO_BLURB"] --> B["Task description introduction"]
        C["INSTRUCTION_KEY (### Instruction:)"] --> D["Marks the instruction section"]
        E["INPUT_KEY (Input:)"] --> F["Marks the optional input context"]
        G["RESPONSE_KEY (### Response:)"] --> H["Marks where the response begins"]
        I["END_KEY (### End)"] --> J["Marks the end of the prompt"]
    end
```

Sources: [training/consts.py:12-18]()

These components are combined in different ways to create the various prompt formats used in the system. The table below shows the constant values for each component:

| Component | Value |
|-----------|-------|
| INTRO_BLURB | "Below is an instruction that describes a task. Write a response that appropriately completes the request." |
| INSTRUCTION_KEY | "### Instruction:" |
| INPUT_KEY | "Input:" |
| RESPONSE_KEY | "### Response:" |
| END_KEY | "### End" |

Sources: [training/consts.py:12-18]()

## Prompt Format Types

The Dolly system implements three distinct prompt formats, each serving a specific purpose in the training and inference pipeline:

```mermaid
flowchart TD
    A["Prompt Formats"]
    A --> B["PROMPT_NO_INPUT_FORMAT"]
    A --> C["PROMPT_WITH_INPUT_FORMAT"]
    A --> D["PROMPT_FOR_GENERATION_FORMAT"]
    
    B --> B1["Used for training with self-contained instructions"]
    C --> C1["Used for training with instructions that require context"]
    D --> D1["Used for inference to generate responses"]
    
    subgraph "Training"
        B1
        C1
    end
    
    subgraph "Inference"
        D1
    end
```

Sources: [training/consts.py:22-78]()

### No-Input Training Format

The `PROMPT_NO_INPUT_FORMAT` is used for training examples where the instruction itself contains all necessary information to generate a response. No additional context is needed.

Structure:
```
{intro}

{instruction_key}
{instruction}

{response_key}
{response}

{end_key}
```

Example:
```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
What is the capital of France?

### Response:
The capital of France is Paris.

### End
```

Sources: [training/consts.py:22-39]()

### With-Input Training Format

The `PROMPT_WITH_INPUT_FORMAT` is used for training examples where the instruction requires additional context provided in an input field. This is common for tasks like summarization, information extraction, or answering questions about specific content.

Structure:
```
{intro}

{instruction_key}
{instruction}

{input_key}
{input}

{response_key}
{response}

{end_key}
```

Example:
```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
Summarize the following passage.

Input:
The Industrial Revolution was a period of major industrialization and innovation that took place during the late 1700s and early 1800s. The Industrial Revolution began in Great Britain and quickly spread throughout the world.

### Response:
The Industrial Revolution was a significant period of industrialization and innovation that originated in Great Britain in the late 18th and early 19th centuries before spreading globally.

### End
```

Sources: [training/consts.py:41-63]()

### Generation Format for Inference

The `PROMPT_FOR_GENERATION_FORMAT` is used during inference to generate responses to new instructions. It includes all components up to the response key but does not include a response (as that's what the model will generate).

Structure:
```
{intro}

{instruction_key}
{instruction}

{response_key}
```

Example:
```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
Explain quantum computing in simple terms.

### Response:
```

Sources: [training/consts.py:65-78]()

## Prompt Format Processing Flow

The following diagram illustrates how prompt formats are processed through the Dolly system:

```mermaid
flowchart LR
    subgraph "Data Processing"
        A["Raw Dataset\ndatabricks-dolly-15k"] --> B["Format Selection"]
        B --> C1["No-Input Format"]
        B --> C2["With-Input Format"]
        C1 & C2 --> D["Tokenization"]
        D --> E["Model Training"]
    end

    subgraph "Inference"
        F["User Instruction"] --> G["Apply Generation Format"]
        G --> H["Model Inference"]
        H --> I["Extract Response"]
    end
    
    E -.-> H
```

Sources: [training/consts.py:22-78]()

## Integration with Training and Inference Systems

The prompt formats integrate with other components of the Dolly system as shown below:

```mermaid
flowchart TB
    subgraph "Prompt Format Constants"
        A1["PROMPT_NO_INPUT_FORMAT"]
        A2["PROMPT_WITH_INPUT_FORMAT"]
        A3["PROMPT_FOR_GENERATION_FORMAT"]
    end
    
    subgraph "Training Pipeline"
        B1["train_dolly.py"]
        B2["training.trainer"]
        B3["Dataset Processing"]
    end
    
    subgraph "Inference Pipeline"
        C1["InstructionTextGenerationPipeline"]
        C2["Response Extraction"]
    end
    
    A1 & A2 --> B3
    B3 --> B2
    B2 --> B1
    
    A3 --> C1
    C1 --> C2
```

Sources: [training/consts.py:22-78]()

## Format Selection Logic

During training and inference, the system selects the appropriate prompt format based on the presence of an input field:

```mermaid
flowchart TD
    A["Data Entry"] --> B{"Has Input Field?"}
    B -->|"Yes"| C["Use PROMPT_WITH_INPUT_FORMAT"]
    B -->|"No"| D["Use PROMPT_NO_INPUT_FORMAT"]
    
    E["Inference Request"] --> F["Use PROMPT_FOR_GENERATION_FORMAT"]
```

Sources: [training/consts.py:22-78]()

## Implementation Details

The prompt formats are implemented as string templates in the `training/consts.py` file, using Python's string formatting capabilities. The templates define placeholders for the dynamic content (instructions, inputs, responses) that are filled in during training and inference.

When processing a training example:
1. The system checks if the example has an input field
2. Selects the appropriate format (with or without input)
3. Fills in the template with the example's content
4. Tokenizes the formatted string for model consumption

During inference:
1. The system applies the generation format to the input instruction
2. Sends the formatted prompt to the model
3. The model generates text that follows the response key
4. The system extracts the relevant portion of the generated text as the final response

Sources: [training/consts.py:22-78]()

## Importance in the Dolly Training Process

The consistent prompt formats serve several critical functions in the Dolly system:

1. **Structural Consistency**: They ensure all training examples have a consistent structure, helping the model learn the pattern.

2. **Task Framing**: The intro blurb and consistent markers help frame the task for the model.

3. **Response Extraction**: Clear markers make it easier to extract responses from model outputs.

4. **Instruction Following**: The explicit format helps the model learn to follow instructions rather than just continue text.

5. **Adaptability**: Different formats allow the system to handle both simple instructions and those requiring additional context.

Sources: [training/consts.py:12-78]()

---

# Page: Hardware Configurations

# Hardware Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/a100_config.json](config/a100_config.json)
- [config/a10_config.json](config/a10_config.json)
- [config/v100_config.json](config/v100_config.json)

</details>



## Purpose and Scope

This document details the hardware configuration options available in the Dolly repository for training and inference of instruction-tuned language models. It covers specific optimizations for different GPU types (A100, A10, and V100), explains the DeepSpeed configuration files, and provides guidance on selecting appropriate hardware for different model sizes. For information about the training process itself, see [Training System](#2).

## Overview of Hardware Support

Dolly supports multiple GPU types with different optimizations to accommodate various hardware constraints. The system includes specialized configuration files and parameter settings to maximize performance on each hardware platform.

```mermaid
flowchart TD
    A["Hardware Selection Process"] --> B{"GPU Type"}
    B -->|"A100 GPUs"| C["a100_config.json"]
    B -->|"A10 GPUs"| D["a10_config.json"]
    B -->|"V100 GPUs"| E["v100_config.json"]
    
    C --> F["Full precision training\n(BF16)"]
    D --> G["Memory optimization\n(CPU offloading)"]
    E --> H["FP16 precision\n+ CPU offloading"]
    
    F --> I["Optimal for all\nmodel sizes"]
    G --> J["Good for 2.8B/6.9B\nmodels"]
    H --> K["Limited to smaller\nmodel sizes"]
    
    I & J & K --> L["DeepSpeed ZeRO-3\nDistributed Training"]
    L --> M["train_dolly.py"]
```

Sources: [README.md:96-106](), [config/a100_config.json](), [config/a10_config.json](), [config/v100_config.json]()

## Supported GPU Types and Capabilities

The Dolly repository provides optimized configurations for three main GPU types, each with different capabilities for training and inference:

| GPU Type | Optimal Model Sizes | Precision | Memory Optimizations | Configuration File |
|----------|---------------------|-----------|----------------------|-------------------|
| A100     | All (2.8B to 12B)   | BF16      | None required        | a100_config.json  |
| A10      | 2.8B, 6.9B          | BF16      | CPU offloading       | a10_config.json   |
| V100     | 2.8B, limited 6.9B  | FP16      | CPU offloading       | v100_config.json  |

Sources: [README.md:69-139]()

## DeepSpeed Configuration Architecture

Dolly leverages DeepSpeed's ZeRO-3 optimization to enable efficient distributed training. Each GPU type has a dedicated configuration file that specifies precision, optimization parameters, and memory management techniques.

```mermaid
graph TD
    subgraph "DeepSpeed Configuration System"
        A["train_dolly.py"] -->|"selects based on\ngpu_family parameter"| B["Config Selection"]
        B -->|"A100"| C["a100_config.json"]
        B -->|"A10"| D["a10_config.json"]
        B -->|"V100"| E["v100_config.json"]
        
        C & D & E -->|"provides settings to"| F["DeepSpeed Engine"]
        
        subgraph "Common Settings"
            G["ZeRO Stage 3"]
            H["AdamW Optimizer"]
            I["WarmupLR Scheduler"]
        end
        
        subgraph "GPU-Specific Settings"
            J["Precision (FP16/BF16)"]
            K["Optimizer Offloading"]
            L["Batch Size Adjustments"]
        end
        
        F --> G & H & I
        F --> J & K & L
    end
```

Sources: [config/a100_config.json](), [config/a10_config.json](), [config/v100_config.json](), [README.md:96-106]()

## Detailed Configuration Comparison

### A100 Configuration

The A100 configuration is designed for NVIDIA A100 GPUs, which provide the highest performance for training large language models:

- Uses BF16 precision (`bf16.enabled: true`, `fp16.enabled: false`)
- No optimizer offloading required
- ZeRO Stage 3 optimization for distributed training
- Supports all model sizes (2.8B, 6.9B, and 12B parameters)

Key configuration excerpt:
```
"bf16": {
  "enabled": true
},
"zero_optimization": {
  "stage": 3,
  ...
}
```

Sources: [config/a100_config.json:2-36](), [README.md:107-111]()

### A10 Configuration

The A10 configuration is tailored for NVIDIA A10 GPUs, which have less memory than A100s:

- Uses BF16 precision like A100s
- Adds CPU offloading for optimizer state to reduce GPU memory requirements
- Requires reduced batch sizes for larger models
- Not recommended for the 12B parameter model

Key configuration excerpt with memory optimization:
```
"offload_optimizer": {
  "device": "cpu",
  "pin_memory": true
}
```

Sources: [config/a10_config.json:35-39](), [README.md:112-128]()

### V100 Configuration

The V100 configuration is designed for older NVIDIA V100 GPUs:

- Uses FP16 precision (`fp16.enabled: true`, `bf16.enabled: false`) as V100s don't support BF16
- Includes CPU offloading like the A10 configuration
- Requires further reduced batch sizes
- Limited to smaller model sizes (2.8B and potentially 6.9B)

Key configuration differences:
```
"fp16": {
  "enabled": true
},
"bf16": {
  "enabled": false
}
```

Sources: [config/v100_config.json:2-6](), [README.md:129-140]()

## Performance and Memory Optimization Techniques

Dolly employs several techniques to maximize training efficiency across different GPU types:

```mermaid
flowchart LR
    subgraph "Memory Optimization Techniques"
        A["ZeRO Stage 3\nOptimization"] -->|"partitions"| B["Model Parameters"]
        A -->|"partitions"| C["Optimizer States"]
        A -->|"partitions"| D["Gradients"]
        
        E["CPU Offloading"] -->|"moves to CPU"| F["Optimizer States"]
        E -->|"reduces"| G["GPU Memory Usage"]
        
        H["Precision Selection"] -->|"A100/A10"| I["BF16 Precision"]
        H -->|"V100"| J["FP16 Precision"]
        
        K["Batch Size Adjustment"] -->|"smaller for"| L["Limited GPU Memory"]
    end
```

Sources: [config/a100_config.json:25-36](), [config/a10_config.json:25-40](), [config/v100_config.json:25-40](), [README.md:96-140]()

### ZeRO Stage 3

All configurations use DeepSpeed's ZeRO Stage 3 optimization, which:
- Partitions model parameters, gradients, and optimizer states across GPUs
- Reduces memory redundancy in distributed training
- Enables training of larger models than would fit on a single GPU

Sources: [config/a100_config.json:25-36](), [config/a10_config.json:25-35](), [config/v100_config.json:25-35]()

### CPU Offloading

For GPUs with limited memory (A10, V100):
- Offloads optimizer states to CPU memory
- Uses pinned memory for efficient CPU-GPU transfers
- Reduces GPU memory requirements at the cost of some performance

Sources: [config/a10_config.json:36-39](), [config/v100_config.json:36-39]()

### Precision Selection

- A100 and A10 GPUs use BF16 precision for better performance and numeric stability
- V100 GPUs use FP16 precision as they lack hardware support for BF16
- Lower precision reduces memory requirements and increases computation speed

Sources: [config/a100_config.json:2-7](), [config/a10_config.json:2-7](), [config/v100_config.json:2-7]()

## Hardware Selection Guidelines

### Training Guidelines

| Model Size | Recommended Hardware | Alternative Hardware | Notes |
|------------|---------------------|---------------------|-------|
| 2.8B params | Any (A100, A10, V100) | Single GPU possible | Smallest model, most flexible |
| 6.9B params | A100 or multiple A10s | Multiple V100s | Reduced batch size for A10/V100 |
| 12B params | A100 only | Not recommended on others | A100s with 40GB+ memory preferred |

Sources: [README.md:96-140]()

### Inference Guidelines

| Model Size | Recommended Hardware | Memory Optimization | Notes |
|------------|---------------------|---------------------|-------|
| 2.8B params | Any (A100, A10, V100) | None required | Works on all supported GPUs |
| 6.9B params | A100, A10 | None for A100/A10 | Works well on mid-range GPUs |
| 12B params | A100 | 8-bit quantization for A10 | A10 requires `load_in_8bit=True` |

Sources: [README.md:50-86]()

## Common Configuration Parameters

All hardware configurations share common DeepSpeed parameters:

- `AdamW` optimizer with automatic learning rate and other parameters
- `WarmupLR` scheduler for learning rate warmup
- Automatic gradient accumulation steps
- Automatic gradient clipping
- Automatic batch size calculation

Sources: [config/a100_config.json:8-46](), [config/a10_config.json:8-46](), [config/v100_config.json:8-46]()

---

# Page: A100 Configuration

# A100 Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/a100_config.json](config/a100_config.json)

</details>



## Purpose and Scope

This document details the optimized configuration for training Dolly models on NVIDIA A100 GPUs. The A100 configuration represents the default and recommended hardware setup for training all Dolly model sizes, particularly the larger 12B parameter model. For information about configurations for other GPU types, see [A10 Configuration](#3.2) and [V100 Configuration](#3.3).

Sources: [README.md:107-110]()

## Hardware Requirements

The Dolly training system is designed to leverage NVIDIA A100 GPUs, which offer superior performance for large language model training. The recommended hardware configuration includes:

- A single-node cluster with 8 A100 GPUs (examples of instance types include `Standard_ND96asr_v4` or `p4d.24xlarge`)
- Databricks Runtime 13.x ML or later (which includes Apache Spark 3.4.0, GPU support, and Scala 2.12)

The A100 GPUs, with their large memory capacity (40GB or 80GB depending on SKU) and high-bandwidth memory (HBM2e), are particularly well-suited for training large parameter models like Dolly.

Sources: [README.md:91-92]()

## Configuration Architecture

The A100 configuration sits within the larger Dolly training architecture as a specialized setting designed to optimize performance on this specific hardware.

```mermaid
flowchart TD
    A["train_dolly.py"] --> B{"GPU Family Selection"}
    B -->|"A100 Selected"| C["a100_config.json"]
    C --> D["DeepSpeed Training Configuration"]
    D --> E["BF16 Precision Training"]
    D --> F["ZeRO Stage 3 Optimization"]
    D --> G["No CPU Offloading"]
    D --> H["AdamW Optimizer with Auto Parameters"]
    E & F & G & H --> I["Optimized Training Process"]
    I --> J["Fine-tuned Dolly Model"]
```

The A100 configuration is the default setting in the Dolly training pipeline, optimized for maximum performance without requiring memory-saving compromises.

Sources: [README.md:107-110](), [config/a100_config.json:1-43]()

## DeepSpeed Configuration Details

The A100 configuration is defined in the `a100_config.json` file, which contains DeepSpeed parameters optimized for A100 GPUs:

```mermaid
flowchart LR
    subgraph "a100_config.json"
        A["Precision Settings"] --> A1["BF16 Enabled"]
        A --> A2["FP16 Disabled"]
        
        B["Optimizer Settings"] --> B1["AdamW Optimizer"]
        B --> B2["Auto Learning Rate"]
        B --> B3["Auto Weight Decay"]
        
        C["ZeRO Optimization"] --> C1["Stage 3"]
        C --> C2["Overlap Communication"]
        C --> C3["Contiguous Gradients"]
        C --> C4["No CPU Offloading"]
        
        D["Training Settings"] --> D1["Auto Batch Size"]
        D --> D2["Auto Gradient Accumulation"]
        D --> D3["Auto Gradient Clipping"]
    end
```

Key components of the A100 configuration:

### Precision Format

The A100 configuration uses BF16 (Brain Floating Point) precision rather than FP16 or FP32:

- BF16 enabled: Provides better numerical stability than FP16
- FP16 explicitly disabled
- BF16 is particularly well-suited for A100 GPUs which have hardware acceleration for this format

### ZeRO Optimization

Zero Redundancy Optimizer (ZeRO) Stage 3 settings are enabled to optimize distributed training:

- Stage 3: Partitions optimizer states, gradients, and model parameters
- Overlap communication: Overlaps communication with computation
- Contiguous gradients: Reduces memory fragmentation
- No CPU offloading: Unlike A10 and V100 configurations, the A100 configuration does not require CPU offloading due to the larger GPU memory

### Optimizer and Scheduler

- AdamW optimizer with automatically determined parameters
- WarmupLR scheduler for learning rate management during training

### Memory Optimization

The configuration includes several memory optimizations specifically tailored for A100 GPUs:

- Large sub_group_size (1e9)
- Large stage3_max_live_parameters (1e9)
- Large stage3_max_reuse_distance (1e9)
- Automatic determination of many parameters to optimize for the specific training setup

Sources: [config/a100_config.json:1-43]()

## A100 vs Other GPU Configurations

The A100 configuration differs from other GPU configurations in the Dolly system in several key ways:

| Feature | A100 Configuration | A10 Configuration | V100 Configuration |
|---------|-------------------|-------------------|-------------------|
| Precision | BF16 | 8-bit quantization | FP16 |
| CPU Offloading | Not required | Enabled | Enabled |
| Batch Size | Larger (model dependent) | Limited (typically 3) | Limited (typically 3) |
| Model Size Support | All sizes including 12B | Up to 6.9B recommended | Up to 6.9B with limitations |
| Memory Optimization | Less aggressive | More aggressive | Most aggressive |

The A100 configuration represents the optimal setup for training Dolly models, particularly at the 12B parameter scale.

Sources: [README.md:96-139]()

## Usage in Training Pipeline

To use the A100 configuration in the Dolly training pipeline:

1. The configuration is selected through the `gpu_family` widget in the training notebook
2. Setting the value to "A100" (the default) activates the A100-specific configurations
3. The `train_dolly.py` script then uses the settings from `a100_config.json` to configure DeepSpeed

```mermaid
sequenceDiagram
    participant User
    participant Notebook as "train_dolly Notebook"
    participant Config as "a100_config.json"
    participant Trainer as "training.trainer Module"
    participant DeepSpeed
    
    User->>Notebook: Select "A100" in gpu_family widget
    Notebook->>Config: Load A100-specific configuration
    Notebook->>DeepSpeed: Initialize with A100 configuration
    DeepSpeed->>Trainer: Configure training process
    Trainer->>DeepSpeed: Execute training with BF16 precision
    DeepSpeed->>Notebook: Return trained model
```

The A100 configuration is designed to maximize training efficiency and model quality by leveraging the full capabilities of A100 GPUs without requiring compromises for memory limitations.

Sources: [README.md:107-110](), [README.md:54-61]()

## Usage in Inference

When using Dolly models on A100 GPUs for inference, the recommended configuration is:

```python
from transformers import pipeline
import torch

instruct_pipeline = pipeline(model="databricks/dolly-v2-12b", torch_dtype=torch.bfloat16, trust_remote_code=True, device_map="auto")
```

Note the use of `torch.bfloat16` which aligns with the BF16 precision used during training.

Sources: [README.md:54-61]()

## Summary

The A100 configuration represents the optimal hardware and software setup for training Dolly models, particularly when working with the 12B parameter model. The configuration leverages the strengths of A100 GPUs, including:

1. BF16 precision support
2. Large GPU memory capacity
3. High memory bandwidth
4. Hardware-accelerated tensor operations

By using the A100 configuration, users can train Dolly models with maximum efficiency and without the memory-saving compromises required by other GPU types. The configuration is defined in `a100_config.json` and is automatically selected when using the default training settings in the Dolly repository.

Sources: [README.md:107-110](), [config/a100_config.json:1-43]()

---

# Page: A10 Configuration

# A10 Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/a10_config.json](config/a10_config.json)

</details>



## Overview

This document details the optimized configuration for training and inference with Dolly language models on NVIDIA A10 GPUs. The A10 configuration provides specific parameter settings and optimizations to efficiently train and use models on this GPU hardware. For configurations related to other GPU types, see [A100 Configuration](#3.1) or [V100 Configuration](#3.3).

Sources: [README.md:73-81](), [README.md:96-128]()

## A10 GPU Characteristics and Constraints

NVIDIA A10 GPUs have 24GB of GDDR6 memory, which is less than the 40GB or 80GB of A100 GPUs but more than some V100 configurations. This memory constraint requires specific optimizations when working with large language models, especially for the larger model variants.

```mermaid
flowchart LR
    subgraph "A10 GPU Specifications"
        A["Memory: 24GB GDDR6"]
        B["Architecture: Ampere"]
        C["Tensor Cores: Supported"]
        D["BF16 Support: Yes"]
    end
    A --> E["Memory Constraints"]
    B --> F["Architecture Optimizations"]
    C --> G["Tensor Operations"]
    D --> H["BF16 Precision"]
    
    E --> I["CPU Offloading Required"]
    F & G & H --> J["A10-specific Configuration"]
```

Sources: [README.md:73-81](), [README.md:113-118]()

## Training Configuration

The A10 configuration for training is contained in `a10_config.json`, which specifies DeepSpeed settings optimized for A10 GPUs. These settings balance memory usage and performance to enable effective training on A10 hardware.

### Key DeepSpeed Configuration Parameters

The `a10_config.json` file contains the following key optimizations:

```mermaid
flowchart TD
    A["a10_config.json"] --> B["BF16 Precision"]
    A --> C["ZeRO Stage 3"]
    A --> D["CPU Optimizer Offloading"]
    A --> E["Memory Optimizations"]

    B --> B1["Enabled: true"]
    C --> C1["stage: 3"]
    C --> C2["overlap_comm: true"]
    C --> C3["contiguous_gradients: true"]
    D --> D1["device: cpu"]
    D --> D2["pin_memory: true"]
    E --> E1["Reduce Batch Size"]
    E --> E2["Memory-Efficient Settings"]
```

Sources: [config/a10_config.json:1-47]()

### Detailed Configuration Analysis

The A10 configuration makes the following specific adjustments to enable training on A10 GPUs:

1. **Precision Settings**: 
   - Uses BF16 precision (enabled)
   - Disables FP16 precision

2. **ZeRO Optimization Stage 3**:
   - Partitions optimizer states, gradients, and parameters
   - Enables communication overlap
   - Uses contiguous gradient buffers

3. **Memory Optimizations**:
   - CPU offloading for optimizer states
   - Memory pinning for offloaded data
   - Reduced batch sizes (3 per device)

4. **Optimizer and Scheduler**:
   - Uses AdamW optimizer
   - Employs WarmupLR scheduler

The table below compares key parameters across different GPU configurations:

| Parameter | A10 | A100 | V100 |
|-----------|-----|------|------|
| BF16 Precision | Enabled | Enabled | Disabled |
| FP16 Precision | Disabled | Disabled | Enabled |
| Batch Size | 3 | 8 | 3 |
| CPU Offloading | Yes | No | Yes |
| Recommended Max Model Size | 6.9B | 12B | 2.8B |

Sources: [config/a10_config.json:1-47](), [README.md:96-139]()

## Inference Configuration

For inference with Dolly models on A10 GPUs, different settings are required depending on the model size:

### Model Size Compatibility

- **2.8B and 6.9B parameter models**: Work as-is without special configuration
- **12B parameter model**: Requires 8-bit quantization

```mermaid
flowchart TD
    A["Dolly Model Inference on A10"] --> B["Select Model Size"]
    B --> C["2.8B or 6.9B Parameters"]
    B --> D["12B Parameters"]
    
    C --> E["Standard Configuration"]
    E --> E1["Use default pipeline"]
    E --> E2["BF16 precision"]
    
    D --> F["8-bit Quantization Required"]
    F --> F1["Install bitsandbytes"]
    F --> F2["Enable load_in_8bit"]
    F --> F3["Slightly reduced quality"]
```

Sources: [README.md:73-81]()

### Inference Setup for 12B Model

For the 12B parameter model on A10 GPUs, the following additional steps are required:

1. Install the `bitsandbytes` library:
   ```
   pip install bitsandbytes
   ```

2. Add 8-bit loading parameter to the pipeline:
   ```python
   instruct_pipeline = pipeline(
       model="databricks/dolly-v2-12b", 
       torch_dtype=torch.bfloat16, 
       trust_remote_code=True, 
       device_map="auto", 
       model_kwargs={'load_in_8bit': True}
   )
   ```

This configuration enables the 12B model to fit within the A10's 24GB memory constraints, though with a slight impact on generation quality.

Sources: [README.md:76-80]()

## Integration with Training Script

The A10 configuration is selected in the training script through a widget interface that allows users to specify their GPU type and count.

```mermaid
flowchart LR
    A["train_dolly.py"] --> B["GPU Selection Widget"]
    B --> C["A10 Selected"]
    C --> D["Load a10_config.json"]
    D --> E["Apply Batch Size=3"]
    D --> F["Enable CPU Offloading"]
    E & F --> G["Configure DeepSpeed"]
    G --> H["Begin Training"]
```

When the A10 GPU type is selected:

1. The system loads the `a10_config.json` configuration
2. Sets batch sizes to 3 per device
3. Enables CPU offloading for optimizer states
4. Configures DeepSpeed with these optimizations

Sources: [README.md:96-128]()

## Performance Considerations

### Training Performance

- **Recommended Models**: 
  - 6.9B parameter model (Pythia-6.9b base) - recommended
  - 2.8B parameter model (Pythia-2.8b base) - optimal performance
  - 12B parameter model - not recommended for A10 GPUs

- **Multi-GPU Setup**: 
  - Performance improves nearly linearly with additional A10 GPUs
  - Common configurations include `g5.24xlarge` (4 x A10) or `Standard_NV72ads_A10_v5` (2 x A10)

### Generation Performance

Generation using the 6.9B or smaller models performs well on A10 GPUs without special configuration. The 12B model requires 8-bit quantization, which allows it to run but with slightly reduced quality compared to full-precision inference on A100 GPUs.

Sources: [README.md:113-128]()

## Comparison with Other GPU Configurations

The A10 configuration represents a middle ground between the high-performance A100 configuration and the more constrained V100 configuration.

```mermaid
flowchart TD
    subgraph "GPU Configuration Comparison"
        A["GPU Selection"] --> A1["A100"]
        A --> A2["A10"]
        A --> A3["V100"]
        
        A1 --> B1["High Memory (40-80GB)"]
        A1 --> B2["BF16 Precision"]
        A1 --> B3["Full-size Models"]
        
        A2 --> C1["Medium Memory (24GB)"]
        A2 --> C2["BF16 + CPU Offloading"]
        A2 --> C3["Mid-size Models"]
        
        A3 --> D1["Low Memory (16-32GB)"]
        A3 --> D2["FP16 + CPU Offloading"]
        A3 --> D3["Smaller Models"]
    end
```

The key differentiating factors across configurations:

1. **Memory Capacity**: Determines the largest model size that can be trained/used
2. **Numerical Precision**: BF16 (A100, A10) vs FP16 (V100)
3. **Memory Optimization Techniques**: CPU offloading, quantization, reduced batch sizes

Sources: [README.md:96-139](), [config/a10_config.json:1-47]()

## Troubleshooting

Common issues when using the A10 configuration and their solutions:

1. **Out of Memory Errors**:
   - Reduce batch size further
   - Enable gradient checkpointing
   - For 12B model, consider using A100 GPUs instead

2. **Slow Training**:
   - Ensure optimizer states are properly offloaded
   - Check that pinned memory is enabled
   - Consider using a smaller model variant

3. **Poor Generation Quality with 12B Model**:
   - This is expected due to 8-bit quantization
   - Use the 6.9B model for better quality/performance balance on A10s
   - If highest quality is needed, switch to A100 GPUs

Sources: [README.md:73-81](), [README.md:113-128]()

---

# Page: V100 Configuration

# V100 Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/v100_config.json](config/v100_config.json)

</details>



## Purpose and Scope

This document details the optimized configuration settings for training and running Dolly models on NVIDIA V100 GPUs. The configuration focuses on memory efficiency adjustments necessary for these GPUs, which have less memory than A100 GPUs but are more widely available. For information about running on A100 GPUs, see [A100 Configuration](#3.1), and for A10 GPUs, see [A10 Configuration](#3.2).

## Overview of V100 GPUs for Dolly

NVIDIA V100 GPUs are previous-generation data center GPUs with 16GB or 32GB of HBM2 memory. While not as powerful as A100s, V100s are available in many cloud environments (such as AWS `p3` instances and Azure `NC6s_v3`) and can be used for training and inference with Dolly models when proper memory optimization techniques are applied.

```mermaid
flowchart TD
    subgraph "V100 GPU Configuration"
        A["V100 Config Selection"] --> B["gpu_family = 'v100'"]
        B --> C["Load v100_config.json"]
        C --> D["Apply Memory Optimizations"]
        D --> E1["Enable FP16"]
        D --> E2["CPU Offloading"]
        D --> E3["Reduced Batch Size"]
        D --> E4["ZeRO Stage 3"]
    end
    
    subgraph "Training Pipeline"
        F["train_dolly.py"] --> G["Load Configuration"]
        G --> C
        E1 & E2 & E3 & E4 --> H["DeepSpeed Training"]
        H --> I["Trained Model"]
    end
```

Sources: [README.md:129-139](), [config/v100_config.json:1-47]()

## Key Differences from A100 Configuration

The V100 configuration differs from the A100 configuration in several important ways to accommodate the memory constraints of V100 GPUs. Here's a comparison of the key differences:

| Feature | V100 Configuration | A100 Configuration |
|---------|-------------------|-------------------|
| Precision | FP16 (16-bit floating point) | BF16 (brain floating point) |
| Batch Size | Reduced (typically 3) | Larger batch sizes |
| CPU Offloading | Enabled for optimizer | Not required |
| Model Size Support | Best for smaller models | Can handle 12B parameter models |

Sources: [README.md:132-138](), [config/v100_config.json:2-6]()

## Detailed Configuration Settings

The V100-specific configuration is defined in the `v100_config.json` file, which contains DeepSpeed settings optimized for this GPU architecture.

### Precision Settings

V100 GPUs do not support BF16 format, so the configuration uses FP16 (16-bit floating point) instead:

```mermaid
flowchart LR
    subgraph "Precision Format Selection"
        A["GPU Type Detection"] --> B{GPU Type}
        B -->|"V100"| C["FP16 Enabled"]
        B -->|"A100"| D["BF16 Enabled"]
        B -->|"A10"| E["8-bit Quantization"]
        
        C --> F["fp16: enabled=true"]
        C --> G["bf16: enabled=false"]
    end
```

Sources: [config/v100_config.json:2-6]()

### ZeRO Optimization Configuration

The configuration uses DeepSpeed's ZeRO Stage 3 optimization, which partitions model parameters, gradients, and optimizer states across GPUs to minimize memory usage:

```mermaid
flowchart TB
    subgraph "ZeRO Stage 3 on V100"
        A["ZeRO Optimization"] --> B["Stage 3"]
        B --> C["Parameter Partitioning"]
        B --> D["Gradient Partitioning"]
        B --> E["Optimizer State Partitioning"]
        
        F["Memory Optimizations"] --> G["Overlap Communications"]
        F --> H["Contiguous Gradients"]
        F --> I["CPU Offloading"]
        
        I --> J["Offload Optimizer to CPU"]
        J --> K["Pin Memory: true"]
    end
```

Sources: [config/v100_config.json:25-40]()

### Memory Optimization Techniques

The V100 configuration applies several memory optimization techniques to enable training large models on GPUs with limited memory:

1. **CPU Offloading**: Moves optimizer states to CPU memory
2. **Reduced Batch Size**: Sets per-device train and eval batch sizes to 3
3. **ZeRO Stage 3**: The most aggressive memory optimization for distributed training
4. **FP16 Precision**: Uses 16-bit floating point instead of 32-bit to halve memory requirements

Sources: [README.md:134-138](), [config/v100_config.json:25-40]()

## Training on V100 GPUs

To train Dolly models on V100 GPUs, you need to:

1. Select `v100` from the `gpu_family` widget in the training notebook
2. Enter the number of available GPUs in the `num_gpus` widget
3. Run the training code, which will automatically apply the V100-specific configuration

For V100 instances with 32GB of GPU memory (such as `p3dn.24xlarge` or `Standard_ND40rs_v2`), the system will use the `v100_config.json` DeepSpeed configuration file.

```mermaid
flowchart LR
    subgraph "V100 Training Setup"
        A["train_dolly.py"] --> B["Widget Selection"]
        B --> C["gpu_family = 'v100'"]
        B --> D["num_gpus = N"]
        C --> E["Load v100_config.json"]
        D --> F["Set Distribution Strategy"]
        E & F --> G["DeepSpeed Training"]
    end
    
    subgraph "DeepSpeed Configuration"
        G --> H["ZeRO Stage 3"]
        G --> I["FP16 Precision"]
        G --> J["Batch Size = 3"]
        G --> K["CPU Offloading"]
    end
```

Sources: [README.md:129-139]()

## Inference on V100 GPUs

For generating responses using a trained Dolly model on V100 GPUs:

1. Set `torch_dtype=torch.float16` in the `pipeline()` function
2. For the 12B parameter model, follow the same steps as for A10 GPUs but with the float16 change
3. Smaller models (2.8B and 6.9B) should work with fewer memory optimization techniques

Example code for inference on V100 GPUs:

```python
from transformers import pipeline
import torch

instruct_pipeline = pipeline(
    model="databricks/dolly-v2-12b", 
    torch_dtype=torch.float16,  # Important for V100 GPUs
    trust_remote_code=True, 
    device_map="auto"
)

# For 12B model on limited memory, you may also need:
# model_kwargs={'load_in_8bit': True}
```

Sources: [README.md:82-86]()

## Technical Implementation

The V100 configuration file (`v100_config.json`) contains specific settings that enable DeepSpeed to efficiently train large language models on V100 GPUs. The key components include:

### Optimizer Settings

The configuration uses the AdamW optimizer with automatically determined learning rate parameters:

```mermaid
flowchart TB
    subgraph "V100 Optimizer Configuration"
        A["optimizer: AdamW"] --> B["lr: auto"]
        A --> C["betas: auto"]
        A --> D["eps: auto"]
        A --> E["weight_decay: auto"]
    end
    
    subgraph "Scheduler Configuration"
        F["scheduler: WarmupLR"] --> G["warmup_min_lr: auto"]
        F --> H["warmup_max_lr: auto"]
        F --> I["warmup_num_steps: auto"]
    end
```

Sources: [config/v100_config.json:8-24]()

### ZeRO-3 Configuration Details

The `zero_optimization` section contains detailed settings for the ZeRO Stage 3 optimization:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `stage` | 3 | Enables the most aggressive memory optimization level |
| `overlap_comm` | true | Overlaps communication with computation |
| `contiguous_gradients` | true | Reduces memory fragmentation |
| `sub_group_size` | 1e9 | Controls partitioning of large parameters |
| `offload_optimizer.device` | "cpu" | Moves optimizer states to CPU |
| `offload_optimizer.pin_memory` | true | Uses pinned memory for faster CPU-GPU transfers |

Sources: [config/v100_config.json:25-40]()

## Memory Requirements and Model Sizing

When using V100 GPUs for Dolly, consider these memory requirement guidelines:

1. **V100 16GB GPU**: 
   - Suitable for 2.8B parameter models
   - Can run 6.9B with memory optimizations
   - Not recommended for 12B parameter models

2. **V100 32GB GPU**:
   - Can handle 6.9B parameter models well
   - Can run 12B parameter models with the full set of memory optimizations
   - Batch sizes will need to be kept small (typically 3)

When selecting model sizes, consider that smaller models require less memory but may produce lower quality results compared to larger models.

Sources: [README.md:82-86](), [README.md:129-139]()

## Implementation Notes for Developers

When implementing or modifying the V100 configuration:

1. Always maintain the FP16 setting as V100s don't support BF16
2. Be cautious when increasing batch sizes as they directly impact memory usage
3. The CPU offloading feature significantly increases training time but is necessary for larger models
4. Consider using gradient accumulation to effectively increase batch size without increasing memory usage

Sources: [config/v100_config.json:1-47](), [README.md:129-139]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [training/generate.py](training/generate.py)

</details>



The Inference System in the Dolly repository provides the architecture and components for generating responses from fine-tuned instruction-following language models. This document covers the system design, key classes, prompt formatting mechanisms, response extraction logic, and hardware-specific optimizations for running inference with Dolly models.

For details on specific text generation capabilities and features, see [Text Generation Module](#4.1). For concrete examples of using Dolly in applications, see [Example Applications](#4.2).

## Architecture Overview

The Dolly inference system enables users to transform natural language instructions into model-generated responses through a structured pipeline. The system is built on Hugging Face's transformers library and optimized for the instruction-tuned models created through the Dolly training process.

```mermaid
flowchart TD
    subgraph "User Interface"
        A["Natural Language Instruction"]
        Z["Generated Response"]
    end
    
    subgraph "Inference System Components"
        B["load_model_tokenizer_for_generate()"]
        C["InstructionTextGenerationPipeline"]
        D["generate_response()"]
        
        subgraph "Pipeline Processing Stages"
            E["preprocess() - Format Instruction"]
            F["_forward() - Model Generation"]
            G["postprocess() - Extract Response"]
        end
    end
    
    A --> D
    D --> B
    D --> C
    C --> E
    E --> F
    F --> G
    G --> Z
```

Sources: [training/generate.py:25-40](), [training/generate.py:65-217](), [training/generate.py:220-240]()

## Core Components

### Model and Tokenizer Loading

The first step in inference is loading the pre-trained model and its associated tokenizer. The `load_model_tokenizer_for_generate` function handles this process:

```mermaid
flowchart LR
    A["load_model_tokenizer_for_generate()"] --> B["AutoTokenizer.from_pretrained()"]
    A --> C["AutoModelForCausalLM.from_pretrained()"]
    B --> D["tokenizer with padding_side='left'"]
    C --> E["model with:"]
    E --> F["device_map='auto'"]
    E --> G["torch_dtype=torch.bfloat16"]
    E --> H["trust_remote_code=True"]
```

Sources: [training/generate.py:25-40]()

The function configures:
- A tokenizer with left-side padding (appropriate for causal language model generation)
- A model using mixed precision (bfloat16) for efficient inference
- Automatic device mapping to utilize available GPU resources

### InstructionTextGenerationPipeline

The central component of the inference system is the `InstructionTextGenerationPipeline` class, which extends Hugging Face's `Pipeline` class to handle Dolly's specific instruction formatting and response extraction.

```mermaid
flowchart TD
    subgraph "InstructionTextGenerationPipeline"
        A["__init__()"] --> B["Pipeline Parameters:"]
        B --> B1["do_sample (default: True)"]
        B --> B2["max_new_tokens (default: 256)"]
        B --> B3["top_p (default: 0.92)"]
        B --> B4["top_k (default: 0)"]
        
        C["_sanitize_parameters()"] --> D["Configure Special Tokens"]
        D --> D1["response_key_token_id"]
        D --> D2["end_key_token_id"]
        
        E["preprocess()"] --> F["Format with PROMPT_FOR_GENERATION_FORMAT"]
        F --> G["Tokenize Formatted Instruction"]
        
        H["_forward()"] --> I["model.generate()"]
        
        J["postprocess()"] --> K["Extract Response"]
        K --> K1["Using token IDs (if available)"]
        K --> K2["Using regex pattern (fallback)"]
    end
```

Sources: [training/generate.py:65-217]()

## Inference Pipeline Flow

The complete inference flow follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as InstructionTextGenerationPipeline
    participant Tokenizer
    participant Model
    
    User->>Pipeline: Instruction text
    
    Pipeline->>Pipeline: preprocess()
    Pipeline->>Pipeline: Format with PROMPT_FOR_GENERATION_FORMAT
    Pipeline->>Tokenizer: Tokenize formatted prompt
    Tokenizer->>Pipeline: input_ids, attention_mask
    
    Pipeline->>Pipeline: _forward()
    Pipeline->>Model: generate(input_ids, attention_mask)
    Model->>Pipeline: generated_sequence
    
    Pipeline->>Pipeline: postprocess()
    Pipeline->>Pipeline: Extract response between markers
    Pipeline->>User: Response text
```

Sources: [training/generate.py:116-217]()

## Prompt Formatting and Response Extraction

### Prompt Formatting

The system transforms raw instructions into the specific prompt format that the model was trained on:

```mermaid
flowchart LR
    A["Raw Instruction:
    'Explain quantum computing'"] --> B["preprocess()"]
    B --> C["Apply PROMPT_FOR_GENERATION_FORMAT"]
    C --> D["Formatted Prompt:
    '### Instruction: Explain quantum computing

    ### Response:'"]
    D --> E["Tokenize for model input"]
```

Sources: [training/generate.py:116-125](), [training/consts.py]()

### Response Extraction

After generation, the system must extract just the response portion, discarding the instruction and prompt formatting:

```mermaid
flowchart TD
    A["Generated Text:
    '### Instruction: Explain quantum computing

    ### Response: Quantum computing uses quantum bits...

    ### End'"] --> B["postprocess()"]
    
    B --> C{"Special tokens available?"}
    
    C -->|"Yes"| D["Extract using token IDs
    Find response_key_token_id and end_key_token_id positions"]
    
    C -->|"No"| E["Extract using regex pattern:
    '### Response:\\s*(.+?)### End'"]
    
    D & E --> F["Final Response:
    'Quantum computing uses quantum bits...'"]
```

Sources: [training/generate.py:153-217]()

## Hardware-Specific Optimizations

The inference system includes optimizations for different GPU types to ensure efficient model loading and generation:

| GPU Type | Model Size | Configuration | Notes |
|----------|------------|--------------|-------|
| A100     | All sizes  | BF16 precision | Optimal performance |
| A10      | 6.9B/2.8B  | Standard configuration | Works without modification |
| A10      | 12B        | 8-bit quantization | Requires `load_in_8bit=True` |
| V100     | All sizes  | FP16 precision | Use instead of BF16 |

```mermaid
flowchart TD
    A["Hardware Selection"] --> B{"GPU Type"}
    B -->|"A100"| C["Standard BF16 Inference"]
    B -->|"A10"| D{"Model Size"}
    D -->|"12B"| E["8-bit Quantization"]
    D -->|"<12B"| F["Standard Configuration"]
    B -->|"V100"| G["FP16 Precision"]
```

Sources: [README.md:69-86]()

## Usage Examples

The inference system can be used in two primary ways:

### Using HuggingFace Pipeline Directly

```python
from transformers import pipeline
import torch

# Load and create the pipeline
instruct_pipeline = pipeline(
    model="databricks/dolly-v2-12b", 
    torch_dtype=torch.bfloat16, 
    trust_remote_code=True, 
    device_map="auto"
)

# Generate a response
result = instruct_pipeline("Explain to me the difference between nuclear fission and fusion.")
response = result[0]["generated_text"]
```

### Using Dolly's generate_response

```python
from training.generate import load_model_tokenizer_for_generate, generate_response

# Load model and tokenizer
model, tokenizer = load_model_tokenizer_for_generate("databricks/dolly-v2-12b")

# Generate response
response = generate_response(
    "Explain to me the difference between nuclear fission and fusion.",
    model=model,
    tokenizer=tokenizer
)
```

Sources: [README.md:56-67](), [training/generate.py:220-240]()

## Integration with Other Systems

The inference system is designed to integrate with other tools and frameworks:

```mermaid
flowchart LR
    A["Dolly Inference System"] --> B["HuggingFace Transformers"]
    A --> C["LangChain Integration"]
    A --> D["Custom Applications"]
    
    subgraph "HuggingFace Integration"
        B --> B1["Standard Pipeline API"]
        B --> B2["Custom Pipeline Class"]
    end
    
    subgraph "LangChain Integration"
        C --> C1["HuggingFacePipeline"]
    end
    
    subgraph "Custom Applications"
        D --> D1["Direct Python API"]
        D --> D2["Web Services"]
    end
```

Sources: [README.md:50-67]()

## Conclusion

The Dolly Inference System provides a robust architecture for generating responses from instruction-tuned language models. The system handles the complexities of prompt formatting and response extraction while providing optimizations for different hardware configurations. By following the standardized pipeline design pattern from Hugging Face, it maintains compatibility with the broader ecosystem while adding Dolly-specific functionality.

For more detailed information about text generation capabilities, see [Text Generation Module](#4.1). For examples of applications using the inference system, see [Example Applications](#4.2).

---

# Page: Text Generation Module

# Text Generation Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/generate.py](training/generate.py)

</details>



This document describes the Text Generation Module in the Dolly system, which provides the functionality for generating responses from instruction-tuned language models. The module handles prompt formatting, model inference, and response extraction to enable easy interaction with Dolly models. For information about training the models, see [Training System](#2).

## Overview

The Text Generation Module is a critical component of the Dolly inference system that enables users to interact with fine-tuned instruction-following language models. It abstracts away the complexities of prompt formatting and response extraction, providing a clean interface for generating text from instructions.

```mermaid
flowchart TD
    A["User Instruction"] --> B["Text Generation Module"]
    B --> C["Formatted Prompt"]
    C --> D["Fine-tuned Dolly Model"]
    D --> E["Raw Generated Text"]
    E --> F["Response Extraction"]
    F --> G["Clean Response"]
    
    subgraph "Code Components"
        B --- H["InstructionTextGenerationPipeline"]
        C --- I["PROMPT_FOR_GENERATION_FORMAT"]
        F --- J["Regex Pattern Matching"]
        H --- K["generate_response()"]
    end
```

Sources: [training/generate.py:65-217](training/generate.py:65-217), [training/generate.py:220-240]()

## Key Components

The Text Generation Module consists of several key components that work together to enable instruction-based text generation:

### 1. Model and Tokenizer Loading

```mermaid
flowchart LR
    A["Model Path/Name"] --> B["load_model_tokenizer_for_generate()"]
    B --> C["AutoTokenizer"]
    B --> D["AutoModelForCausalLM"]
    C --> E["Tokenizer Instance"]
    D --> F["Model Instance"]
    E & F --> G["Ready for Generation"]
```

The `load_model_tokenizer_for_generate` function prepares the model and tokenizer for text generation with the following configurations:
- Loads tokenizer with left padding
- Loads model with auto device mapping
- Uses BFloat16 precision for efficient inference

Sources: [training/generate.py:25-40]()

### 2. Instruction Text Generation Pipeline

The `InstructionTextGenerationPipeline` class extends the Hugging Face `Pipeline` class to create a specialized pipeline for instruction-following text generation. It handles the complete workflow from instruction to response:

```mermaid
flowchart TD
    A["InstructionTextGenerationPipeline"] --> B["preprocess()"]
    B --> C["_forward()"]
    C --> D["postprocess()"]
    
    subgraph "preprocess"
        B1["Format instruction using template"] 
        B2["Tokenize prompt"]
    end
    
    subgraph "_forward"
        C1["Send to model.generate()"]
        C2["Apply generation parameters"]
    end
    
    subgraph "postprocess"
        D1["Extract response text"]
        D2["Clean up response"]
    end
    
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1 --> D2
```

Sources: [training/generate.py:65-217]()

### 3. Response Generation and Extraction

The module provides a high-level `generate_response` function that simplifies the generation process:

```mermaid
flowchart LR
    A["Instruction"] --> B["generate_response()"]
    C["Model"] --> B
    D["Tokenizer"] --> B
    E["Generation Parameters"] --> B
    B --> F["InstructionTextGenerationPipeline"]
    F --> G["Generated Response"]
```

Sources: [training/generate.py:220-240]()

## Pipeline Workflow

The text generation pipeline follows a three-stage process:

### 1. Preprocessing

During preprocessing, the input instruction is formatted into a prompt using the template defined in `PROMPT_FOR_GENERATION_FORMAT`. This template structures the input in a way that the model has been trained to recognize, with special tokens marking the instruction and response sections.

The formatted prompt is then tokenized and prepared for input to the model.

Sources: [training/generate.py:116-124]()

### 2. Forward Pass

The forward pass sends the tokenized input to the model's `generate()` method with the specified generation parameters:

- `do_sample`: Controls whether to use sampling (default: True)
- `max_new_tokens`: Maximum number of tokens to generate (default: 256)
- `top_p`: Controls nucleus sampling (default: 0.92)
- `top_k`: Controls top-k sampling (default: 0)

The model then generates a sequence extending from the input prompt.

Sources: [training/generate.py:126-151]()

### 3. Postprocessing

The postprocessing stage extracts the actual response from the generated text. This is done using one of two methods:

1. **Token ID-based extraction**: If special token IDs for the response and end markers are available, the module extracts the text between these tokens.
2. **Regex-based extraction**: Otherwise, it uses regular expressions to find text between "### Response:" and "### End" markers.

This ensures that only the relevant response content is returned, excluding prompt formatting.

| Extraction Method | When Used | Implementation |
|-------------------|-----------|----------------|
| Token ID-based | When special tokens are registered | Identifies response_key_token_id and end_key_token_id in the sequence |
| Regex-based | Fallback method | Uses regex patterns to find text between markers |

Sources: [training/generate.py:153-217]()

## Special Tokens and Markers

The module uses several special tokens and markers to structure the generation process:

```mermaid
flowchart LR
    A["Raw Instruction"] --> B["Formatting"]
    B --> C["### Instruction: {instruction}"]
    C --> D["### Response:"]
    D --> E["Generated Text"]
    E --> F["### End"]
    
    G["RESPONSE_KEY"] -.-> D
    H["END_KEY"] -.-> F
    I["PROMPT_FOR_GENERATION_FORMAT"] -.-> B
```

- `RESPONSE_KEY`: Marks where the model's response should begin
- `END_KEY`: Signals the end of the response
- `PROMPT_FOR_GENERATION_FORMAT`: Template string for formatting instructions

The tokenizer treats these markers as special tokens during generation, which helps the model structure its output appropriately.

Sources: [training/generate.py:20](), [training/generate.py:90-103]()

## Integration with the Dolly System

The Text Generation Module integrates with the broader Dolly system as follows:

```mermaid
flowchart TD
    A["User Application"] --> B["generate_response()"]
    
    subgraph "Text Generation Module"
        B --> C["InstructionTextGenerationPipeline"]
        C --> D["Formatting"]
        D --> E["Model Inference"]
        E --> F["Response Extraction"]
    end
    
    subgraph "External Components"
        G["Fine-tuned Dolly Model"] --> E
        H["Transformers Library"] --> C
    end
    
    F --> I["Cleaned Response"]
    I --> A
```

This module serves as the interface between user applications and the fine-tuned Dolly models, enabling straightforward integration into various use cases, including LangChain applications and custom implementations.

Sources: [training/generate.py:1-240]()

## Usage Example

To use the Text Generation Module, you would typically:

1. Load a model and tokenizer
2. Use the `generate_response` function to generate responses to instructions

```python
from training.generate import load_model_tokenizer_for_generate, generate_response

# Load model and tokenizer
model, tokenizer = load_model_tokenizer_for_generate("databricks/dolly-v2-12b")

# Generate a response
instruction = "Explain the concept of fine-tuning in machine learning."
response = generate_response(instruction, model=model, tokenizer=tokenizer)
print(response)
```

Sources: [training/generate.py:25-40](), [training/generate.py:220-240]()

## Advanced Configuration

The `InstructionTextGenerationPipeline` supports advanced configuration through various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| do_sample | Whether to use sampling for generation | True |
| max_new_tokens | Maximum number of tokens to generate | 256 |
| top_p | Nucleus sampling parameter | 0.92 |
| top_k | Top-k sampling parameter | 0 |
| return_full_text | Whether to include the instruction in the output | False |

Additional generation parameters can be passed directly to the underlying model's `generate()` method.

Sources: [training/generate.py:66-80](), [training/generate.py:137-141]()

## Implementation Details

### Response Extraction Logic

The module implements robust response extraction logic that handles different scenarios:

1. When special tokens are properly recognized, it extracts the response by token indices
2. If special tokens aren't recognized, it falls back to regex pattern matching
3. If "### End" is not present (truncated output), it extracts everything after "### Response:"

This ensures reliable response extraction even when the model output is truncated or formatted differently than expected.

Sources: [training/generate.py:153-217]()

### Device Handling

The model automatically handles device placement through the `device_map="auto"` parameter, optimizing usage across available GPUs and CPU memory.

Sources: [training/generate.py:37-38]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/generation.py](examples/generation.py)
- [examples/langchain.py](examples/langchain.py)
- [examples/pipeline.py](examples/pipeline.py)

</details>



This page documents the example applications provided in the Dolly repository that demonstrate how to use the fine-tuned instruction-following language models for various use cases. These examples showcase different approaches to text generation, from basic usage to integration with frameworks like LangChain.

For information about the text generation module itself, see [Text Generation Module](#4.1).

## Overview of Example Applications

The Dolly repository includes three main example applications:

1. **Basic Generation Example** - Demonstrates simple text generation using Dolly models
2. **Pipeline Example** - Shows direct usage of the custom `InstructionTextGenerationPipeline`
3. **LangChain Integration Example** - Illustrates how to integrate Dolly models with the LangChain framework

Each example can be used with different pre-trained Dolly models available on Hugging Face or with locally trained models.

### Example Applications Architecture

```mermaid
graph TD
    subgraph "Core Components"
        A["training.generate Module"] 
        A1["generate_response()"]
        A2["load_model_tokenizer_for_generate()"]
        A3["InstructionTextGenerationPipeline"]
        A --> A1
        A --> A2
        A --> A3
    end
    
    subgraph "Example Applications"
        B["examples/generation.py"]
        C["examples/pipeline.py"]
        D["examples/langchain.py"]
    end
    
    subgraph "External Integration"
        E["LangChain Framework"]
        E1["PromptTemplate"]
        E2["LLMChain"]
        E3["HuggingFacePipeline"]
        E --> E1
        E --> E2
        E --> E3
    end
    
    A1 --> B
    A2 --> B & C & D
    A3 --> C & D
    E1 & E2 & E3 --> D
```

Sources: [examples/generation.py](), [examples/pipeline.py](), [examples/langchain.py]()

## Basic Generation Example

The basic generation example demonstrates the simplest way to use Dolly models for generating responses to instructions.

### Components and Flow

```mermaid
sequenceDiagram
    participant "User" as user
    participant "examples/generation.py" as script
    participant "load_model_tokenizer_for_generate()" as loader
    participant "generate_response()" as generator
    participant "Dolly Model" as model
    
    user->>script: Provide model name
    script->>loader: Load model and tokenizer
    loader->>model: Initialize model
    loader-->>script: Return model and tokenizer
    
    loop For each instruction
        script->>generator: Call with instruction, model, tokenizer
        generator->>model: Generate response
        model-->>generator: Return generated text
        generator-->>script: Return formatted response
        script-->>user: Display instruction and response
    end
```

### Implementation Details

The basic generation example follows these steps:

1. **Model Selection**: User selects a model from pre-defined options (v1-6b, v2-3b, v2-7b, v2-12b)
2. **Model Loading**: The script loads the model and tokenizer
3. **Response Generation**: For each instruction, the script generates a response
4. **Output Display**: The script displays each instruction and its corresponding response

The example includes sample instructions like explaining the difference between nuclear fission and fusion.

Sources: [examples/generation.py:33-52]()

## Pipeline Example

The pipeline example demonstrates direct usage of the custom `InstructionTextGenerationPipeline` for text generation.

### Components and Flow

```mermaid
sequenceDiagram
    participant "User" as user
    participant "examples/pipeline.py" as script
    participant "load_model_tokenizer_for_generate()" as loader
    participant "InstructionTextGenerationPipeline" as pipeline
    participant "Dolly Model" as model
    
    user->>script: Provide model name
    script->>loader: Load model and tokenizer
    loader->>model: Initialize model
    loader-->>script: Return model and tokenizer
    script->>pipeline: Create pipeline with model and tokenizer
    
    loop For each instruction
        script->>pipeline: Call with instruction, num_return_sequences=2
        pipeline->>model: Generate multiple responses
        model-->>pipeline: Return generated texts
        pipeline-->>script: Return formatted responses
        script-->>user: Display instruction and responses
    end
```

### Implementation Details

The pipeline example follows these steps:

1. **Model Selection**: Same options as the basic example
2. **Model Loading**: Loads model and tokenizer using `load_model_tokenizer_for_generate()`
3. **Pipeline Creation**: Creates an `InstructionTextGenerationPipeline` instance
4. **Response Generation**: Generates multiple responses (2) for each instruction
5. **Output Display**: Displays each instruction and all corresponding responses

This approach allows generating multiple response variations for the same instruction.

Sources: [examples/pipeline.py:34-58]()

## LangChain Integration Example

The LangChain integration example demonstrates integration with the LangChain framework for more complex text generation tasks.

### Components and Flow

```mermaid
sequenceDiagram
    participant "User" as user
    participant "examples/langchain.py" as script
    participant "load_model_tokenizer_for_generate()" as loader
    participant "InstructionTextGenerationPipeline" as pipeline
    participant "LangChain Components" as langchain
    participant "Dolly Model" as model
    
    user->>script: Provide model name
    script->>loader: Load model and tokenizer
    loader->>model: Initialize model
    loader-->>script: Return model and tokenizer
    script->>pipeline: Create pipeline with model and tokenizer
    script->>langchain: Create PromptTemplate, HuggingFacePipeline, LLMChain
    
    loop For each instruction (no context)
        script->>langchain: Call llm_chain.predict with instruction
        langchain->>pipeline: Format prompt and generate response
        pipeline->>model: Generate text
        model-->>pipeline: Return generated text
        pipeline-->>langchain: Return formatted response
        langchain-->>script: Return final response
        script-->>user: Display instruction and response
    end
    
    script->>langchain: Call llm_context_chain.predict with instruction and context
    langchain->>pipeline: Format prompt with context and generate response
    pipeline->>model: Generate text
    model-->>pipeline: Return generated text
    pipeline-->>langchain: Return formatted response
    langchain-->>script: Return final response
    script-->>user: Display instruction, context, and response
```

### Implementation Details

The LangChain integration example follows these steps:

1. **Model Loading**: Same as previous examples
2. **LangChain Setup**:
   - Creates prompt templates for instructions with and without input context
   - Creates a `HuggingFacePipeline` using the Dolly pipeline
   - Creates `LLMChain` instances with the pipeline and prompt templates
3. **Response Generation**:
   - For basic instructions, uses `llm_chain.predict()`
   - For instructions with context, uses `llm_context_chain.predict()`
4. **Output Display**: Displays instructions, optional context, and responses

This example demonstrates handling additional context along with instructions, using LangChain's flexible prompt templating system.

Sources: [examples/langchain.py:44-92]()

## Comparison of Approaches

This table compares the three approaches to help users choose the right one for their use case:

| Aspect | Basic Generation | Pipeline Usage | LangChain Integration |
|--------|------------------|----------------|----------------------|
| **Complexity** | Low | Medium | High |
| **Flexibility** | Limited | Moderate | High |
| **Multiple Responses** | No | Yes | Configurable |
| **Context Support** | No | No | Yes |
| **Integration with Frameworks** | No | No | Yes |
| **Use Case** | Simple text generation | When multiple response variations are needed | Complex applications with prompt engineering |

## Model Compatibility

All example applications support the following pre-trained Dolly models:

| Model Name | Size | Description |
|------------|------|-------------|
| databricks/dolly-v1-6b | 6B parameters | First generation Dolly model |
| databricks/dolly-v2-3b | 3B parameters | Smaller, more efficient v2 model |
| databricks/dolly-v2-7b | 7B parameters | Medium-sized v2 model |
| databricks/dolly-v2-12b | 12B parameters | Largest, most capable v2 model |

Users can also use locally trained models by providing the path to the model directory.

Sources: [examples/generation.py:21-28](), [examples/pipeline.py:21-28](), [examples/langchain.py:23-30]()

## Example Application Data Flow

```mermaid
graph TD
    subgraph "Model Loading"
        L["load_model_tokenizer_for_generate()"]
        L --> M["Model"]
        L --> T["Tokenizer"]
    end
    
    subgraph "Generation Methods"
        G["generate_response()"]
        P["InstructionTextGenerationPipeline"]
        G -.uses.-> P
    end
    
    subgraph "Example Applications"
        E1["examples/generation.py"]
        E2["examples/pipeline.py"]
        E3["examples/langchain.py"]
    end
    
    subgraph "LangChain Components"
        LC1["PromptTemplate"]
        LC2["HuggingFacePipeline"]
        LC3["LLMChain"]
        LC1 --> LC3
        LC2 --> LC3
    end
    
    M & T --> G
    M & T --> P
    L --> E1 & E2 & E3
    G --> E1
    P --> E2
    P --> LC2
    LC3 --> E3
```

Sources: [examples/generation.py](), [examples/pipeline.py](), [examples/langchain.py]()

## Common Usage Patterns

All examples follow a similar pattern:

1. **Model Selection**: Select a Dolly model or provide a path to a locally trained model
2. **Model and Tokenizer Loading**: Load the model and tokenizer using `load_model_tokenizer_for_generate()`
3. **Text Generation**: Generate responses to instructions using one of the three approaches
4. **Output Handling**: Process and display the generated responses

The key differences are in step 3, where each example uses a different approach to text generation.

Sources: [examples/generation.py:36-52](), [examples/pipeline.py:34-58](), [examples/langchain.py:44-92]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [requirements_dev.txt](requirements_dev.txt)
- [run_pytest.sh](run_pytest.sh)
- [test/test_trainer.py](test/test_trainer.py)
- [training/__init__.py](training/__init__.py)

</details>



This page provides documentation for developers who want to contribute to or extend the Dolly project. It covers setting up the development environment, running tests, and contribution guidelines.

For information about the training system implementation, see [Training System](#2). For information about the inference system, see [Inference System](#4).

## Development Environment Setup

To set up a development environment for Dolly, you need to install the required development dependencies:

```bash
pip install -r requirements.txt  # Main project dependencies
pip install -r requirements_dev.txt  # Development dependencies
```

The `requirements_dev.txt` file includes additional dependencies specifically for development:

| Dependency | Version | Purpose |
|------------|---------|---------|
| pytest | 7.1.2 | Testing framework |
| pytest-cov | 3.0.0 | Test coverage reporting |
| torchvision | 0.14.1 | PyTorch utilities |

```mermaid
graph TD
    subgraph "Development Environment"
        A["requirements_dev.txt"] -->|includes| B["requirements.txt"]
        A -->|includes| C["pytest==7.1.2"]
        A -->|includes| D["pytest-cov==3.0.0"]
        A -->|includes| E["torchvision==0.14.1"]
    end
```

Sources: [requirements_dev.txt:1-4]()

## Testing Framework

Dolly uses pytest as its testing framework. Tests are organized in the `test/` directory and validate core functionality of the system.

### Running Tests

The repository includes a shell script that simplifies running tests with coverage reporting:

```bash
./run_pytest.sh
```

This script runs pytest with the following configuration:
- Measures code coverage for the `dolly` package
- Generates HTML coverage reports
- Outputs coverage summary to terminal
- Checks branch coverage

```mermaid
graph TD
    subgraph "Test Execution Flow"
        A["run_pytest.sh"] -->|executes| B["python -m pytest"]
        B -->|with option| C["--cov=dolly"]
        B -->|with option| D["--cov-report=html"]
        B -->|with option| E["--cov-report=term"]
        B -->|with option| F["--cov-branch"]
        B -->|runs| G["Test Files"]
        G -->|including| H["test/test_trainer.py"]
    end
```

Sources: [run_pytest.sh:5-10]()

### Test Structure

The test suite validates key components of the Dolly system. For example, `test_trainer.py` contains tests for the trainer module:

```mermaid
graph LR
    subgraph "test/test_trainer.py"
        A["test_tokenizer()"] -->|validates| B["Tokenizer Functionality"]
        C["test_load_training_dataset()"] -->|validates| D["Dataset Loading"]
    end
    
    subgraph "training/trainer.py"
        E["load_tokenizer()"] -->|implements| B
        F["load_training_dataset()"] -->|implements| D
    end
    
    A -->|imports from| E
    C -->|imports from| F
```

Sources: [test/test_trainer.py:1-11]()

The test file includes:

1. **Tokenizer Test**: Ensures the tokenizer correctly encodes and decodes text
   ```python
   def test_tokenizer():
       """Make sure we can encode and decode with the tokenizer"""
       tokenizer = load_tokenizer()
       assert tokenizer.decode(tokenizer.encode("Hello Dolly!")) == "Hello Dolly!"
   ```

2. **Dataset Loading Test**: Verifies the training dataset loads correctly and contains sufficient data
   ```python
   def test_load_training_dataset():
       """Make sure we can load the training dataset and it has records"""
       dataset = load_training_dataset()
       assert dataset.num_rows > 50_000
   ```

Sources: [test/test_trainer.py:3-11]()

## Code Coverage

The project uses pytest-cov for measuring test coverage. Coverage configuration is specified in `.coveragerc`:

```
[report]
exclude_lines =
    pragma: no cover
    if TYPE_CHECKING:
    raise NotImplementedError
    if __name__ == "__main__":
```

This configuration excludes certain patterns from coverage reporting:
- Lines marked with `# pragma: no cover`
- Type checking blocks
- Unimplemented methods raising `NotImplementedError`
- Script entry points

To view coverage reports after running tests:
- Check the terminal output for a summary
- Open `htmlcov/index.html` in a browser for detailed reports

Sources: [.coveragerc:1-6](), [run_pytest.sh:5-10]()

## Contributing Guidelines

The Dolly project welcomes community contributions. As stated in `CONTRIBUTING.md`:

> We happily welcome contributions to Dolly. We use GitHub Issues to track community reported issues and GitHub Pull Requests for accepting changes.

```mermaid
graph TD
    subgraph "Contribution Workflow"
        A["Identify Issue/Feature"] --> B["Fork Repository"]
        B --> C["Clone Fork Locally"]
        C --> D["Create Feature Branch"]
        D --> E["Implement Changes"]
        E --> F["Write/Update Tests"]
        F --> G["Run Tests with run_pytest.sh"]
        G -->|Tests Pass| H["Submit Pull Request"]
        G -->|Tests Fail| E
        H --> I["Code Review Process"]
        I -->|Changes Requested| E
        I -->|Approved| J["Merge to Main Branch"]
    end
```

Sources: [CONTRIBUTING.md:1]()

### Development Best Practices

When contributing to Dolly:

1. **Test Your Changes**: Ensure all tests pass and add tests for new functionality
2. **Maintain Code Coverage**: Use the coverage reports to ensure your code is well-tested
3. **Document Your Work**: Update documentation to reflect your changes
4. **Submit Focused PRs**: Keep pull requests focused on a single issue or feature

## Development Tools Overview

The repository includes several tools to assist with development:

| Tool | Purpose | Location |
|------|---------|----------|
| `run_pytest.sh` | Script for running tests with coverage | Root directory |
| `.coveragerc` | Configuration for code coverage reporting | Root directory |
| `requirements_dev.txt` | Specification of development dependencies | Root directory |

Sources: [run_pytest.sh:1-10](), [.coveragerc:1-6](), [requirements_dev.txt:1-4]()

These tools form an integrated development environment that helps maintain code quality through automated testing and coverage reporting.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [pytest.ini](pytest.ini)
- [requirements_dev.txt](requirements_dev.txt)
- [run_pytest.sh](run_pytest.sh)
- [test/test_trainer.py](test/test_trainer.py)
- [training/__init__.py](training/__init__.py)

</details>



This document describes the testing framework used in the Dolly repository, including how tests are organized, configured, and run. The testing framework ensures the reliability and correctness of the core components involved in fine-tuning large language models for instruction following.

For information about contributing to the Dolly project, see [Contributing Guidelines](#5.2).

## Overview of Testing Architecture

The Dolly project uses pytest as its primary testing framework with additional configuration for code coverage reporting. The testing framework is designed to validate core functionality including data processing, model loading, and tokenization operations.

```mermaid
flowchart TD
    A["pytest Test Runner"] --> B["test/ Directory"]
    B --> C["test_trainer.py"]
    C --> D["TokenizerTests"]
    C --> E["DatasetTests"]
    
    A --> F["Coverage Reports"]
    F --> G["HTML Report"]
    F --> H["Terminal Report"]
    
    I["run_pytest.sh"] --> A
    J["pytest.ini"] --> A
    K[".coveragerc"] --> F
```

Sources: [test/test_trainer.py](), [run_pytest.sh](), [pytest.ini](), [.coveragerc]()

## Test Dependencies and Setup

The testing framework requires specific development dependencies beyond the regular project requirements. These dependencies are defined in the `requirements_dev.txt` file.

| Dependency | Version | Purpose |
|------------|---------|---------|
| pytest | 7.1.2 | Core testing framework |
| pytest-cov | 3.0.0 | Code coverage reporting |
| torchvision | 0.14.1 | Supporting dependency for testing |

The project uses several configuration files to control test execution:

1. `pytest.ini` - Configures pytest to look for tests in the `test` directory and sets the log level to INFO
2. `.coveragerc` - Configures coverage reporting to exclude certain code patterns
3. `requirements_dev.txt` - Specifies the dependencies needed for testing

```mermaid
graph TD
    subgraph "Configuration Files"
        A["pytest.ini"] --> B["Test Directory Configuration"]
        A --> C["Log Level Settings"]
        
        D[".coveragerc"] --> E["Coverage Exclusion Rules"]
        
        F["requirements_dev.txt"] --> G["Testing Dependencies"]
    end
    
    subgraph "Test Execution"
        H["run_pytest.sh"] --> I["pytest Command"]
        I --> J["Coverage Reporting"]
        J --> K["HTML Output"]
        J --> L["Terminal Output"]
        J --> M["Branch Coverage"]
    end
    
    G --> I
    B --> I
    C --> I
    E --> J
```

Sources: [requirements_dev.txt](), [pytest.ini](), [.coveragerc](), [run_pytest.sh]()

## Running Tests

The Dolly project provides a convenience script `run_pytest.sh` for running tests with appropriate coverage options. This script configures pytest to:

1. Run tests with code coverage reporting for the `dolly` package
2. Generate both HTML and terminal coverage reports
3. Include branch coverage in the reports

To run the tests, execute the following command from the project root:

```bash
./run_pytest.sh
```

You can also pass additional pytest arguments by appending them to the command:

```bash
./run_pytest.sh -v test/test_trainer.py
```

For manual test execution without the script, you can run pytest directly with similar options:

```bash
python -m pytest --cov=dolly --cov-report=html --cov-report=term --cov-branch
```

Sources: [run_pytest.sh]()

## Test Structure and Organization

Tests in the Dolly project are organized in the `test` directory as specified in `pytest.ini`. The current test files include:

- `test_trainer.py` - Tests for the training module functionality

The testing approach focuses on validating core functionality of the training components:

1. **Tokenizer Tests** - Verify that the tokenizer correctly encodes and decodes text
2. **Dataset Tests** - Ensure the training dataset loads properly and contains the expected number of records

```mermaid
classDiagram
    class TestTrainer {
        +test_tokenizer()
        +test_load_training_dataset()
    }
    
    class TrainingModule {
        +load_tokenizer()
        +load_training_dataset()
    }
    
    TestTrainer ..> TrainingModule : tests
```

Sources: [test/test_trainer.py](), [pytest.ini]()

## Test Implementation Examples

The current tests in `test_trainer.py` demonstrate the testing approach for key components:

### Tokenizer Testing

The tokenizer test verifies that the tokenizer from the training module can correctly encode and decode text:

```python
def test_tokenizer():
    """Make sure we can encode and decode with the tokenizer"""
    tokenizer = load_tokenizer()
    assert tokenizer.decode(tokenizer.encode("Hello Dolly!")) == "Hello Dolly!"
```

This test ensures that the tokenizer maintains text fidelity through the encode-decode cycle, which is critical for proper model training and inference.

### Dataset Loading Testing

The dataset loading test verifies that the training dataset can be loaded and contains a sufficient number of records:

```python
def test_load_training_dataset():
    """Make sure we can load the training dataset and it has records"""
    dataset = load_training_dataset()
    assert dataset.num_rows > 50_000
```

This test confirms that the dataset used for instruction tuning contains more than 50,000 rows, ensuring adequate data for fine-tuning the language models.

Sources: [test/test_trainer.py]()

## Coverage Configuration

The Dolly project uses the `.coveragerc` file to configure coverage reporting. This configuration excludes certain code patterns from coverage reporting:

1. Lines with `pragma: no cover` comments
2. Type checking blocks (`if TYPE_CHECKING:`)
3. Unimplemented methods (`raise NotImplementedError`)
4. Script entry points (`if __name__ == "__main__":`)

```mermaid
graph TD
    A[".coveragerc"] --> B["Coverage Report Configuration"]
    B --> C["Excluded Patterns"]
    C --> D["pragma: no cover"]
    C --> E["Type Checking"]
    C --> F["NotImplementedError"]
    C --> G["Main Script Entry Points"]
    
    H["run_pytest.sh"] --> I["Generate Coverage"]
    I --> J["HTML Report"]
    I --> K["Terminal Report"]
    B --> I
```

Sources: [.coveragerc](), [run_pytest.sh]()

## Adding New Tests

When extending the functionality of the Dolly project, it's important to add corresponding tests. New tests should be added to the `test` directory and follow the existing patterns:

1. Use meaningful test names that describe what functionality is being tested
2. Include docstrings that explain the purpose of each test
3. Write assertions that verify the expected behavior
4. Focus on testing public interfaces rather than implementation details

For components that interact with external services or have complex dependencies, consider using appropriate mocking techniques to isolate the functionality being tested.

Sources: [test/test_trainer.py](), [pytest.ini]()

## Integration with Development Workflow

The testing framework integrates with the development workflow through the development requirements. Developers should install these requirements using:

```bash
pip install -r requirements_dev.txt
```

This installs pytest and related dependencies needed to run the tests. The recommended development workflow is:

1. Install development dependencies
2. Make code changes
3. Run tests using `./run_pytest.sh`
4. Review coverage reports to ensure adequate test coverage
5. Fix any failing tests or add tests for new functionality

Sources: [requirements_dev.txt](), [run_pytest.sh]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)

</details>



## Purpose and Scope

This document outlines the guidelines and processes for contributing to the Dolly project. It is intended for developers who wish to contribute code, documentation, or other improvements to the Dolly codebase. For information about the overall development and testing framework, please see [Development & Testing](#5).

The Dolly project welcomes contributions from the community to improve its instruction-following language model fine-tuning capabilities.

Sources: [CONTRIBUTING.md:1-1]()

## Contribution Process Overview

The contribution workflow for the Dolly project follows standard open source practices, utilizing GitHub as the platform for collaboration.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Fork Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{Approved?}
    J -->|Yes| K["Merge to Main"]
    J -->|No| D
    
    subgraph "Issue Tracking"
        L["Create Issue"] --> M["Issue Discussion"]
        M --> N["Issue Assignment"]
    end
    
    L -.-> C
```

Sources: [CONTRIBUTING.md:1-1]()

## Getting Started

### Repository Setup

To begin contributing to Dolly, you'll need to set up your development environment:

1. Fork the Dolly repository on GitHub (https://github.com/databrickslabs/dolly)
2. Clone your fork locally
3. Set up the development environment according to the installation requirements

```mermaid
flowchart LR
    subgraph "GitHub"
        A["databrickslabs/dolly"] --> B["your-username/dolly"]
    end
    
    subgraph "Local Environment"
        C["Clone Repository"]
        D["Install Dependencies"]
        E["Set Up GPU Config"]
    end
    
    B --> C
    C --> D
    D --> E
```

Sources: [CONTRIBUTING.md:1-1]()

### Understanding the Codebase

Before making contributions, familiarize yourself with the key components of the Dolly system:

| Component | Description | Key Files |
|-----------|-------------|-----------|
| Training System | Core training functionality | train_dolly.py, training/trainer.py |
| Text Generation | Generation pipeline for inference | training/generate.py |
| Configuration | Hardware-specific configs | configs/*.json |
| Constants | Prompt templates and system constants | training/consts.py |

For a more comprehensive understanding of the system architecture, refer to [Overview](#1).

## Issue Tracking

The Dolly project uses GitHub Issues to track bugs, feature requests, and other contributions.

### Creating Issues

When creating an issue:

1. Check existing issues to avoid duplicates
2. Use a clear, descriptive title
3. Provide detailed reproduction steps for bugs
4. For feature requests, explain the use case and benefits

### Issue Labels

Issues are categorized using labels to help with prioritization and organization:

| Label | Purpose |
|-------|---------|
| bug | Something isn't working correctly |
| enhancement | New feature or improvement |
| documentation | Documentation-related issues |
| good first issue | Good for newcomers |
| help wanted | Extra attention needed |

Sources: [CONTRIBUTING.md:1-1]()

## Pull Request Process

Contributions to Dolly are made through pull requests (PRs) from your fork to the main repository.

```mermaid
flowchart LR
    subgraph "Code Changes"
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Implement Changes"]
        C --> D["Test Changes"]
        D --> E["Commit & Push"]
    end
    
    subgraph "Pull Request"
        F["Create PR"] --> G["Code Review"]
        G --> H["Address Feedback"]
        H --> I["PR Approved"]
        I --> J["Merge to Main"]
    end
    
    E --> F
    H --> G
```

### Pull Request Guidelines

When submitting a pull request:

1. Create a branch with a descriptive name (e.g., `fix-training-prompt-format`)
2. Include a clear PR description explaining the changes
3. Reference any related issues using GitHub's issue linking (e.g., "Fixes #123")
4. Ensure all tests pass
5. Update documentation as needed

### Code Review Process

All contributions undergo code review before being merged:

1. Maintainers will review the code for quality, correctness, and adherence to project standards
2. Address all reviewer comments and suggestions
3. Once approved, a maintainer will merge the PR

Sources: [CONTRIBUTING.md:1-1]()

## Development Standards

### Code Style

Follow these coding standards when contributing to Dolly:

1. Maintain consistent style with the existing codebase
2. Use meaningful variable and function names
3. Add comments for complex logic
4. Break large functions into smaller, focused ones

### Testing Requirements

All code contributions should include appropriate tests:

1. For new features, add tests that verify the functionality
2. For bug fixes, add tests that would have caught the bug
3. Ensure all existing tests continue to pass

See [Testing Framework](#5.1) for more details on Dolly's testing infrastructure.

### Documentation

Documentation is an essential part of any contribution:

1. Update docstrings for modified functions
2. Add inline comments for complex code
3. Update relevant wiki pages when changing system behavior
4. For significant changes, consider updating README.md

## Relationship to Codebase

The following diagram illustrates how contributions relate to the major components of the Dolly codebase:

```mermaid
graph TD
    subgraph "Contribution Areas"
        A["Training Improvements"] 
        B["Inference Optimizations"]
        C["Hardware Configurations"]
        D["Documentation"]
        E["Testing"]
    end
    
    subgraph "Codebase Components"
        F["train_dolly.py"]
        G["training.trainer"]
        H["training.generate"]
        I["training.consts"]
        J["GPU Configs"]
        K["Tests"]
    end
    
    A --> F
    A --> G
    B --> H
    B --> I
    C --> J
    D --> F & G & H & I & J
    E --> K
    
    subgraph "External Interfaces"
        L["DeepSpeed"]
        M["Pythia Models"]
        N["Dolly-15k Dataset"]
    end
    
    A -.-> L
    A -.-> M
    A -.-> N
```

Sources: [CONTRIBUTING.md:1-1]()

## License and Copyright

### License

The Dolly project is licensed under the Apache License 2.0. All contributions must be compatible with this license.

Key points about the Apache License 2.0:

1. You can freely use, modify, and distribute the code
2. You must include the original copyright notice
3. You must indicate significant changes made to the code
4. The license provides an express grant of patent rights

### Contributor License Agreement

By submitting a contribution, you agree that your contributions will be licensed under the same Apache License 2.0 that covers the project. All contributions intentionally submitted for inclusion are covered by the existing license without additional terms or conditions.

```mermaid
flowchart TD
    A["Contribution"] --> B{"License Compliance Check"}
    B -->|Compliant| C["Review Process"]
    B -->|Non-compliant| D["Request Changes"]
    C --> E["Merge to Codebase"]
    
    subgraph "Legal Framework"
        F["Apache License 2.0"]
        G["Copyright Notice"]
        H["Patent Grant"]
    end
    
    F --> B
```

Sources: [LICENSE:1-202](), [NOTICE:1-6]()

## Communication Channels

Stay connected with the Dolly community through these channels:

1. GitHub Issues for bug reports and feature requests
2. Pull Request discussions for code reviews
3. GitHub Discussions for general questions and ideas

## Best Practices for Specific Components

### Training System Contributions

When contributing to the training system:

1. Ensure compatibility with the various GPU configurations
2. Test changes with different model sizes if possible
3. Verify that DeepSpeed integration continues to work
4. Document any changes to training parameters

### Generation Pipeline Contributions

For improvements to the generation pipeline:

1. Maintain backward compatibility with existing models
2. Test with different prompt formats
3. Benchmark performance before and after changes
4. Update relevant documentation

### Configuration Contributions

When modifying or adding hardware configurations:

1. Clearly document the hardware environment
2. Include performance benchmarks
3. Explain optimization choices
4. Test with at least one model size

Sources: [CONTRIBUTING.md:1-1]()

## Conclusion

Your contributions to Dolly help improve the system for instruction-tuning large language models. By following these guidelines, you'll help maintain a high-quality, well-documented codebase that benefits the entire community.

For more information about the development and testing framework, see [Development & Testing](#5), and for details about the testing framework specifically, see [Testing Framework](#5.1).