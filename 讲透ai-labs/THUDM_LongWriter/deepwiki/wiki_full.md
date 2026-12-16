# Page: LongWriter Overview

# LongWriter Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_jp.md](README_jp.md)
- [README_zh.md](README_zh.md)

</details>



LongWriter is a system designed to enable long-form text generation (10,000+ words) from large language models (LLMs). This page documents the core architecture, components, and workflow of the LongWriter repository. For information about deployment options, see [Deployment Options](#5).

Sources: [README.md:1-50]()

## System Architecture

LongWriter comprises five main components that work together to enable ultra-long text generation:

```mermaid
graph TD
    subgraph "Core Components"
        Models["LongWriter Models<br>(LongWriter-glm4-9b & LongWriter-llama3.1-8b)"]
        Training["Training Pipeline<br>(LongAlign-based)"]
        AgentWrite["AgentWrite Pipeline<br>(Data Construction)"]
        Deployment["Deployment Options<br>(transformers & vllm)"]
        Evaluation["Evaluation System<br>(LongBench-Write & LongWrite-Ruler)"]
    end
    
    AgentWrite -->|"Creates training data"| Training
    Training -->|"Produces"| Models
    Models -->|"Assessed by"| Evaluation
    Models -->|"Used in"| Deployment
```

The LongWriter system begins with the AgentWrite pipeline creating high-quality, long-form training data. This data is then used to train specialized LongWriter models through a training pipeline based on LongAlign. The resulting models are deployed using various methods and evaluated for both quality and length capabilities.

Sources: [README.md:5-27]()

## LongWriter Models

LongWriter provides two pre-trained models:

1. **LongWriter-glm4-9b**: Based on GLM-4-9B
2. **LongWriter-llama3.1-8b**: Based on Meta-Llama-3.1-8B

These models correspond to "LongWriter-9B-DPO" and "LongWriter-8B" in the research paper. Both models are designed to generate ultra-long texts exceeding 10,000 words while maintaining coherence and quality.

Sample usage:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", torch_dtype=torch.bfloat16, trust_remote_code=True, device_map="auto")
model = model.eval()
query = "Write a 10000-word China travel guide"
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768, temperature=0.5)
print(response)
```

Sources: [README.md:28-44]()

## Data and Training Flow

The LongWriter training process involves multiple stages, from data generation to model fine-tuning:

```mermaid
flowchart TD
    A["Raw Writing Instructions"] --> B["plan.py"]
    B -->|"Planning"| C["Content Plans"]
    C --> D["write.py"]
    D -->|"Paragraph Generation"| E["LongWriter-6k Dataset"]
    
    E -->|"Data Loading"| F["pre_tokenize_glm4.py / pre_tokenize_llama3.py"]
    F -->|"Tokenized Data"| G["sort_and_group.py"]
    G -->|"Organized Data"| H["main.py"]
    
    subgraph "Base Models"
        I["GLM-4-9B"]
        J["Meta-Llama-3.1-8B"]
    end
    
    I --> H
    J --> H
    
    H -->|"LoRA Fine-tuning"| K["LongWriter-glm4-9b"]
    H -->|"LoRA Fine-tuning"| L["LongWriter-llama3.1-8b"]
```

The process begins with the AgentWrite pipeline generating training data using a two-stage approach: planning with `plan.py` and writing with `write.py`. The resulting LongWriter-6k dataset is preprocessed, tokenized, and organized before being used to fine-tune base models (GLM-4-9B and Meta-Llama-3.1-8B) using LoRA techniques.

Sources: [README.md:50-68]()

## AgentWrite Pipeline

The AgentWrite pipeline is a critical component of the LongWriter system, responsible for creating ultra-long output training data:

```mermaid
sequenceDiagram
    participant "Input" as input
    participant "plan.py" as plan
    participant "GPT-4o API" as gpt4o
    participant "write.py" as write
    participant "LongWriter-6k" as dataset
    
    input->>plan: Writing instruction
    plan->>gpt4o: Send instruction with plan prompt
    gpt4o->>plan: Return paragraph-by-paragraph plan
    plan->>write: Pass instruction and plan
    
    loop For each paragraph
        write->>gpt4o: Send instruction, plan, current text, and step
        gpt4o->>write: Generate next paragraph
        write->>write: Update current text
    end
    
    write->>dataset: Store complete long-form content
```

The pipeline works in two main stages:
1. **Planning Stage**: Using `plan.py`, the system takes a writing instruction and generates a detailed content plan with paragraph-by-paragraph guidance.
2. **Writing Stage**: Using `write.py`, the system progressively builds the long-form content based on the plan, adding one paragraph at a time to maintain coherence.

This approach enables the creation of coherent ultra-long texts that serve as high-quality training data for the LongWriter models.

Sources: [README.md:51-56]()

## Training Process

The training process builds on the LongAlign codebase with adaptations for the LongWriter models:

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
        +pack_loss: bool
    }
    
    class DataArguments {
        +train_file: str
        +batch_method: str
    }
    
    class TrainingArguments {
        +lora_enable: bool
        +lora_rank: int
        +lora_alpha: int
    }
    
    class DataLoader {
        +load_dataset()
        +preprocess()
    }
    
    class Trainer {
        +train()
        +save_model()
    }
    
    DataArguments --> DataLoader
    ModelArguments --> Trainer
    TrainingArguments --> Trainer
    DataLoader --> Trainer
```

The training process involves:
1. Loading and preprocessing the LongWriter-6k dataset
2. Configuring LoRA parameters for efficient fine-tuning
3. Training the base models with the processed data
4. Saving the resulting LongWriter models

The training code is located in the `train/` directory and builds upon the LongAlign framework with modifications for the specific needs of LongWriter.

Sources: [README.md:60-68]()

## Deployment Options

LongWriter offers multiple deployment methods to accommodate different needs:

```mermaid
flowchart LR
    A["LongWriter Models"] --> B{"Deployment Method"}
    
    B -->|"transformers"| C["Standard Deployment"]
    C -->|"model.chat()"| D["Text Generation"]
    
    B -->|"vllm"| E["Fast Deployment"]
    E -->|"vllm_inference.py"| F["10,000+ words in one minute"]
    
    B -->|"Web Demo"| G["Interactive Interface"]
    G -->|"trans_web_demo.py"| H["Gradio UI"]
```

Three main deployment options are available:
1. **Standard Transformers**: Using the Transformers library for straightforward deployment
2. **vLLM Acceleration**: Using vLLM for high-performance inference (generating 10,000+ words in just one minute)
3. **Web Demo**: Interactive interface using Gradio UI via `trans_web_demo.py`

The repository provides implementation details and example code for each deployment method.

Sources: [README.md:44-49]()

## Evaluation System

LongWriter uses two benchmarks to evaluate model performance:

```mermaid
flowchart TD
    A["LongWriter Models"] --> B["pred.py<br>Generate Responses"]
    
    C["LongBench-Write<br>Quality & Length Benchmark"] --> B
    D["LongWrite-Ruler<br>Maximum Length Test"] --> B
    
    B --> E["eval_quality.py"]
    B --> F["eval_length.py"]
    
    G["GPT-4o<br>Quality Judge"] --> E
    
    E -->|"Quality Score (Sq)"| H["Evaluation Results"]
    F -->|"Length Score (Sl)"| H
```

1. **LongBench-Write**: Focuses on measuring the quality and length of long-form outputs
2. **LongWrite-Ruler**: Serves as a stress test for the model's maximum output length capability

The evaluation process involves:
1. Generating responses using `pred.py`
2. Evaluating quality using `eval_quality.py` (with GPT-4o as judge)
3. Measuring length metrics using `eval_length.py`

The evaluation code and data are available in the `evaluation/` directory.

Sources: [README.md:70-82]()

## System Requirements

To effectively use LongWriter, the following requirements must be met:

| Component | Requirement |
|-----------|-------------|
| Python | 3.8+ |
| transformers | ≥ 4.43.0 |
| torch | Recent version with CUDA support |
| vllm (optional) | For fast inference |
| FlashAttention 2 | For training |

For deployment, it's recommended to use `transformers>=4.43.0` to ensure compatibility with the LongWriter models.

Sources: [README.md:31-32]()

## Performance and Results

LongWriter models demonstrate significant improvements in long-form text generation, as shown in benchmark results:

| Model | Quality Score (Sq) | Length Score (Sl) | Max Length |
|-------|-------------------|-------------------|------------|
| LongWriter-glm4-9b | High | High | 10,000+ words |
| LongWriter-llama3.1-8b | High | High | 10,000+ words |
| Base models | Lower | Lower | Typically < 5,000 words |

The LongWriter models excel at maintaining coherence and quality while generating ultra-long texts, outperforming base models on both quality and length metrics.

Sources: [README.md:79-82]()

## Key Files and Directories

| Path | Description |
|------|-------------|
| `agentwrite/plan.py` | Implements the planning stage of the AgentWrite pipeline |
| `agentwrite/write.py` | Implements the writing stage of the AgentWrite pipeline |
| `train/` | Contains training code based on LongAlign |
| `evaluation/` | Contains evaluation code and benchmarks |
| `evaluation/pred.py` | Generates model responses for evaluation |
| `evaluation/eval_quality.py` | Evaluates the quality of generated texts |
| `evaluation/eval_length.py` | Evaluates the length metrics of generated texts |
| `trans_web_demo.py` | Implements the web demo interface |
| `vllm_inference.py` | Implements fast inference using vLLM |

Sources: [README.md:18-77]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for installing the LongWriter system and setting up its required dependencies. It covers hardware prerequisites, software dependencies, installation procedures, and deployment options for running LongWriter models to generate 10,000+ word long-form content.

For information about using LongWriter after installation, see the [Quick Start Guide](#1.2) page.

## System Requirements

### Hardware Requirements

LongWriter is designed to run on machines with CUDA-compatible GPUs. The specific requirements depend on the model being used:

- **LongWriter-glm4-9b**: Minimum 16GB GPU VRAM recommended
- **LongWriter-llama3.1-8b**: Minimum 16GB GPU VRAM recommended

For generating extremely long outputs (10,000+ words), higher GPU memory may be beneficial. The system has been tested on consumer GPUs like NVIDIA RTX 3090/4090 and professional GPUs like NVIDIA A100.

### Software Requirements

The following software environment is required:

- Python 3.8 or higher
- CUDA 11.7 or higher (for GPU acceleration)
- Git (for cloning the repository)

Sources: [README.md:31-33](), [requirements.txt]()

## Installation Process

The installation of LongWriter consists of the following steps:

### Installation Flow

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Models"]
    C --> D["Verify Installation"]
```

### 1. Clone the Repository

First, clone the LongWriter repository from GitHub:

```bash
git clone https://github.com/THUDM/LongWriter.git
cd LongWriter
```

### 2. Install Dependencies

Install the required Python packages using pip:

```bash
pip install -r requirements.txt
```

This will install all the necessary dependencies listed in the requirements.txt file.

Sources: [requirements.txt]()

### 3. Install Optional Dependencies

For vLLM-based deployment (optional, for faster inference), install vLLM:

```bash
pip install vllm
```

Sources: [README.md:49]()

## Core Dependencies

LongWriter relies on several key Python packages:

| Dependency | Version | Purpose |
|------------|---------|---------|
| tqdm | Any | Progress bar utility |
| numpy | Any | Numerical computation library |
| torch | ≥2.2.0 | PyTorch for deep learning |
| transformers | ≥4.43.0 | Hugging Face Transformers library |
| datasets | Any | Hugging Face Datasets library |
| einops | ≥0.8.0 | Tensor operations library |

Sources: [requirements.txt](), [README.md:32]()

## LongWriter Model Installation

### Model Architecture

```mermaid
graph TD
    subgraph "LongWriter_Models"
        glm4["LongWriter-glm4-9b"]
        llama3["LongWriter-llama3.1-8b"]
    end
    
    subgraph "Base_Models"
        glm4base["THUDM/glm-4-9b"]
        llamabase["meta-llama/Meta-Llama-3.1-8B"]
    end
    
    glm4base --> glm4
    llamabase --> llama3
    
    subgraph "Model_Loading"
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        AutoModelForCausalLM["AutoModelForCausalLM.from_pretrained()"]
    end
    
    glm4 --> AutoTokenizer
    glm4 --> AutoModelForCausalLM
    llama3 --> AutoTokenizer
    llama3 --> AutoModelForCausalLM
    
    subgraph "Runtime_Objects"
        tokenizer["tokenizer"]
        model["model"]
        chat["model.chat()"]
    end
    
    AutoTokenizer --> tokenizer
    AutoModelForCausalLM --> model
    model --> chat
```

LongWriter provides two pre-trained models:

1. **LongWriter-glm4-9b**: Based on GLM-4-9B
2. **LongWriter-llama3.1-8b**: Based on Meta-Llama-3.1-8B

These models can be downloaded automatically using the Hugging Face `transformers` library or manually from the Hugging Face Hub.

Sources: [README.md:34-44]()

### Transformers-based Deployment

The standard way to load and use LongWriter models is through the Transformers library:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                             torch_dtype=torch.bfloat16, 
                                             trust_remote_code=True, 
                                             device_map="auto")
model = model.eval()

# Generate content
query = "Write a 10000-word China travel guide"
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768, temperature=0.5)
print(response)
```

The first time you run this code, the model will be automatically downloaded from the Hugging Face Hub.

Sources: [README.md:35-44]()

## Deployment Options

### Deployment Architecture

```mermaid
flowchart LR
    subgraph "LongWriter_Code_Files"
        trans_web_demo["trans_web_demo.py"]
        vllm_inference["vllm_inference.py"]
    end
    
    subgraph "Deployment_Methods"
        transformer_deploy["Transformers Deployment"]
        vllm_deploy["vLLM Deployment"]
        web_demo["Web Demo Deployment"]
    end
    
    transformer_deploy --- AutoTokenizer_AutoModel["AutoTokenizer +\nAutoModelForCausalLM"]
    vllm_deploy --- vllm_inference
    web_demo --- trans_web_demo
    
    subgraph "Performance_Features"
        standard_gen["Standard Generation"]
        fast_gen["Fast Generation\n(10,000+ words in one minute)"]
        interactive["Interactive Interface"]
    end
    
    transformer_deploy --> standard_gen
    vllm_deploy --> fast_gen
    web_deploy --> interactive
```

LongWriter offers three deployment options:

1. **Standard Transformers Deployment**
   - Uses the Hugging Face Transformers library
   - Suitable for most use cases

2. **vLLM Deployment (High-Performance)**
   - Enables ultra-fast generation (10,000+ words in one minute)
   - Run using the provided script:
     ```bash
     CUDA_VISIBLE_DEVICES=0 python vllm_inference.py
     ```

3. **Web Demo Deployment**
   - Provides an interactive Gradio interface
   - Deploy using:
     ```bash
     CUDA_VISIBLE_DEVICES=0 python trans_web_demo.py
     ```

Sources: [README.md:45-49]()

## Verifying Installation

To verify that LongWriter has been installed correctly, run the example code provided in the Transformers-based deployment section with a short prompt.

If the installation is successful, you should see a generated response to your prompt.

## Troubleshooting Common Issues

### CUDA Out of Memory Errors

If you encounter CUDA out of memory errors:
- Try reducing `max_new_tokens` when generating
- Use model parallelism with `device_map="auto"` (as shown in the example)
- Consider using a GPU with more VRAM

### Model Loading Errors

If you have issues loading the models:
- Ensure you're using `transformers>=4.43.0`
- Make sure to include `trust_remote_code=True` when loading models
- Check your internet connection when downloading models from Hugging Face

### vLLM Installation Issues

If you encounter problems with vLLM:
- Verify CUDA compatibility
- Check the official vLLM documentation for installation guidance

Sources: [README.md:32]()

## Environment Management Tips

It's recommended to create a dedicated virtual environment for LongWriter:

```bash
# Using venv
python -m venv longwriter_env
source longwriter_env/bin/activate  # Linux/Mac
longwriter_env\Scripts\activate      # Windows

# Or using conda
conda create -n longwriter python=3.9
conda activate longwriter
```

This helps isolate dependencies and avoid conflicts with other Python packages.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trans_web_demo.py](trans_web_demo.py)
- [vllm_inference.py](vllm_inference.py)

</details>



This guide provides the essential instructions for setting up and using LongWriter models to generate long-form content (10,000+ words) with minimal setup. For more in-depth information about the model capabilities, see [Model Capabilities](#2.1).

## Installation Requirements

Before using LongWriter, ensure you have the necessary dependencies installed:

```bash
# For standard deployment with transformers
pip install transformers>=4.43.0 torch

# For high-speed inference with vLLM
pip install vllm transformers>=4.43.0 torch
```

Sources: [README.md:31-32]()

## Basic Usage with Transformers

The simplest way to use LongWriter is through the Transformers library. The following example shows how to load the model and generate content:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                             torch_dtype=torch.bfloat16, 
                                             trust_remote_code=True, 
                                             device_map="auto")
model = model.eval()

# Generate content
query = "Write a 10000-word China travel guide"
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768, temperature=0.5)
print(response)
```

This code loads the LongWriter-glm4-9b model and generates a response to the specified prompt. You can adjust the following parameters:
- `max_new_tokens`: Controls the maximum length of the generated text
- `temperature`: Controls the randomness of generation (lower values = more deterministic)

Sources: [README.md:35-44]()

## High-Speed Generation with vLLM

For significantly faster generation speeds (10,000+ words in just one minute), you can use vLLM:

```python
from vllm import LLM, SamplingParams

# Initialize the model with vLLM
model = LLM(
    model="THUDM/LongWriter-glm4-9b",
    dtype="auto",
    trust_remote_code=True,
    tensor_parallel_size=1,
    max_model_len=32768,
    gpu_memory_utilization=1,
)
tokenizer = model.get_tokenizer()

# Set up generation parameters
stop_token_ids = [tokenizer.eos_token_id, 
                  tokenizer.get_command("<|user|>"), 
                  tokenizer.get_command("<|observation|>")]
generation_params = SamplingParams(
    temperature=0.5,
    top_p=0.8,
    top_k=50,
    max_tokens=32768,
    repetition_penalty=1,
    stop_token_ids=stop_token_ids
)

# Generate text
query = "Write a 10000-word China travel guide"
input_ids = tokenizer.build_chat_input(query, history=[], role='user').input_ids[0].tolist()
outputs = model.generate(
    sampling_params=generation_params,
    prompt_token_ids=[input_ids],
)
output = outputs[0]
print(output.outputs[0].text)
```

This approach uses more efficient inference techniques and can generate content much faster than the standard Transformers implementation.

Sources: [vllm_inference.py:1-30](), [README.md:49]()

## Model Architecture and Usage Flow

Below is a diagram showing how LongWriter models are structured and used for generating long-form content:

```mermaid
flowchart LR
    subgraph "User Interaction"
        A["User Query"]
    end

    subgraph "LongWriter Models"
        B["tokenizer.build_chat_input()"]
        C["model.chat() / model.generate()"]
        D["Response Generation"]
    end

    subgraph "Output"
        E["10,000+ Word Document"]
    end

    A --> B
    B --> C
    C --> D
    D --> E

    style A stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:35-44](), [vllm_inference.py:22-29]()

## Deployment Options

LongWriter can be deployed in multiple ways depending on your needs:

```mermaid
flowchart TD
    A["LongWriter Models"] --> B{"Deployment Method"}
    
    B -->|"Transformers Library"| C["Standard Deployment"]
    C -->|"model.chat()"| D["Generated Text"]
    
    B -->|"vLLM"| E["High-Speed Deployment"]
    E -->|"model.generate()"| F["10,000+ words in one minute"]
    
    B -->|"Web Demo"| G["Interactive Interface"]
    G -->|"trans_web_demo.py"| H["Gradio UI"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

Sources: [README.md:28-49](), [trans_web_demo.py:1-143](), [vllm_inference.py:1-30]()

## Interactive Web Demo

For an interactive experience, you can run the included web demo:

```bash
CUDA_VISIBLE_DEVICES=0 python trans_web_demo.py
```

This launches a Gradio-based web interface where you can interact with the model through a chat-like UI.

The web demo provides additional controls for:
- Setting a system prompt
- Adjusting maximum output length
- Tuning generation parameters (top_p, temperature)
- Clearing conversation history

Sources: [README.md:45-48](), [trans_web_demo.py:107-142]()

## Web Demo Interface Components

```mermaid
classDiagram
    class "GradioWebInterface" {
        chatbot: Chatbot
        user_input: Textbox
        prompt_input: Textbox
        max_length: Slider
        top_p: Slider
        temperature: Slider
        submitBtn: Button
        pBtn: Button
        emptyBtn: Button
    }

    class "BackendFunctions" {
        user()
        set_prompt()
        predict()
    }

    "GradioWebInterface" -- "BackendFunctions" : uses
```

Sources: [trans_web_demo.py:107-142]()

## Available Models

There are two main models available:

| Model Name | Base Model | Parameters | HuggingFace Repository |
|------------|------------|------------|------------------------|
| LongWriter-glm4-9b | GLM-4-9B | 9B | THUDM/LongWriter-glm4-9b |
| LongWriter-llama3.1-8b | Meta-Llama-3.1-8B | 8B | THUDM/LongWriter-llama3.1-8b |

Both models are capable of generating 10,000+ word documents, but they have different underlying architectures and may perform differently on various writing tasks.

Sources: [README.md:34]()

## Generation Process Diagram

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as tokenizer.build_chat_input()
    participant Model as model.chat() / model.generate()
    participant Output as Generated Text

    User->>Tokenizer: Input prompt
    Note right of User: "Write a 10000-word guide"
    Tokenizer->>Model: Tokenized input
    Note right of Tokenizer: converts text to token IDs
    Model->>Model: Generate tokens
    Note right of Model: Uses stopping criteria and generation parameters
    Model->>Output: Decode tokens
    Output->>User: Return generated text
    Note right of Output: 10,000+ words of content
```

Sources: [README.md:35-44](), [vllm_inference.py:22-29]()

## Generation Parameters

The most important parameters for controlling text generation are:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| max_new_tokens / max_tokens | Maximum number of tokens to generate | 32768 |
| temperature | Controls randomness (lower=more deterministic) | 0.5-0.8 |
| top_p | Controls diversity of word selection | 0.8-1.0 |
| repetition_penalty | Penalizes repetitive text | 1.0-1.2 |

Adjusting these parameters lets you control the length, creativity, and style of the generated content.

Sources: [README.md:42](), [vllm_inference.py:14-21](), [trans_web_demo.py:86-96]()

That's it for the Quick Start Guide! For more detailed information about model training, refer to [Training Pipeline](#3), or for data construction methods, see [AgentWrite Pipeline](#4).

---

# Page: LongWriter Models

# LongWriter Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_jp.md](README_jp.md)
- [README_zh.md](README_zh.md)

</details>



## Purpose and Scope

This document provides technical details about the LongWriter models, which are designed to generate ultra-long-form content (10,000+ words) from long context LLMs. The document covers model architecture, capabilities, deployment options, and technical specifications for two primary models: LongWriter-glm4-9b and LongWriter-llama3.1-8b.

For information about how these models are trained, see [Training Pipeline](#3). For details on how training data is constructed, see [AgentWrite Pipeline](#4). For deployment instructions, see [Deployment Options](#5).

## Model Variants

LongWriter offers two primary model variants, based on different foundation models:

| Model | Base Model | Paper Reference | Parameters | Special Capabilities |
|-------|------------|-----------------|------------|----------------------|
| LongWriter-glm4-9b | GLM-4-9B | "LongWriter-9B-DPO" | 9B | Optimized generation quality with DPO tuning |
| LongWriter-llama3.1-8b | Meta-Llama-3.1-8B | "LongWriter-8B" | 8B | Enhanced generation efficiency |

Both models are designed to handle ultra-long text generation tasks, with the ability to produce coherent content exceeding 10,000 words.

Sources: [README.md:32-34]()

## Model Architecture Overview

```mermaid
flowchart TD
    subgraph "LongWriter System"
        FoundationModels["Foundation Models"]
        LWModels["LongWriter Models"]
        Deployment["Deployment Options"]
        
        subgraph "Foundation Models"
            GLM["GLM-4-9B"]
            Llama["Meta-Llama-3.1-8B"]
        end
        
        subgraph "LongWriter Models"
            LW1["LongWriter-glm4-9b"]
            LW2["LongWriter-llama3.1-8b"]
        end
        
        subgraph "Deployment Options"
            Trans["Transformers API"]
            VLLM["vLLM Inference"]
            Web["Web Demo"]
        end
        
        GLM --> LW1
        Llama --> LW2
        
        LW1 --> Trans
        LW1 --> VLLM
        LW1 --> Web
        
        LW2 --> Trans
        LW2 --> VLLM
        LW2 --> Web
    end
```

The diagram shows the relationship between foundation models, LongWriter models, and deployment options. The LongWriter models are built upon their respective foundation models through fine-tuning, and can be deployed through several methods.

Sources: [README.md:32-49]()

## Model Integration in Training Pipeline

```mermaid
flowchart LR
    subgraph "Training"
        Data["LongWriter-6k Dataset"]
        Process["Data Processing"]
        Train["LoRA Training"]
        BaseModels["Base Models"]
        LWModels["LongWriter Models"]
        
        subgraph "Data Processing"
            Tokenize["Pre-tokenization"]
            Sort["Sort and Group"]
        end
        
        subgraph "Base Models"
            GLM["GLM-4-9B"]
            Llama["Meta-Llama-3.1-8B"]
        end
        
        subgraph "LongWriter Models"
            LW1["LongWriter-glm4-9b"]
            LW2["LongWriter-llama3.1-8b"]
        end
        
        Data --> Tokenize
        Tokenize --> Sort
        Sort --> Train
        
        GLM --> Train
        Llama --> Train
        
        Train --> LW1
        Train --> LW2
    end
```

This diagram illustrates how the LongWriter models fit into the training pipeline. The process starts with the LongWriter-6k dataset, which undergoes pre-tokenization and organization before being used to fine-tune the base models (GLM-4-9B and Meta-Llama-3.1-8B) to create the LongWriter models.

Sources: [README.md:62-68]()

## Technical Implementation

The LongWriter models are implemented using the Transformers library. They can be loaded and used with the following code:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                             torch_dtype=torch.bfloat16, 
                                             trust_remote_code=True, 
                                             device_map="auto")
model = model.eval()

# Generate long-form content
query = "Write a 10000-word China travel guide"
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768, temperature=0.5)
```

The models use the `chat()` method for generating responses, which accepts parameters such as:
- `tokenizer`: The tokenizer associated with the model
- `query`: The input text prompt
- `history`: Chat history for maintaining context (empty list for initial interactions)
- `max_new_tokens`: Maximum number of tokens to generate (up to 32,768 for ultra-long content)
- `temperature`: Controls randomness in generation (lower values produce more deterministic outputs)

Sources: [README.md:35-44]()

## Performance Characteristics

### Generation Capacity

LongWriter models are specifically designed for generating ultra-long content:

| Feature | Capability |
|---------|------------|
| Maximum generation length | 10,000+ words |
| Token limit | Up to 32,768 tokens |
| Coherence maintenance | High coherence throughout long documents |

### Speed Benchmarks

When deployed with vLLM, LongWriter models achieve remarkable generation speed:

| Deployment Method | Generation Speed |
|-------------------|-----------------|
| Standard Transformers | Regular LLM speed |
| vLLM Deployment | 10,000+ words in one minute |

Sources: [README.md:18](), [README.md:49]()

## Evaluation Metrics

LongWriter models are evaluated using two specialized benchmarks:

1. **LongBench-Write**: Focuses on measuring both output quality and length
2. **LongWrite-Ruler**: A lightweight stress test for maximum output length

The evaluation combines two primary metrics:
- $S_q$: Quality score (assessed by GPT-4o as judge)
- $S_l$: Length score (measuring maximum length capabilities)

```mermaid
flowchart TD
    subgraph "Evaluation System"
        Models["LongWriter Models"]
        Benchmarks["Evaluation Benchmarks"]
        Metrics["Evaluation Metrics"]
        Results["Assessment Results"]
        
        subgraph "Models"
            LW1["LongWriter-glm4-9b"]
            LW2["LongWriter-llama3.1-8b"]
        end
        
        subgraph "Benchmarks"
            LBW["LongBench-Write"]
            LWR["LongWrite-Ruler"]
        end
        
        subgraph "Metrics"
            SQ["Quality Score (Sq)"]
            SL["Length Score (Sl)"]
        end
        
        Models --> Benchmarks
        Benchmarks --> Metrics
        Metrics --> Results
    end
```

This diagram shows how LongWriter models are evaluated through specialized benchmarks that measure both quality and length, producing comprehensive assessment results.

Sources: [README.md:71-77]()

## Deployment Options

LongWriter models support three deployment methods:

### 1. Transformers Deployment

Standard deployment using the Transformers library:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                            torch_dtype=torch.bfloat16, 
                                            trust_remote_code=True, 
                                            device_map="auto")
model = model.eval()
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768)
```

### 2. vLLM Deployment

High-speed deployment using vLLM:

```python
# See vllm_inference.py for implementation details
# Can generate 10,000+ words in just one minute
```

### 3. Web Demo Deployment

Interactive interface through Gradio:

```bash
CUDA_VISIBLE_DEVICES=0 python trans_web_demo.py
```

```mermaid
flowchart TB
    subgraph "Deployment Architecture"
        Models["LongWriter Models"]
        Methods["Deployment Methods"]
        Performance["Performance Characteristics"]
        
        subgraph "Models"
            LW1["LongWriter-glm4-9b"]
            LW2["LongWriter-llama3.1-8b"]
        end
        
        subgraph "Methods"
            Trans["transformers.model.chat()"]
            VLLM["vllm_inference.py"]
            WebDemo["trans_web_demo.py"]
        end
        
        subgraph "Performance"
            Standard["Standard Speed"]
            Fast["Fast (10,000+ words/minute)"]
            Interactive["Interactive UI"]
        end
        
        LW1 --> Trans
        LW1 --> VLLM
        LW1 --> WebDemo
        
        LW2 --> Trans
        LW2 --> VLLM
        LW2 --> WebDemo
        
        Trans --> Standard
        VLLM --> Fast
        WebDemo --> Interactive
    end
```

This diagram illustrates the three deployment options for LongWriter models and their associated performance characteristics.

Sources: [README.md:32-49]()

## Model Performance Examples

LongWriter models have demonstrated impressive capabilities in creating coherent, ultra-long content across various domains. The models can generate comprehensive guides, stories, and instructional content with remarkable coherence maintained throughout the entire document.

Examples from test cases include:
- A 6,176-word tragic love story
- A 10,691-word comprehensive China travel guide

These examples showcase the models' ability to maintain thematic consistency, structural coherence, and contextual awareness across thousands of words, making them suitable for applications requiring detailed, in-depth content generation.

Sources: [README.md:84-687]()

## Technical Requirements

To successfully deploy LongWriter models, the following technical requirements must be met:

| Requirement | Specification |
|-------------|---------------|
| Transformers version | ≥ 4.43.0 |
| PyTorch | Latest stable version |
| CUDA support | Required for GPU acceleration |
| Memory | 24GB+ VRAM recommended for optimal performance |
| Additional libraries | vLLM (optional, for high-speed inference) |

Sources: [README.md:31-32]()

## Conclusion

LongWriter models represent a significant advancement in long-form content generation capabilities for large language models. By utilizing specialized training techniques on the LongWriter-6k dataset, these models can generate coherent, detailed content exceeding 10,000 words. The two model variants (LongWriter-glm4-9b and LongWriter-llama3.1-8b) offer flexible options for different deployment scenarios, with particularly impressive performance when deployed using vLLM for high-speed inference.

The models serve as a critical component in the broader LongWriter ecosystem, working together with the training pipeline, AgentWrite data construction system, and evaluation benchmarks to deliver comprehensive long-text generation capabilities.

---

# Page: Model Capabilities

# Model Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the key capabilities of the LongWriter models, focusing on their long text generation abilities, performance characteristics, and practical usage limitations. For information about deployment options, see [Deployment Options](#5).

## Overview

LongWriter is a specialized system designed to enable the generation of ultra-long texts (10,000+ words) from large language models. The system overcomes the common limitations of standard LLMs that typically struggle to maintain coherence and structure when generating very long content.

```mermaid
graph TD
    subgraph "LongWriter Models"
        LW1["LongWriter-glm4-9b"]
        LW2["LongWriter-llama3.1-8b"]
    end
    
    subgraph "Core Capabilities"
        C1["Ultra-long Text Generation<br>(10,000+ words)"]
        C2["Content Coherence<br>Across Long Passages"]
        C3["Sustained Thematic<br>Consistency"]
        C4["High-speed Generation<br>(with vLLM)"]
    end
    
    LW1 --> C1
    LW1 --> C2
    LW1 --> C3
    LW1 --> C4
    
    LW2 --> C1
    LW2 --> C2
    LW2 --> C3
    LW2 --> C4
```

Sources: [README.md:5-15](), [README.md:34-40]()

## Model Variants

LongWriter offers two primary model variants, each with distinct characteristics but sharing the fundamental ability to generate coherent long-form content:

| Model | Base Model | Parameters | Context Length | Precision | Training Data |
|-------|------------|------------|---------------|-----------|---------------|
| LongWriter-glm4-9b | GLM-4-9B | 9 billion | 32,768 tokens | bfloat16 | LongWriter-6k |
| LongWriter-llama3.1-8b | Meta-Llama-3.1-8B | 8 billion | 32,768 tokens | bfloat16 | LongWriter-6k |

Both models are fine-tuned versions of their respective base models, specifically optimized for long-form content generation using the LongWriter-6k dataset.

Sources: [README.md:34-35]()

## Text Generation Capabilities

### Length Capabilities

The primary distinction of LongWriter models is their ability to generate extremely long texts while maintaining coherence. Unlike standard LLMs that typically degrade in quality as output length increases, LongWriter maintains structural integrity and thematic consistency throughout long generations.

```mermaid
flowchart LR
    subgraph "Input"
        Query["User Query<br>e.g., 'Write a 10000-word<br>China travel guide'"]
    end
    
    subgraph "Generation Process"
        Model["model.chat()"]
        Tokens["max_new_tokens=32768"]
    end
    
    subgraph "Output"
        Result["10,000+ Word<br>Coherent Text"]
    end
    
    Query --> Model
    Model --> |Using| Tokens
    Tokens --> Result
```

Sources: [README.md:40-44]()

### Generation Speed

When deployed with standard Transformers, LongWriter can generate 10,000+ word texts, though generation time increases with output length. However, when deployed with vLLM:

- Can generate 10,000+ words in approximately one minute
- Maintains generation quality while significantly improving speed
- Enables practical use cases for rapid content creation

Sources: [README.md:18](), [README.md:49]()

## Performance Evaluation

LongWriter models are evaluated on two specialized benchmarks designed to test long-form generation:

### LongBench-Write

Tests both quality and output length capabilities:

| Model | Quality Score (Sq) | Length Score (Sl) | Combined Score |
|-------|-------------------|-------------------|---------------|
| LongWriter-glm4-9b | Higher | Strong | Superior to base model |
| LongWriter-llama3.1-8b | Good | Strong | Superior to base model |

### LongWrite-Ruler

A stress test specifically designed to measure maximum generation length:

```mermaid
graph TD
    subgraph "Maximum Length Testing"
        Input["Long-form Writing Prompt"]
        Test["LongWrite-Ruler Benchmark"]
        Metrics["Length Measurement<br>Token Count Analysis"]
    end
    
    subgraph "Model Performance"
        LW1["LongWriter-glm4-9b<br>Sustained 10,000+ words"]
        LW2["LongWriter-llama3.1-8b<br>Sustained 10,000+ words"]
        Base["Base Models<br>Degradation after ~2,000 words"]
    end
    
    Input --> Test
    Test --> Metrics
    Metrics --> LW1
    Metrics --> LW2
    Metrics --> Base
```

The evaluation shows that LongWriter models significantly outperform their base models in both quality maintenance and maximum generation length.

Sources: [README.md:72-82]()

## Content Structure Capabilities

LongWriter models demonstrate strong structural coherence in their generations, maintaining logical flow across multiple sections and paragraphs of text.

```mermaid
graph TD
    subgraph "Content Structure Capabilities"
        P1["Topic Introduction"]
        P2["Sequential Development"]
        P3["Supporting Details"]
        P4["Logical Transitions"]
        P5["Thematic Consistency"]
        P6["Proper Conclusion"]
    end
    
    subgraph "Output Organization"
        S1["Section Headers"]
        S2["Paragraph Grouping"]
        S3["Hierarchical Structure"]
        S4["Multi-level Organization"]
    end
    
    P1 --> P2 --> P3 --> P4 --> P5 --> P6
    P1 --> S1
    P2 --> S2
    P3 --> S3
    P5 --> S4
```

As demonstrated in the example outputs in the repository, LongWriter can generate content with proper section organization, hierarchical structure, and logical flow across thousands of words.

Sources: [README.md:89-307]()

## Implementation Details

The model's capabilities are directly accessible through the chat interface:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                            torch_dtype=torch.bfloat16, 
                                            trust_remote_code=True, 
                                            device_map="auto")
model = model.eval()
query = "Write a 10000-word China travel guide"
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768, temperature=0.5)
```

The `max_new_tokens` parameter is crucial for enabling long text generation, allowing the model to generate up to the specified token limit.

Sources: [README.md:36-44]()

## Use Cases

The LongWriter models are particularly well-suited for applications requiring extended, coherent text generation:

| Use Case | Description | Example Prompt |
|----------|-------------|----------------|
| Comprehensive Guides | Detailed explanations on complex topics | "Write a 10000-word China travel guide" |
| Long-form Stories | Creative fiction with sustained narrative | "Write a tragic love story about a lord's daughter falling in love with a servant, 5000 words" |
| Academic Writing | Extended academic content with proper structure | "Write a 5000-word essay on climate change impacts" |
| Technical Documentation | Detailed technical guides and documentation | "Create a comprehensive user manual for a smartphone" |
| Business Reports | Extended business analysis and reporting | "Generate a 6000-word market analysis report on renewable energy" |

Sources: [README.md:89-307]()

## Limitations

While LongWriter models excel at generating long-form content, users should be aware of certain limitations:

- Generation time with standard Transformers can be lengthy (mitigated by vLLM deployment)
- Like all LLMs, hallucination and factual accuracy issues may exist, especially in very long texts
- Memory requirements increase with generation length
- The quality and coherence, while vastly improved over base models, may still vary depending on prompt complexity

Sources: [README.md:18](), [README.md:49]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train/README.md](train/README.md)
- [train/main.py](train/main.py)
- [train/patch/tokenization_chatglm.py](train/patch/tokenization_chatglm.py)
- [train/scripts/llama3_longwriter_lora.sh](train/scripts/llama3_longwriter_lora.sh)

</details>



## Overview

The LongWriter Training Pipeline is a system for fine-tuning Large Language Models to enable the generation of extremely long texts (10,000+ words). This pipeline utilizes efficient training techniques including data packing, LoRA (Low-Rank Adaptation), and optimized batching methods to enhance model capabilities for producing coherent and high-quality long-form content.

This document covers the technical aspects of the training pipeline, including data preparation, model configuration, and the training process. For information about data construction, see [AgentWrite Pipeline](#4), and for evaluation details, see [Evaluation](#6).

```mermaid
flowchart TD
    subgraph "Training Pipeline Components"
        A["Data Preparation"] --> B["Model Configuration"]
        B --> C["Training Process"]
        C --> D["Model Output"]
    end

    subgraph "Data Preparation"
        A1["Tokenization\npre_tokenize_glm4.py/pre_tokenize_llama3.py"] --> A2["Data Organization\nsort_and_group.py"]
    end

    subgraph "Model Configuration"
        B1["Model Arguments"] --> B2["Training Arguments"]
        B2 --> B3["LoRA Configuration"]
    end

    subgraph "Training Process"
        C1["Dataset Loading"] --> C2["DeepSpeed Training"]
        C2 --> C3["Checkpointing"]
    end

    D --> E["LongWriter Models\nLongWriter-glm4-9b/LongWriter-llama3.1-8b"]
```

Sources: [train/main.py:1-155](), [train/README.md:1-32]()

## Architecture Overview

The training pipeline is built upon the LongAlign codebase with modifications for handling long-form content generation. It consists of several core components that work together to enable efficient training of LLMs for extended text generation.

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
        +pack_loss: bool
    }
    
    class DataArguments {
        +train_file: str
        +batch_method: str
        +preprocessing_num_workers: int
    }
    
    class TrainingArguments {
        +lora_enable: bool
        +lora_rank: int
        +lora_alpha: int
        +lora_dropout: float
    }
    
    class TrainerNoShuffle {
        +train()
        +save_model()
    }
    
    class LMDataset {
        +load()
        +preprocess()
    }
    
    class LMPackDataset {
        +load()
        +preprocess()
        +pack_sequences()
    }
    
    class LMSortDataset {
        +load()
        +preprocess()
        +sort_sequences()
    }
    
    ModelArguments --> TrainerNoShuffle
    DataArguments --> LMDataset
    DataArguments --> LMPackDataset
    DataArguments --> LMSortDataset
    LMDataset --> TrainerNoShuffle
    LMPackDataset --> TrainerNoShuffle
    LMSortDataset --> TrainerNoShuffle
    TrainingArguments --> TrainerNoShuffle
```

Sources: [train/main.py:5-153]()

## Data Preparation

Before training, raw data must be preprocessed and tokenized appropriately for the target model. The training pipeline supports two base models: GLM-4-9B and Meta-Llama-3.1-8B, each requiring specific tokenization approaches.

### Tokenization Process

The tokenization process converts raw text data into tokenized format using the tokenizer of the corresponding model:

1. For GLM-4-9B models: Use `pre_tokenize_glm4.py`
2. For Llama-3.1-8B models: Use `pre_tokenize_llama3.py`

The input data should be formatted as follows:

```json
{
    "messages": [{"role": "user", "content": "..."}, 
                 {"role": "assistant", "content": "..."}, ...]
}
```

### Data Organization

After tokenization, the data is organized for efficient training using a packing strategy, which helps optimize memory usage and computational efficiency during training:

```bash
python sort_and_group.py --train_file ./data/glm4/longwriter
```

This step arranges the tokenized data for packed training, which allows multiple shorter sequences to be combined into a single training sample, maximizing computational efficiency.

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Tokenization Step\npre_tokenize_glm4.py/pre_tokenize_llama3.py"]
    B --> C["Tokenized Data"]
    C --> D["Data Organization\nsort_and_group.py"]
    D --> E["Packed Training Data"]
    E --> F["LMPackDataset/LMSortDataset"]
```

Sources: [train/README.md:3-16]()

## Model Configuration

The training pipeline supports multiple configuration options to customize the training process according to specific requirements.

### Model Arguments

The `ModelArguments` class defines parameters related to the base model:

| Parameter | Description | Default |
|-----------|-------------|---------|
| model_name_or_path | Path to the pretrained model | "THUDM/glm-4-9b" |
| pack_loss | Whether to use packing loss | False |

### Training Arguments

The `TrainingArguments` class extends `transformers.Seq2SeqTrainingArguments` and adds parameters specific to the LongWriter training process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| lora_enable | Enable LoRA training | False |
| lora_rank | LoRA rank | 64 |
| lora_alpha | LoRA alpha | 32 |
| lora_dropout | LoRA dropout | 0.05 |

### LoRA Configuration

Low-Rank Adaptation (LoRA) is a parameter-efficient fine-tuning method that significantly reduces the number of trainable parameters while maintaining performance. The LongWriter training pipeline configures LoRA as follows:

```python
lora_config = LoraConfig(
    r=training_args.lora_rank,
    lora_alpha=training_args.lora_alpha,
    target_modules='all-linear',
    lora_dropout=training_args.lora_dropout,
    bias='none',
    task_type="CAUSAL_LM",
)
```

LoRA parameters can be adjusted in the training script, as shown in the example script for Llama-3.1:

```bash
--lora_enable True
--lora_alpha 64
--lora_rank 32
```

Sources: [train/main.py:13-46](), [train/scripts/llama3_longwriter_lora.sh:1-33]()

## Dataset Handling

The training pipeline implements three dataset classes to handle different batching methods:

### Dataset Types

1. **LMDataset** - Basic dataset implementation for naive batching
2. **LMPackDataset** - Implementation for packed-sequence training
3. **LMSortDataset** - Implementation for length-sorted training

Each dataset type has a corresponding data collator that prepares batches for training:

```mermaid
flowchart TD
    A["make_supervised_data_module()"] --> B{"batch_method?"}
    B -->|"naive"| C["LMDataset"]
    B -->|"pack"| D["LMPackDataset"]
    B -->|"sort"| E["LMSortDataset"]
    
    C --> F["DataCollatorForLMDataset"]
    D --> G["DataCollatorForLMPackDataset"]
    E --> F
    
    F --> H["TrainerNoShuffle"]
    G --> H
```

The batch method can be specified in the training script:

```bash
--batch_method "pack"
```

Sources: [train/main.py:47-100](), [train/scripts/llama3_longwriter_lora.sh:32]()

## Training Process

The training process is managed by the `train()` function in `main.py`, which:

1. Parses command-line arguments
2. Loads the pretrained model and tokenizer
3. Applies LoRA configuration if enabled
4. Prepares the dataset
5. Creates a trainer instance
6. Runs the training and saves the model

### DeepSpeed Integration

The training pipeline integrates with DeepSpeed for distributed training and memory optimization. The configuration is specified in a DeepSpeed configuration file (e.g., `ds_config/stage3.json`):

```bash
--deepspeed ds_config/stage3.json
```

Training is launched using the DeepSpeed CLI:

```bash
deepspeed --include localhost:0,1,2,3,4,5,6,7 main.py [arguments]
```

### Custom Tokenizer for GLM-4

When training with GLM-4-9B, a custom tokenizer implementation is required. The training pipeline includes a patched tokenizer (`tokenization_chatglm.py`) that adds special handling for the GLM-4 model.

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Main as main.py
    participant ModelLoader as Model Loading
    participant Tokenizer as Tokenizer
    participant Dataset as Dataset Loading
    participant Trainer as TrainerNoShuffle
    
    CLI->>Main: Parse arguments
    Main->>ModelLoader: Load model
    Main->>Tokenizer: Load tokenizer
    
    alt lora_enable == True
        Main->>ModelLoader: Apply LoRA config
    end
    
    Main->>Dataset: Load dataset
    Main->>Trainer: Create trainer
    Trainer->>Trainer: Train model
    Trainer->>Main: Save model
```

Sources: [train/main.py:102-155](), [train/scripts/llama3_longwriter_lora.sh:3-33](), [train/patch/tokenization_chatglm.py:1-264]()

## Environment and Requirements

The training pipeline has specific environment requirements for different models:

| Model | Transformers Version | Other Requirements |
|-------|---------------------|-------------------|
| GLM-4-9B | 4.33.0 | flash-attn>=2.0.0 |
| Llama-3.1-8B | 4.43.0 | - |
| DeepSpeed | 0.14.4 | (Recommended) |

## Common Issues and Solutions

The training pipeline documentation includes solutions for common issues:

1. **DeepSpeedZeroConfig Error**
   - Issue: `stage3_prefetch_bucket_size Input should be a valid integer, got a number with a fractional part`
   - Solution: Downgrade to `deepspeed==0.14.4`

2. **GLM-4-9B Tokenizer Error**
   - Issue: `return self.mergeable_ranks[token] KeyError: '<|endoftext|>'`
   - Solution: Replace tokenization and modeling files with provided patches

3. **GLM-4-9B Shape Error**
   - Issue: `RuntimeError: shape '[32768, -1, 1, 32, 2]' is invalid for...`
   - Solution: Modify the `"seq_length"` in `config.json` from 8192 to 131072

Sources: [train/README.md:27-32]()

## Training Command Example

Below is an example command for training the LongWriter-llama3.1-8b model using LoRA:

```bash
deepspeed --include localhost:0,1,2,3,4,5,6,7 main.py \
--model_name_or_path meta-llama/Meta-Llama-3.1-8B \
--train_file ./data/llama3/longwriter \
--output_dir ./output/llama3/longwriter \
--num_train_epochs 4 \
--lora_enable True \
--lora_alpha 64 \
--lora_rank 32 \
--per_device_train_batch_size 1 \
--gradient_accumulation_steps 1 \
--learning_rate 1e-5 \
--weight_decay 0.1 \
--warmup_ratio 0.03 \
--lr_scheduler_type cosine \
--deepspeed ds_config/stage3.json \
--bf16 \
--batch_method "pack" \
--pack_loss
```

Sources: [train/scripts/llama3_longwriter_lora.sh:3-33]()

## Relationship to Other Components

The Training Pipeline is a central component in the LongWriter system, connecting to several other key elements:

```mermaid
flowchart TB
    subgraph "Data Generation"
        A["AgentWrite Pipeline"] --> B["LongWriter-6k Dataset"]
    end
    
    subgraph "Training Pipeline"
        C["Data Preparation"] --> D["Model Configuration"]
        D --> E["Training Process"]
    end
    
    subgraph "Deployment & Evaluation"
        F["Transformers Deployment"]
        G["vLLM Deployment"]
        H["Evaluation System"]
    end
    
    B --> C
    E --> I["LongWriter Models"]
    I --> F
    I --> G
    I --> H
```

The Training Pipeline uses the LongWriter-6k dataset (generated by the AgentWrite pipeline) for training, and produces the LongWriter models that are then deployed and evaluated using separate components.

Sources: [README.md:5-77]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/README.md](train/README.md)
- [train/main.py](train/main.py)
- [train/patch/tokenization_chatglm.py](train/patch/tokenization_chatglm.py)
- [train/scripts/llama3_longwriter_lora.sh](train/scripts/llama3_longwriter_lora.sh)

</details>



This page explains the data preprocessing steps needed to prepare text data for training LongWriter models. The LongWriter training pipeline requires properly formatted and preprocessed data to efficiently train models capable of generating 10,000+ word outputs. For information about the actual training process, see [Training Process](#3.2).

## Overview of Data Preparation Pipeline

Data preparation is a critical step in the LongWriter training process, involving several stages from raw data formatting to creating efficient tokenized datasets for model training.

```mermaid
flowchart LR
    A["Raw Data<br>(JSON Format)"] --> B["Tokenization<br>pre_tokenize_glm4.py<br>pre_tokenize_llama3.py"]
    B --> C["Tokenized Data"]
    C --> D["Data Organization<br>sort_and_group.py"]
    D --> E["Packed Dataset"]
    E --> F["Training Pipeline"]
    
    subgraph "Model-Specific Processing"
        B
    end
    
    subgraph "Efficient Data Packing"
        D
    end
```

Sources: [train/README.md:3-16]()

## Input Data Format Requirements

Before beginning the tokenization process, your data must be formatted in a specific JSON structure to ensure compatibility with the LongWriter training pipeline.

### Required JSON Format

Each training example should be formatted as a JSON object containing a `messages` field with alternating user and assistant messages:

```json
{
    "messages": [
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."},
        ...
    ]
}
```

This format follows the standard chat template used by many LLMs, making it compatible with both the GLM-4 and Llama-3.1 model families.

Sources: [train/README.md:5-11]()

## Tokenization Process

The first step in data preparation is tokenizing the raw text using the appropriate tokenizer for your target model.

```mermaid
flowchart TB
    subgraph "Model Selection"
        A["Select Base Model"]
        A --> B{"GLM-4-9B or<br>Llama-3.1-8B?"}
        B -->|"GLM-4-9B"| C["pre_tokenize_glm4.py"]
        B -->|"Llama-3.1-8B"| D["pre_tokenize_llama3.py"]
    end
    
    subgraph "Tokenization Process"
        C --> E["Tokenize with<br>ChatGLM4Tokenizer"]
        D --> F["Tokenize with<br>Llama Tokenizer"]
    end
    
    E --> G["Tokenized Data<br>(GLM Format)"]
    F --> H["Tokenized Data<br>(Llama Format)"]
```

### GLM-4 Tokenization

For GLM-4-9B, the tokenization process uses a custom tokenizer implementation in `tokenization_chatglm.py`. This tokenizer handles special tokens specific to GLM-4 and properly formats the chat history.

Key components of the GLM-4 tokenizer:
- Uses tiktoken for encoding
- Handles special tokens like `<|endoftext|>`, `<|system|>`, `<|user|>`, `<|assistant|>`
- Builds appropriate message structure with role tokens

### Llama-3.1 Tokenization

For Llama-3.1-8B, the tokenization process uses the standard Llama tokenizer but with appropriate formatting of messages to match the model's expected input format.

Sources: [train/README.md:3-5](), [train/patch/tokenization_chatglm.py:13-176]()

## Data Organization for Packing

After tokenization, the data is organized for efficient training using a packing strategy. This is done using the `sort_and_group.py` script.

```mermaid
flowchart TD
    A["Tokenized Data"] --> B["sort_and_group.py"]
    B --> C["Sort by Length"]
    C --> D["Group Similar Lengths"]
    D --> E["Create Packed Sequences"]
    E --> F["Efficient Training Data"]

    subgraph "Packing Strategy"
        C
        D
        E
    end
```

The packing strategy is based on the approach described in [Efficient Large Language Model Training with Packed Sequences](https://arxiv.org/abs/2401.18058). This strategy:

1. Sorts sequences by length
2. Groups sequences of similar lengths
3. Packs multiple sequences together to maximize GPU utilization
4. Adjusts attention masks to ensure proper context boundaries

This process significantly improves training efficiency by reducing wasted computation on padding tokens.

Sources: [train/README.md:13-16]()

## Dataset Classes and Batch Methods

The LongWriter training pipeline supports three different data loading methods, each implemented as a separate dataset class.

```mermaid
classDiagram
    class LMDataset {
        +load()
        +preprocess()
    }
    
    class LMPackDataset {
        +load()
        +preprocess()
        +pack_sequences()
    }
    
    class LMSortDataset {
        +load()
        +preprocess()
        +sort_sequences()
    }
    
    class DataCollatorForLMDataset {
        +__call__(instances)
    }
    
    class DataCollatorForLMPackDataset {
        +__call__(instances)
    }
    
    DataArguments --> LMDataset : batch_method="naive"
    DataArguments --> LMPackDataset : batch_method="pack"
    DataArguments --> LMSortDataset : batch_method="sort"
    
    LMDataset -- DataCollatorForLMDataset
    LMPackDataset -- DataCollatorForLMPackDataset
    LMSortDataset -- DataCollatorForLMDataset
```

### Batch Methods

The LongWriter training pipeline supports three batch methods:

1. **Naive Method** (`batch_method="naive"`):
   - Uses the `LMDataset` class
   - Simple data loading without special sequence organization
   - Paired with `DataCollatorForLMDataset`

2. **Pack Method** (`batch_method="pack"`):
   - Uses the `LMPackDataset` class
   - Implements the packing strategy
   - Paired with `DataCollatorForLMPackDataset`
   - Supports pack loss for improved training on packed sequences

3. **Sort Method** (`batch_method="sort"`):
   - Uses the `LMSortDataset` class
   - Sorts sequences by length for more efficient batching
   - Paired with `DataCollatorForLMDataset`

The batch method is selected during training by specifying the `--batch_method` parameter. For LongWriter models, the pack method is recommended for optimal training efficiency.

Sources: [train/main.py:89-100](), [train/main.py:46-86](), [train/scripts/llama3_longwriter_lora.sh:32-33]()

## Data Collators

Data collators are responsible for properly batching the preprocessed data for model training. The LongWriter training pipeline includes two specialized data collators:

### DataCollatorForLMDataset

This collator is used with the naive and sort batch methods. It:
1. Processes input_ids and labels from dataset instances
2. Concatenates them into batch tensors
3. Handles efficient padding by trimming to the maximum position

Implementation is found in [train/main.py:46-63]().

### DataCollatorForLMPackDataset

This collator is designed specifically for the pack batch method. It:
1. Handles input_ids, attention_masks, and labels from packed sequences
2. Processes batch sequence information
3. Creates appropriate attention masks for packed sequences
4. Formats labels for packed loss computation

Implementation is found in [train/main.py:65-86]().

Sources: [train/main.py:46-86]()

## Integration with Training Pipeline

The data preparation process connects to the training pipeline through the `make_supervised_data_module` function, which creates the appropriate dataset and collator based on the specified batch method.

```mermaid
flowchart LR
    A["Data Arguments"] --> B["make_supervised_data_module()"]
    
    B -->|"batch_method='naive'"| C["LMDataset +<br>DataCollatorForLMDataset"]
    B -->|"batch_method='pack'"| D["LMPackDataset +<br>DataCollatorForLMPackDataset"]
    B -->|"batch_method='sort'"| E["LMSortDataset +<br>DataCollatorForLMDataset"]
    
    C --> F["Training Data Module"]
    D --> F
    E --> F
    
    F --> G["Trainer"]
```

The resulting data module is passed to the trainer for model training. For LongWriter models, the recommended configuration is:
- `batch_method="pack"` for efficient sequence packing
- `pack_loss=True` to enable specialized loss computation for packed sequences

Sources: [train/main.py:88-100](), [train/main.py:140-149](), [train/scripts/llama3_longwriter_lora.sh:32-33]()

## Example Configuration

Here's an example configuration for preparing data for Llama-3.1-8B training with LoRA:

```bash
# Tokenize raw data
python pre_tokenize_llama3.py --data_path path/to/your/data.json

# Organize data for packing
python sort_and_group.py --train_file ./data/llama3/longwriter

# Training command with pack method
python main.py \
--model_name_or_path meta-llama/Meta-Llama-3.1-8B \
--train_file ./data/llama3/longwriter \
--batch_method "pack" \
--pack_loss
```

This configuration uses the pack method with pack loss for optimal training efficiency.

Sources: [train/README.md:3-16](), [train/scripts/llama3_longwriter_lora.sh:4-33]()

## Troubleshooting Data Preparation

Common issues that may arise during data preparation:

1. **Tokenizer Compatibility**: Ensure you're using the correct tokenizer version for your model. GLM-4-9B requires the patched tokenizer implementation.

2. **Data Format**: Verify that your input data follows the required JSON format with properly structured message fields.

3. **Special Token Handling**: If custom special tokens are used in your data, ensure the tokenizer is configured to handle them correctly.

4. **Path Configuration**: Double-check all file paths in your commands to ensure they point to the correct data directories.

Sources: [train/README.md:27-32]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/README.md](train/README.md)
- [train/main.py](train/main.py)
- [train/patch/tokenization_chatglm.py](train/patch/tokenization_chatglm.py)
- [train/scripts/llama3_longwriter_lora.sh](train/scripts/llama3_longwriter_lora.sh)

</details>



This document describes the training process for LongWriter models, focusing on the pipeline used to fine-tune base language models (GLM-4-9B or Meta-Llama-3.1-8B) to enable long-form content generation capabilities. The training process uses LoRA (Low-Rank Adaptation) techniques to efficiently adapt these models for generating coherent texts of 10,000+ words. For information about data preparation before training, see [Data Preparation](#3.1).

## Overview of Training Pipeline

The LongWriter training pipeline uses a modified version of the LongAlign approach to efficiently fine-tune large language models for long-form content generation. The pipeline supports various data batching methods and employs LoRA for parameter-efficient fine-tuning.

```mermaid
flowchart TD
    A["Preprocessed Data<br>(from Data Preparation)"] --> B["Data Loading"]
    B --> C["Dataset Creation<br>(Naive/Pack/Sort)"]
    C --> D["Data Collation"]
    
    E["Base Model<br>(GLM-4-9B/Llama-3.1-8B)"] --> F["Model Initialization"]
    
    F --> G["LoRA Configuration"]
    G --> H["LoRA Fine-tuning"]
    
    D --> H
    
    H --> I["Model Checkpoints"]
    I --> J["Final LongWriter Model"]
    
    subgraph "Training Components"
        B
        C
        D
        F
        G
        H
    end
```

Sources: [train/main.py:88-149](), [train/README.md:19-21]()

## Training Configuration

The training pipeline is configured through three main argument classes that control different aspects of the training process:

### Model Arguments

The `ModelArguments` class defines the base model and configuration settings:

```python
@dataclass
class ModelArguments:
    model_name_or_path: Optional[str] = field(default="THUDM/glm-4-9b")
    pack_loss: bool = field(default=False)
```

- `model_name_or_path`: Path to the pre-trained model (GLM-4-9B or Meta-Llama-3.1-8B)
- `pack_loss`: Whether to use packing loss strategy for more efficient training

Sources: [train/main.py:13-16]()

### Data Arguments

The `DataArguments` class specifies data-related parameters:

```python
@dataclass
class DataArguments:
    train_file: str = field(default=None, metadata={"help": "Path to the training data."})
    validation_file: str = field(default=None, metadata={"help": "Path to the training data."})
    preprocessing_num_workers: Optional[int] = field(default=1)
    prompt_column: Optional[str] = field(default=None)
    response_column: Optional[str] = field(default=None)
    batch_method: str = field(default="naive")
```

- `train_file`: Path to preprocessed training data
- `batch_method`: Batching strategy ("naive", "pack", or "sort")

Sources: [train/main.py:18-34]()

### Training Arguments

The `TrainingArguments` class extends `transformers.Seq2SeqTrainingArguments` with LoRA-specific parameters:

```python
@dataclass
class TrainingArguments(transformers.Seq2SeqTrainingArguments):
    cache_dir: Optional[str] = field(default=None)
    optim: str = field(default="adamw_torch")
    lora_enable: bool = False
    lora_rank: int = 64
    lora_alpha: int = 32
    lora_dropout: float = 0.05
```

- `lora_enable`: Whether to enable LoRA fine-tuning
- `lora_rank`: Rank of the LoRA matrices
- `lora_alpha`: Scaling factor for LoRA
- `lora_dropout`: Dropout rate for LoRA

Sources: [train/main.py:36-44]()

## Dataset and Data Collation

The training pipeline supports three different dataset types, each with its corresponding data collator:

```mermaid
classDiagram
    class LMDataset {
        +load()
        +preprocess()
    }
    
    class LMPackDataset {
        +load()
        +preprocess()
        +pack_sequences()
    }
    
    class LMSortDataset {
        +load()
        +preprocess()
        +sort_sequences()
    }
    
    class DataCollatorForLMDataset {
        +__call__(instances)
    }
    
    class DataCollatorForLMPackDataset {
        +__call__(instances)
    }
    
    LMDataset --> DataCollatorForLMDataset
    LMPackDataset --> DataCollatorForLMPackDataset
    LMSortDataset --> DataCollatorForLMDataset
```

### Dataset Types

- **LMDataset (Naive)**: Basic dataset that loads and processes data without additional optimizations
- **LMPackDataset (Pack)**: Implements packing strategy to fit multiple examples into a single sequence
- **LMSortDataset (Sort)**: Sorts examples by length for more efficient batching

The appropriate dataset and collator are selected based on the `batch_method` parameter:

```python
def make_supervised_data_module(data_args) -> Dict:
    if data_args.batch_method == "naive":
        train_dataset = LMDataset(data_args.train_file)
        data_collator = DataCollatorForLMDataset()
    elif data_args.batch_method == "pack":
        train_dataset = LMPackDataset(data_args.train_file)
        data_collator = DataCollatorForLMPackDataset()
    elif data_args.batch_method == "sort":
        train_dataset = LMSortDataset(data_args.train_file)
        data_collator = DataCollatorForLMDataset()
```

Sources: [train/main.py:88-100](), [train/main.py:46-86]()

## LoRA Fine-tuning Setup

LongWriter uses Parameter-Efficient Fine-Tuning (PEFT) through LoRA to update only a small subset of model parameters:

```mermaid
flowchart LR
    A["Base Model<br>(GLM-4-9B/Llama-3.1-8B)"] --> B["LoRA Configuration"]
    B --> C["Low-Rank Matrices<br>for Efficient Fine-tuning"]
    C --> D["Updated Model<br>with LoRA Adapters"]
    
    subgraph "LoRA Parameters"
        E["lora_rank: 32/64"]
        F["lora_alpha: 32/64"]
        G["lora_dropout: 0.05"]
        H["target_modules: 'all-linear'"]
    end
    
    E --> B
    F --> B
    G --> B
    H --> B
```

The LoRA configuration is set up with these parameters:

```python
if training_args.lora_enable == True:
    lora_config = LoraConfig(
        r=training_args.lora_rank,
        lora_alpha=training_args.lora_alpha,
        target_modules='all-linear',
        lora_dropout=training_args.lora_dropout,
        bias='none',
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)
```

LoRA fine-tuning reduces memory requirements and speeds up training while maintaining model quality.

Sources: [train/main.py:122-138](), [train/scripts/llama3_longwriter_lora.sh:7-13]()

## Training Execution

The training process is executed through the `train()` function in `main.py`:

```mermaid
sequenceDiagram
    participant Args as ArgumentParser
    participant Model as ModelLoader
    participant Data as DataModule
    participant Trainer as TrainerNoShuffle
    
    Args->>Args: Parse command-line arguments
    Args->>Model: Pass model_args
    Model->>Model: Load base model
    Model->>Model: Apply LoRA configuration
    Args->>Data: Pass data_args
    Data->>Data: Create dataset and collator
    Model->>Trainer: Initialize trainer
    Data->>Trainer: Provide datasets
    Trainer->>Trainer: Execute training loop
    Trainer->>Trainer: Save model checkpoints
```

### Command-line Execution

Training is typically started using a shell script with DeepSpeed for distributed training:

```bash
deepspeed --include localhost:0,1,2,3,4,5,6,7 main.py \
--model_name_or_path meta-llama/Meta-Llama-3.1-8B \
--train_file ./data/llama3/longwriter \
--output_dir ./output/llama3/longwriter \
--num_train_epochs 4 \
--lora_enable True \
--lora_alpha 64 \
--lora_rank 32 \
--per_device_train_batch_size 1 \
--gradient_accumulation_steps 1 \
--learning_rate 1e-5 \
--deepspeed ds_config/stage3.json \
--bf16 \
--batch_method "pack" \
--pack_loss
```

The script configures all necessary parameters, including model path, data path, LoRA settings, and DeepSpeed configuration.

Sources: [train/scripts/llama3_longwriter_lora.sh:3-33](), [train/main.py:102-155]()

## Special Considerations for Different Base Models

The training pipeline handles GLM-4-9B and Meta-Llama-3.1-8B differently due to their architectural differences:

### GLM-4-9B Specific Setup

For GLM-4-9B, a custom tokenizer is required due to its unique tokenization approach:

```python
if "chatglm" in model_args.model_name_or_path.lower() or "longalign-6b" in model_args.model_name_or_path.lower():
    model = AutoModelForCausalLM.from_pretrained(
        model_args.model_name_or_path,
        torch_dtype=torch.bfloat16,
        trust_remote_code=True, empty_init=False
    )
    tokenizer = AutoTokenizer.from_pretrained(
        model_args.model_name_or_path,
        trust_remote_code=True
    )
```

The model requires patching of the original tokenizer and modeling files to support the training process.

Sources: [train/main.py:105-114](), [train/README.md:30-32](), [train/patch/tokenization_chatglm.py:13-264]()

### Llama-3.1-8B Setup

For Llama-3.1-8B, the standard tokenizer and model can be loaded directly:

```python
model = AutoModelForCausalLM.from_pretrained(model_args.model_name_or_path, 
                                  torch_dtype=torch.bfloat16, 
                                  trust_remote_code=True)
tokenizer = AutoTokenizer.from_pretrained(model_args.model_name_or_path,
                                          trust_remote_code=True)
```

Sources: [train/main.py:116-120]()

## Environment Requirements

The training pipeline has specific environment requirements depending on the base model:

| Base Model | Transformers Version | DeepSpeed Version | Other Requirements |
|------------|---------------------|-------------------|-------------------|
| GLM-4-9B | 4.33.0 | 0.14.4 | flash-attn>=2.0.0 |
| Llama-3.1-8B | 4.43.0 | 0.14.4 | - |

Sources: [train/README.md:25-31]()

## Common Issues and Troubleshooting

The training pipeline may encounter several common issues:

1. **DeepSpeed Configuration Error**: With DeepSpeed≥0.15.0, you may encounter `DeepSpeedZeroConfig stage3_prefetch_bucket_size Input should be a valid integer, got a number with a fractional part`. Solution: Downgrade to DeepSpeed 0.14.4.

2. **GLM-4-9B Tokenizer Error**: `KeyError: '<|endoftext|>'` indicates incorrect tokenizer setup. Solution: Replace tokenization and modeling files with provided patches.

3. **Sequence Length Error**: For GLM-4-9B, you may encounter `RuntimeError: shape '[32768, -1, 1, 32, 2]' is invalid`. Solution: Modify "seq_length" in config.json from 8192 to 131072.

Sources: [train/README.md:27-32]()

---

# Page: Custom Tokenizer

# Custom Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/README.md](train/README.md)
- [train/patch/tokenization_chatglm.py](train/patch/tokenization_chatglm.py)

</details>



This page documents the custom tokenizer implementation for GLM-4 used in the LongWriter system. The tokenizer is a critical component of the training pipeline for LongWriter models, especially for GLM-4-9B. For information about the broader training process, see [Training Process](#3.2).

## Overview

The LongWriter repository includes a custom tokenizer (`ChatGLM4Tokenizer`) that extends the standard Hugging Face `PreTrainedTokenizer` class with specific functionality for GLM-4 models. This custom implementation is required because the original tokenizer needs to be patched to support the training process for long-form content generation.

```mermaid
graph TD
    A["Raw Text"] --> B["ChatGLM4Tokenizer"]
    B --> C["Tokenized IDs"]
    C --> D["Model Training"]
    
    B -->|"Methods"| E["_tokenize()"]
    B -->|"Methods"| F["convert_tokens_to_string()"]
    B -->|"Methods"| G["build_chat_input()"]
    
    H["tiktoken Library"] --> B
    I["Special Tokens"] --> B
    J["Vocabulary File"] --> B
```

Sources: [train/patch/tokenization_chatglm.py:1-265]()

## Implementation Details

The `ChatGLM4Tokenizer` is implemented in the patch file and must be used to replace the original tokenizer file when training GLM-4-9b models. The tokenizer integrates with the `tiktoken` library to handle the actual tokenization process.

### Key Components

```mermaid
classDiagram
    class ChatGLM4Tokenizer {
        +vocab_file: str
        +mergeable_ranks: dict
        +special_tokens: dict
        +tokenizer: tiktoken.Encoding
        +decoder: dict
        +n_words: int
        +_tokenize(text)
        +_convert_token_to_id(token)
        +_convert_id_to_token(index)
        +build_chat_input(query, history, role)
        +build_inputs_with_special_tokens(token_ids_0, token_ids_1)
        +_pad(encoded_inputs, max_length, padding_strategy)
    }
    
    ChatGLM4Tokenizer --|> PreTrainedTokenizer
```

Sources: [train/patch/tokenization_chatglm.py:13-62]()

The tokenizer has several important characteristics:

1. **Pattern-based Tokenization**: Uses a regex pattern to identify tokens in text
2. **Vocabulary Loading**: Loads vocabulary from a file with base64-encoded tokens and their corresponding ranks
3. **Special Tokens Support**: Handles special tokens like `<|endoftext|>`, `<|system|>`, `<|user|>`, `<|assistant|>`, etc.
4. **tiktoken Integration**: Leverages the `tiktoken` library for efficient tokenization

### Vocabulary and Special Tokens

The tokenizer maintains two key data structures:

1. `mergeable_ranks`: Dictionary mapping tokens to their rank/ID
2. `special_tokens`: Dictionary mapping special token strings to their IDs

Special tokens include:
- `<|endoftext|>` (End of text marker)
- `<|system|>`, `<|user|>`, `<|assistant|>` (Role markers for chat)
- `[MASK]`, `[gMASK]`, `[sMASK]` (Masking tokens)
- Various other special tokens for multimedia content

Sources: [train/patch/tokenization_chatglm.py:31-54]()

## Tokenization Process

The tokenization process follows these steps:

1. **Text Input**: Raw text is provided to the tokenizer
2. **Tokenization**: The text is tokenized using the regex pattern and tiktoken
3. **Token to ID Conversion**: Tokens are converted to their corresponding IDs
4. **Special Token Handling**: Special tokens are processed separately
5. **Output**: The result is a list of token IDs that can be used for model training

```mermaid
flowchart LR
    A["Input Text"] --> B["Pattern Matching<br>via Regex"]
    B --> C["tiktoken<br>Encoding"]
    C --> D["Token IDs"]
    E["Special Tokens<br>Dictionary"] --> F["Special Token<br>Processing"]
    F --> D
    D --> G["Model Input"]
```

Sources: [train/patch/tokenization_chatglm.py:102-116]()

## Chat Input Construction

One of the most important features of the tokenizer is its ability to construct formatted inputs for chat-based models. The `build_chat_input` method processes conversation history and new queries into the format expected by the model.

```mermaid
flowchart TD
    A["Query Text"] --> E["build_chat_input()"]
    B["Conversation History"] --> E
    E --> C["Process History<br>Messages"]
    C --> D["Add User Query"]
    D --> F["Add Assistant Token"]
    F --> G["Return Encoded<br>Tensor"]
```

Sources: [train/patch/tokenization_chatglm.py:156-176]()

The method:
1. Takes a query, optional history, and role parameter
2. Formats each message in the history with appropriate role tokens
3. Adds the new query with its role token
4. Adds the assistant token to indicate where the model should generate a response
5. Encodes everything into tensor format ready for the model

## Padding and Special Token Handling

The tokenizer implements custom padding behavior, defaulting to left-padding (padding at the beginning of sequences). This is crucial for handling variable-length inputs in batch processing.

```
Input: [token1, token2, token3]
Max Length: 5
Left-padded: [PAD, PAD, token1, token2, token3]
```

The `_pad` method also handles attention masks and position IDs appropriately.

Sources: [train/patch/tokenization_chatglm.py:203-264]()

## Integration with Training Pipeline

During the training process, the custom tokenizer is used to preprocess data before it's fed into the model. This is mentioned in the training README:

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["pre_tokenize_glm4.py<br>using ChatGLM4Tokenizer"]
    B --> C["Tokenized Data"]
    C --> D["sort_and_group.py<br>Data Organization"]
    D --> E["Training Process<br>main.py"]
```

Sources: [train/README.md:3-17]()

## Important Implementation Notes

When working with the GLM-4-9b model, several important details should be kept in mind:

1. The custom tokenizer patch must be applied by replacing the original `tokenization_chatglm.py` file in the model directory with the patched version.
2. The environment should use `transformers==4.33.0` and `flash-attn>=2.0.0`.
3. The `seq_length` in the model's `config.json` should be modified from 8192 to 131072 to avoid runtime errors.

## Common Issues and Solutions

The main issue related to the tokenizer is the error: `return self.mergeable_ranks[token] KeyError: '<|endoftext|>'`. This occurs when the original tokenizer hasn't been replaced with the patched version.

Solution:
1. Replace the `tokenization_chatglm.py` file under the GLM-4-9b model folder with the patch file
2. Ensure the environment meets the requirements: `transformers==4.33.0` and `flash-attn>=2.0.0`

Sources: [train/README.md:27-32]()

## Conclusion

The custom tokenizer is a crucial component for training LongWriter models based on GLM-4-9b. It handles the complex task of converting text into tokens and managing special tokens required for chat-based interactions. By properly implementing and using this tokenizer, the training pipeline can effectively process long-form content for model training.

---

# Page: AgentWrite Pipeline

# AgentWrite Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agentwrite/plan.py](agentwrite/plan.py)
- [agentwrite/write.py](agentwrite/write.py)

</details>



The AgentWrite Pipeline is an automated data construction system designed to generate high-quality, long-form content used to train LongWriter models. This pipeline creates the LongWriter-6k dataset by implementing a two-stage approach (planning followed by writing) that leverages GPT-4o to produce coherent, well-structured text up to 10,000+ words in length.

For information about training LongWriter models with the generated data, see [Training Pipeline](#3).

## Pipeline Overview

AgentWrite processes raw writing instructions to produce comprehensive long-form content through a sequential two-stage architecture:

```mermaid
flowchart TD
    Instructions["Writing Instructions"] --> Planning["Planning Stage (plan.py)"]
    Planning --> Plan["Content Plans"]
    Plan --> Writing["Writing Stage (write.py)"]
    Writing --> Content["Complete Long-form Content"]
    Content --> Dataset["LongWriter-6k Dataset"]
```

The pipeline operates in the following sequence:

1. **Input**: Raw writing instructions (e.g., "Write a 10000-word China travel guide")
2. **Planning Stage**: Generate a detailed paragraph-by-paragraph outline
3. **Writing Stage**: Expand each outline point into full paragraphs
4. **Output**: Produce a complete, coherent long-form document

Sources: [agentwrite/plan.py](), [agentwrite/write.py]()

## Component Interaction

The interaction between components follows this sequence diagram:

```mermaid
sequenceDiagram
    participant User
    participant Plan as "plan.py"
    participant Write as "write.py"
    participant GPT4 as "GPT-4o API"
    
    User->>Plan: Provide writing instruction
    Plan->>GPT4: Send instruction with plan template
    GPT4->>Plan: Return paragraph-by-paragraph plan
    Plan->>Write: Pass instruction and plan
    
    loop For each paragraph in plan
        Write->>GPT4: Send instruction, plan, current text, and current step
        GPT4->>Write: Generate next paragraph
        Write->>Write: Update current text with new paragraph
    end
    
    Write->>User: Return complete long-form content
```

This approach ensures content coherence through the careful planning stage and incremental paragraph generation that maintains context throughout the document.

Sources: [agentwrite/plan.py](), [agentwrite/write.py]()

## Data Flow

The AgentWrite Pipeline processes data through several JSONL files:

```mermaid
flowchart LR
    A["instructions.jsonl"] --> B["plan.py"]
    B --> C["plan.jsonl"]
    C --> D["write.py"]
    D --> E["write_cache.jsonl"]
    D --> F["write.jsonl (Final Output)"]
```

- **instructions.jsonl**: Contains the input writing prompts
- **plan.jsonl**: Stores the generated paragraph outlines
- **write_cache.jsonl**: Caches generated paragraphs to avoid redundant API calls
- **write.jsonl**: The final output containing complete documents

Sources: [agentwrite/plan.py:80-81](), [agentwrite/write.py:102-104]()

## Planning Stage

### Implementation

The planning stage is implemented in `plan.py` and converts raw writing instructions into structured paragraph-by-paragraph outlines:

```mermaid
flowchart LR
    subgraph "Planning Process"
        A["Load instructions.jsonl"] --> B["Apply template from prompts/plan.txt"]
        B --> C["Call GPT-4o API"]
        C --> D["Save outline to plan.jsonl"]
    end
```

Key implementation details:

| Component | Description |
|-----------|-------------|
| Input format | `{"prompt": "Write a 10000-word guide..."}`|
| Output format | `{"prompt": "...", "plan": "1. Introduction to China\n2. Geography overview\n..."}`|
| Template | Uses `prompts/plan.txt` as a system prompt template |
| Parallelization | Implements multiprocessing with configurable `world_size` |
| Error handling | Includes retry logic for API failures |

The planning stage runs as a standalone process and can be executed independently of the writing stage.

Sources: [agentwrite/plan.py:56-66](), [agentwrite/plan.py:78-105]()

## Writing Stage

### Implementation

The writing stage is implemented in `write.py` and transforms the paragraph outlines into complete content:

```mermaid
sequenceDiagram
    participant Plan as "plan.jsonl"
    participant Write as "write.py"
    participant Cache as "write_cache.jsonl"
    participant GPT4 as "GPT-4o API"
    participant Output as "write.jsonl"
    
    Write->>Plan: Load instruction and plan
    Write->>Cache: Check for cached paragraphs
    
    loop For each paragraph in plan
        alt Paragraph in cache
            Cache->>Write: Retrieve cached paragraph
        else Paragraph not in cache
            Write->>GPT4: Send context with current progress
            GPT4->>Write: Return generated paragraph
            Write->>Cache: Save to cache
        end
        Write->>Write: Append to document
    end
    
    Write->>Output: Save complete document
```

Key implementation details:

| Component | Description |
|-----------|-------------|
| Input format | `{"prompt": "...", "plan": "..."}`|
| Output format | `{"prompt": "...", "plan": "...", "write": ["paragraph1", "paragraph2", ...]}` |
| Template | Uses `prompts/write.txt` as system prompt template |
| Context window | Maintains running context by including previously generated text |
| Caching | Implements paragraph-level caching to avoid redundant API calls |
| Parallelization | Uses multiprocessing for handling multiple documents concurrently |

The writing stage implements an incremental generation approach where each new paragraph has access to all previously generated content, ensuring coherence throughout the document.

Sources: [agentwrite/write.py:56-88](), [agentwrite/write.py:99-137]()

## Using the AgentWrite Pipeline

### Prerequisites

- OpenAI API key with access to GPT-4o model
- Python environment with required libraries (requests, torch)

### Basic Usage

1. **Prepare input file**:
   Create an `instructions.jsonl` file with writing prompts:
   ```json
   {"prompt": "Write a 10000-word China travel guide"}
   {"prompt": "Write a 5000-word history of artificial intelligence"}
   ```

2. **Configure API key**:
   Set your OpenAI API key in both Python scripts:
   ```python
   GPT4_API_KEY = 'your-api-key-here'
   ```

3. **Run planning stage**:
   ```bash
   python plan.py
   ```

4. **Run writing stage**:
   ```bash
   python write.py
   ```

5. **Access final output**:
   The complete generated content will be available in `write.jsonl`

Sources: [agentwrite/plan.py:16-17](), [agentwrite/write.py:16-17]()

## Advanced Features

### Caching Mechanism

The writing stage implements an efficient caching system that:

1. Stores generated paragraphs in `write_cache.jsonl`
2. Reuses previously generated content for identical prompts
3. Reduces API costs and improves generation speed
4. Maintains cache across multiple runs

This feature is particularly useful when rerunning the pipeline with similar instructions or when API calls fail and need to be retried.

Sources: [agentwrite/write.py:112-119](), [agentwrite/write.py:78-79]()

### Parallel Processing

Both stages utilize multiprocessing to improve throughput:

```python
# Divides data into subsets for parallel processing
data_subsets = [data[i::world_size] for i in range(world_size)]
processes = []
for rank in range(world_size):
    p = mp.Process(target=get_pred, args=(...))
    p.start()
    processes.append(p)
```

This allows the pipeline to handle multiple instructions concurrently, significantly reducing total processing time.

Sources: [agentwrite/plan.py:98-105](), [agentwrite/write.py:130-137]()

## Integration with LongWriter Training

The output from AgentWrite serves as the primary training dataset for LongWriter models:

```mermaid
flowchart LR
    A["AgentWrite Pipeline"] --> B["LongWriter-6k Dataset"]
    B --> C["pre_tokenize_*.py"]
    C --> D["Training Pipeline"]
    D --> E["LongWriter Models"]
```

The dataset can be downloaded from the Hugging Face repository (THUDM/LongWriter-6k) and used for training your own models or combined with other data for fine-tuning existing models.

Sources: [README.md:62-67]()

## Conclusion

The AgentWrite Pipeline is a critical component of the LongWriter system, enabling the automatic generation of high-quality, long-form content for model training. Its two-stage approach ensures content with coherent structure and logical flow, while its implementation features like caching and parallel processing ensure efficient operation.

For more information about training models with this dataset, see [Training Pipeline](#3), and for evaluation of models trained on this data, see [Evaluation](#6).

---

# Page: Planning Stage

# Planning Stage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentwrite/plan.py](agentwrite/plan.py)
- [agentwrite/prompts/plan.txt](agentwrite/prompts/plan.txt)

</details>



The Planning Stage is the first phase of the AgentWrite pipeline in the LongWriter system. This stage is responsible for breaking down long-form writing instructions into structured paragraph-by-paragraph plans that will later guide the content generation process. For information about the subsequent writing stage, see [Writing Stage](#4.2).

## Purpose and Role

The Planning Stage serves as the foundation for high-quality long-form content generation by:
1. Analyzing the writing instruction to understand the required content scope
2. Creating a detailed outline with specific paragraph-level guidance
3. Establishing appropriate word count allocations for balanced content development

Sources: [agentwrite/plan.py:56-67](), [agentwrite/prompts/plan.txt:1-15]()

## System Architecture

The Planning Stage utilizes GPT-4o to transform high-level writing instructions into structured plans that can guide paragraph-by-paragraph content generation.

```mermaid
flowchart TD
    A["Input: Writing Instructions<br>(instructions.jsonl)"] --> B["plan.py"]
    B -->|"Uses"| C["Prompt Template<br>(prompts/plan.txt)"]
    B -->|"Calls"| D["GPT-4o API"]
    D -->|"Returns"| E["Structured Paragraph Plans"]
    E --> F["Output: Plans<br>(plan.jsonl)"]
    
    subgraph "Planning Stage Processing"
        B
        C
        D
    end
```

Sources: [agentwrite/plan.py:78-82](), [agentwrite/plan.py:97-97]()

## Planning Process

The planning process follows these key steps:

1. **Data Loading**: The system loads writing instructions from a JSONL file
2. **Prompt Creation**: Each instruction is inserted into the plan template
3. **API Interaction**: The prompt is sent to the GPT-4o API
4. **Plan Generation**: GPT-4o breaks down the instruction into paragraph-level plans
5. **Result Storage**: The plan is saved alongside the original instruction

```mermaid
sequenceDiagram
    participant Input as "instructions.jsonl"
    participant Processor as "plan.py"
    participant Template as "prompts/plan.txt"
    participant API as "GPT-4o API"
    participant Output as "plan.jsonl"
    
    Input->>Processor: Load writing instructions
    Processor->>Template: Get template
    
    loop For each instruction
        Processor->>Processor: Insert instruction into template
        Processor->>API: Send prompt to get_response_gpt4()
        API->>Processor: Return paragraph plan
        Processor->>Output: Save instruction with plan
    end
```

Sources: [agentwrite/plan.py:56-67](), [agentwrite/plan.py:18-54]()

## Prompt Engineering

The plan prompt template is designed to elicit a structured response from GPT-4o, with specific formatting requirements:

```
Paragraph 1 - Main Point: [Detailed description] - Word Count: [e.g., 400 words]
Paragraph 2 - Main Point: [Detailed description] - Word Count: [e.g., 1000 words]
...
```

Key prompt design considerations include:
- Each paragraph's plan should be self-contained and focused
- Word count constraints (200-1000 words per paragraph) ensure appropriate granularity
- The entire writing instruction must be covered by the combined paragraphs

Sources: [agentwrite/prompts/plan.txt:7-13]()

## Implementation Details

### Function: get_response_gpt4

This function handles communication with the GPT-4o API, including error handling and retries for reliability.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| prompt | The planning prompt with instruction | Required |
| max_new_tokens | Maximum number of tokens in response | 1024 |
| temperature | Sampling temperature for generation | 1.0 |
| stop | Token sequences to stop generation | None |

The function includes robust error handling with up to 10 retry attempts for API failures.

Sources: [agentwrite/plan.py:18-54]()

### Function: get_pred

This function processes a batch of writing instructions, generating plans for each and saving the results.

| Parameter | Description |
|-----------|-------------|
| rank | Process rank for parallel execution |
| world_size | Total number of parallel processes |
| data | Subset of instructions to process |
| max_new_tokens | Maximum tokens for generation |
| fout | Output file handler |
| template | Prompt template from plan.txt |

Sources: [agentwrite/plan.py:56-67]()

## Parallel Processing

The Planning Stage utilizes parallel processing to handle large volumes of instructions efficiently:

```mermaid
flowchart TD
    A["Input Data"] --> B["Data Splitting"]
    B --> C["Process 1"]
    B --> D["Process 2"]
    B --> E["..."]
    B --> F["Process N"]
    
    C --> G["Shared Output File<br>(plan.jsonl)"]
    D --> G
    E --> G
    F --> G
```

Key features of the parallel implementation:
- Data is divided into `world_size` subsets (default: 8 processes)
- Each process handles a non-overlapping subset of instructions
- All processes write to the same output file with appropriate synchronization
- Previously processed instructions are skipped to enable resuming interrupted runs

Sources: [agentwrite/plan.py:98-105]()

## Input/Output Format

### Input Format
Each entry in the input file (`instructions.jsonl`) contains at minimum:
```json
{
  "prompt": "Writing instruction text"
}
```

### Output Format
The planning stage adds a `plan` field to each instruction:
```json
{
  "prompt": "Writing instruction text",
  "plan": "Paragraph 1 - Main Point: ... - Word Count: ...\nParagraph 2 - ..."
}
```

Sources: [agentwrite/plan.py:78-82]()

## Example Plan Output

Below is an example of what the plan output might look like for a sample instruction:

```
Paragraph 1 - Main Point: Introduction to renewable energy sources and their importance in combating climate change - Word Count: 300 words

Paragraph 2 - Main Point: Detailed exploration of solar energy technology, current implementations, and future potential - Word Count: 800 words

Paragraph 3 - Main Point: Analysis of wind energy systems, including onshore and offshore developments - Word Count: 700 words

Paragraph 4 - Main Point: Examination of hydroelectric power and geothermal energy alternatives - Word Count: 600 words

Paragraph 5 - Main Point: Discussion of challenges in transitioning to renewable energy, including storage and distribution issues - Word Count: 500 words

Paragraph 6 - Main Point: Economic considerations and policy recommendations for accelerating renewable adoption - Word Count: 400 words

Paragraph 7 - Main Point: Conclusion summarizing the path forward for renewable energy implementation - Word Count: 250 words
```

This structured plan will guide the subsequent writing stage in generating cohesive long-form content that addresses all aspects of the original instruction.

Sources: [agentwrite/prompts/plan.txt:9-11]()

---

# Page: Writing Stage

# Writing Stage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentwrite/prompts/write.txt](agentwrite/prompts/write.txt)
- [agentwrite/write.py](agentwrite/write.py)

</details>



## Purpose and Overview

The Writing Stage is the second major component of the AgentWrite pipeline, following the [Planning Stage](#4.1). While the Planning Stage creates a paragraph-by-paragraph outline, the Writing Stage executes this plan to generate the actual long-form content, producing complete written documents used for training LongWriter models. This system enables the automated creation of high-quality training data consisting of long-form content (potentially 10,000+ words) by progressively generating one paragraph at a time.

Sources: [agentwrite/write.py]()

## Process Flow

The Writing Stage follows a sequential, paragraph-by-paragraph generation approach, building on the plans created in the previous stage:

```mermaid
flowchart TD
    A["Input: Writing Instruction + Paragraph Plan"] --> B["Load Template from write.txt"]
    B --> C["Initialize Empty Text"]
    C --> D{{"For Each Step in Plan"}}
    D --> E["Check Cache for Existing Paragraph"]
    E -->|"Paragraph in Cache"| F["Retrieve from Cache"]
    E -->|"Not in Cache"| G["Format Prompt with Instruction,<br>Plan, Current Text, and Step"]
    G --> H["Call GPT-4o API to<br>Generate Next Paragraph"]
    H --> I["Cache Generated Paragraph"]
    F --> J["Append Paragraph to Text"]
    I --> J
    J --> K["Continue to Next Step"]
    K --> D
    D -->|"All Steps Completed"| L["Output: Complete Long-form Content"]
```

Sources: [agentwrite/write.py:56-88](), [agentwrite/prompts/write.txt]()

## Implementation Architecture

The Writing Stage is implemented in `write.py` and uses a multi-process architecture to process multiple writing tasks in parallel:

```mermaid
classDiagram
    class main{
        +load_data()
        +load_template()
        +split_data()
        +start_processes()
    }
    
    class get_pred{
        +process_items(data)
        +generate_paragraphs()
        +save_results()
    }
    
    class get_response_gpt4{
        +call_openai_api()
        +handle_errors()
        +return_response()
    }
    
    class Caching{
        +check_cache()
        +update_cache()
    }
    
    main --> get_pred: Creates processes
    get_pred --> get_response_gpt4: Calls for each paragraph
    get_pred --> Caching: Uses for efficiency
```

Sources: [agentwrite/write.py:16-54](), [agentwrite/write.py:99-137]()

## Key Components

### 1. Prompt Template

The system uses a structured prompt template (`write.txt`) to instruct GPT-4o on generating each paragraph. The template is designed to:

- Provide context from the original writing instruction
- Include the full paragraph-by-paragraph plan
- Supply all previously written text
- Specify which paragraph is being generated
- Guide the model to focus only on the current paragraph

Example template structure:
```
You are an excellent writing assistant. I will give you an original writing instruction and my planned writing steps...

Writing instruction:
$INST$

Writing steps:
$PLAN$

Already written text:
$TEXT$

Please integrate the original writing instruction, writing steps, and the already written text, and now continue writing $STEP$...
```

Sources: [agentwrite/prompts/write.txt:1-15]()

### 2. API Interaction

The system communicates with the OpenAI API (specifically GPT-4o) through the `get_response_gpt4` function:

```mermaid
sequenceDiagram
    participant WS as "Writing Stage"
    participant API as "OpenAI API"
    
    WS->>WS: Format prompt with instruction, plan, text, and step
    WS->>API: Send POST request to /v1/chat/completions
    Note over WS,API: Includes formatted prompt, temperature, and max tokens
    API->>WS: Return generated paragraph
    WS->>WS: Handle potential errors (retry up to 10 times)
    WS->>WS: Add paragraph to document
```

Sources: [agentwrite/write.py:18-54]()

### 3. Caching System

To improve efficiency and avoid regenerating identical content, the Writing Stage implements a comprehensive caching mechanism:

- Cache is stored as a dictionary with two-level keys: instruction and step
- Cached responses are persisted to disk in `write_cache.jsonl`
- Before generating a paragraph, the system checks if it already exists in the cache
- New generations are immediately cached after creation

Sources: [agentwrite/write.py:112-119](), [agentwrite/write.py:68-71](), [agentwrite/write.py:77-81]()

### 4. Parallel Processing

To handle multiple document generations efficiently, the system employs a multi-process architecture:

1. Data is divided into equal subsets based on the specified `world_size` (number of processes)
2. Each process runs the `get_pred` function on its own subset of data 
3. All processes write to the same output file and cache file
4. This approach significantly accelerates the data generation process

Sources: [agentwrite/write.py:130-137]()

## Data Flow

The Writing Stage processes and produces data in the following formats:

```mermaid
flowchart LR
    A["Input (plan.jsonl)"] --> B["Writing Stage"]
    B --> C["Output (write.jsonl)"]
    B --> D["Cache (write_cache.jsonl)"]
    
    subgraph "Input Format"
        E["{
'prompt': 'writing instruction',
'plan': 'step1\nstep2\n...'
}"]
    end
    
    subgraph "Output Format"
        F["{
'prompt': 'writing instruction',
'plan': 'step1\nstep2\n...',
'write': ['paragraph1', 'paragraph2', ...]
}"]
    end
    
    subgraph "Cache Format"
        G["{
'prompt': 'writing instruction',
'step': 'specific step',
'response': 'generated paragraph'
}"]
    end
    
    A --- E
    C --- F
    D --- G
```

Sources: [agentwrite/write.py:100-104](), [agentwrite/write.py:78](), [agentwrite/write.py:84-86]()

## Usage

The Writing Stage is typically run after completing the Planning Stage:

1. Input: The script expects a `plan.jsonl` file containing writing instructions and paragraph plans
2. Execution: Run `python agentwrite/write.py` (with appropriate API credentials)
3. Output: Produces `write.jsonl` with complete documents and maintains a cache in `write_cache.jsonl`

The output documents are used as training data for LongWriter models, forming the core of the LongWriter-6k dataset.

Sources: [agentwrite/write.py:100-104]()

## Integration with AgentWrite Pipeline

The Writing Stage is the second major component in the AgentWrite pipeline workflow:

```mermaid
flowchart LR
    A["Writing Instructions"] --> B["Planning Stage<br>(plan.py)"]
    B --> C["Plan Output<br>(plan.jsonl)"]
    C --> D["Writing Stage<br>(write.py)"]
    D --> E["Final Output<br>(write.jsonl)"]
    E --> F["Training Data<br>for LongWriter Models"]
    
    style D fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [agentwrite/write.py]()

## Error Handling

The Writing Stage implements several error handling mechanisms:

1. API call retries (up to 10 attempts) for transient errors
2. Special handling for context length exceeded errors
3. Content policy violation detection
4. Exception catching to prevent process termination on individual item failures

Sources: [agentwrite/write.py:18-54](), [agentwrite/write.py:87-88]()

This robust design ensures that the Writing Stage can reliably generate high-quality long-form content for training LongWriter models, even when processing large datasets with thousands of writing instructions.

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trans_web_demo.py](trans_web_demo.py)
- [vllm_inference.py](vllm_inference.py)

</details>



This page describes the various methods for deploying LongWriter models in practical applications. LongWriter supports three main deployment options, each with different trade-offs in terms of simplicity, performance, and interactivity. For information about the models themselves, see [LongWriter Models](#2).

## Overview of Deployment Methods

LongWriter models can be deployed using three different approaches:

1. **Standard Deployment**: Using the Transformers library for straightforward implementation
2. **High-Performance Deployment**: Using vLLM for significantly faster inference
3. **Interactive Web Demo**: Using Gradio to create a user-friendly chat interface

The diagram below shows the overall deployment architecture:

```mermaid
flowchart LR
    A["LongWriter Models"] --> B{"Deployment Method"}
    
    B -->|"Transformers Library"| C["Standard Deployment"]
    C -->|"model.chat()"| D["Text Generation"]
    
    B -->|"vLLM Library"| E["Fast Deployment"]
    E -->|"model.generate()"| F["10,000+ words in one minute"]
    
    B -->|"Gradio Library"| G["Interactive Web Demo"]
    G -->|"Streaming Generation"| H["User Interface"]
```

Sources: [README.md:28-49](), [vllm_inference.py](), [trans_web_demo.py]()

## Deployment Prerequisites

Before deploying LongWriter models, ensure you have the necessary dependencies installed:

```
transformers>=4.43.0
torch
```

For vLLM deployment, you'll also need:
```
vllm
```

For the web demo, additional requirements include:
```
gradio
```

Sources: [README.md:31-32]()

## Standard Deployment with Transformers

The standard deployment method uses Hugging Face's Transformers library to load and run LongWriter models. This is the simplest deployment option and requires minimal setup.

### Code Implementation

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("THUDM/LongWriter-glm4-9b", 
                                            torch_dtype=torch.bfloat16, 
                                            trust_remote_code=True, 
                                            device_map="auto")
model = model.eval()

query = "Write a 10000-word China travel guide"
response, history = model.chat(tokenizer, query, history=[], max_new_tokens=32768, temperature=0.5)
print(response)
```

### Technical Workflow

The diagram below illustrates the standard deployment workflow:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant Chat as "model.chat()"
    
    User->>Tokenizer: "from_pretrained(model_path)"
    User->>Model: "from_pretrained(model_path)"
    User->>Chat: "Send query and parameters"
    Chat->>Tokenizer: "Process input"
    Tokenizer->>Chat: "Return tokenized input"
    Chat->>Model: "Generate with max_new_tokens"
    Model->>Chat: "Return generated text"
    Chat->>User: "Return response and history"
```

### Key Parameters

- `model_path`: Path to the model (e.g., "THUDM/LongWriter-glm4-9b" or "THUDM/LongWriter-llama3.1-8b")
- `trust_remote_code`: Must be set to `True` for proper model loading
- `torch_dtype`: Setting to `torch.bfloat16` enables efficient memory usage
- `device_map`: "auto" for automatic GPU allocation
- `max_new_tokens`: Controls the maximum length of generated text (up to 32768)
- `temperature`: Controls randomness in generation (lower values = more deterministic output)

Sources: [README.md:35-44]()

## High-Performance Deployment with vLLM

For applications requiring faster inference, LongWriter models can be deployed using the vLLM library. This deployment method enables generating 10,000+ words in just one minute, making it ideal for production environments with high throughput requirements.

### Code Implementation

```python
from vllm import LLM, SamplingParams

model = LLM(
    model="THUDM/LongWriter-glm4-9b",
    dtype="auto",
    trust_remote_code=True,
    tensor_parallel_size=1,
    max_model_len=32768,
    gpu_memory_utilization=1,
)
tokenizer = model.get_tokenizer()

stop_token_ids = [tokenizer.eos_token_id, tokenizer.get_command("<|user|>"), 
                 tokenizer.get_command("<|observation|>")]
generation_params = SamplingParams(
    temperature=0.5,
    top_p=0.8,
    top_k=50,
    max_tokens=32768,
    repetition_penalty=1,
    stop_token_ids=stop_token_ids
)

query = "Write a 10000-word China travel guide"
input_ids = tokenizer.build_chat_input(query, history=[], role='user').input_ids[0].tolist()
outputs = model.generate(
    sampling_params=generation_params,
    prompt_token_ids=[input_ids],
)
output = outputs[0]
print(output.outputs[0].text)
```

### Technical Workflow

The diagram below illustrates the vLLM deployment workflow:

```mermaid
sequenceDiagram
    participant User
    participant LLM as "vLLM.LLM"
    participant Tokenizer as "model.get_tokenizer()"
    participant Params as "SamplingParams"
    participant Generator as "model.generate()"
    
    User->>LLM: "Initialize with model path"
    User->>Tokenizer: "Get tokenizer from LLM"
    User->>Params: "Configure generation parameters"
    User->>Tokenizer: "build_chat_input(query, history, role)"
    Tokenizer->>User: "Return input_ids"
    User->>Generator: "Call with params and input_ids"
    Generator->>User: "Return generated text"
```

### Key Parameters

- `model`: Path to the model (e.g., "THUDM/LongWriter-glm4-9b")
- `dtype`: "auto" for automatic precision selection
- `trust_remote_code`: Must be set to `True` for proper model loading
- `tensor_parallel_size`: Number of GPUs for tensor parallelism
- `max_model_len`: Maximum sequence length (32768 for full context window)
- `gpu_memory_utilization`: Control GPU memory usage (1 = maximum utilization)
- `temperature`, `top_p`, `top_k`: Control generation diversity
- `max_tokens`: Maximum number of tokens to generate
- `stop_token_ids`: Tokens that signal the end of generation

Sources: [vllm_inference.py:1-30](), [README.md:18](), [README.md:49]()

## Interactive Web Demo Deployment

For interactive applications, LongWriter provides a web demo interface using Gradio. This creates a chat-like interface where users can interact with the model in real-time.

### Setup and Launch

To deploy the web demo:

```bash
CUDA_VISIBLE_DEVICES=0 python trans_web_demo.py
```

By default, this launches a local web server at `http://127.0.0.1:8008` and also creates a public sharable link.

### Web Demo Architecture

The diagram below illustrates the web demo architecture:

```mermaid
flowchart TD
    A["User"] -->|"Input Query"| B["Gradio Interface"]
    
    C["load_model_and_tokenizer()"] -->|"Initialize"| D["AutoModelForCausalLM"]
    C -->|"Initialize"| E["AutoTokenizer"]
    
    B -->|"Submit Query"| F["predict() Function"]
    
    F -->|"Process"| G["tokenizer.build_chat_input()"]
    G -->|"Provide"| H["model_inputs"]
    
    I["TextIteratorStreamer"] <-->|"Stream Tokens"| J["Thread(model.generate)"]
    
    H -->|"Input to"| J
    J -->|"Generate"| I
    I -->|"Stream to"| F
    F -->|"Update"| B
    B -->|"Display"| A
```

### Key Components

- `MODEL_PATH`: Environment variable for model path (defaults to "THUDM/LongWriter-glm4-9b")
- `load_model_and_tokenizer()`: Utility function to load model and tokenizer
- `StopOnTokens`: Custom stopping criteria for text generation
- `predict()`: Main function for generating text based on input
- `TextIteratorStreamer`: Enables token-by-token streaming for responsive UI
- `gr.Blocks()`: Gradio interface components

### UI Features

The web demo provides several interactive features:

- Chat history display
- Text input area
- System prompt configuration
- Clear history button
- Generation parameter controls:
  - Maximum length slider (up to 32768 tokens)
  - Top P slider (0-1)
  - Temperature slider (0.01-1)

Sources: [trans_web_demo.py:1-143](), [README.md:45-48]()

## Deployment Options Comparison

| Deployment Method | Implementation | Pros | Cons | Use Case |
|-------------------|----------------|------|------|----------|
| Transformers | Standard Python with `transformers` | Simple setup, official model support | Slower inference | Development, testing |
| vLLM | `vllm` library with optimized backend | 10,000+ words in one minute, efficient memory usage | More complex setup | Production, high-throughput |
| Web Demo | Gradio interface with streaming | Interactive UI, real-time response | Requires web server | Demonstrations, user testing |

## Technical Implementation Details

The following diagram shows how the three deployment options relate to the underlying LongWriter model architecture:

```mermaid
classDiagram
    class LongWriterModel {
        +THUDM/LongWriter-glm4-9b
        +THUDM/LongWriter-llama3.1-8b
    }
    
    class TransformersDeployment {
        +AutoModelForCausalLM
        +AutoTokenizer
        +model.chat()
        +torch_dtype
        +device_map
    }
    
    class vLLMDeployment {
        +vLLM.LLM
        +SamplingParams
        +model.generate()
        +tensor_parallel_size
        +gpu_memory_utilization
    }
    
    class WebDemoDeployment {
        +gr.Blocks()
        +TextIteratorStreamer
        +Thread(model.generate)
        +StopOnTokens
        +predict()
    }
    
    LongWriterModel <|-- TransformersDeployment
    LongWriterModel <|-- vLLMDeployment
    TransformersDeployment <|-- WebDemoDeployment
```

Each deployment method uses different techniques to optimize for specific use cases while accessing the same underlying LongWriter models.

Sources: [README.md:28-49](), [vllm_inference.py](), [trans_web_demo.py]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| ImportError | Missing dependencies | Ensure transformers>=4.43.0 is installed |
| CUDA out of memory | Model too large for GPU | Use torch_dtype=torch.bfloat16 or float16, reduce batch size |
| Generation stops early | Incorrect stopping criteria | Check stop_token_ids configuration |
| Web demo not accessible | Network configuration | Check server_name and server_port settings |
| Slow inference with transformers | Default implementation is not optimized | Switch to vLLM deployment for faster generation |

---

# Page: Transformers Deployment

# Transformers Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide explains how to deploy LongWriter models using the Transformers library. The focus is on standard deployment with transformers for generating long-form content of 10,000+ words. For alternative deployment methods, see [vLLM Deployment](#5.2) for faster inference or [Web Demo](#5.3) for interactive interfaces.

## Prerequisites

Before deploying LongWriter models with Transformers, ensure your environment meets the following requirements:

- Python 3.8+
- `transformers>=4.43.0`
- PyTorch 2.0+
- Sufficient GPU memory (at least 16GB recommended)
- Internet connection for model downloading (first-time use only)

You can install the required packages using pip:

```bash
pip install transformers>=4.43.0 torch accelerate
```

Sources: [README.md:31-32]()

## Model Architecture Overview

The LongWriter deployment with transformers involves loading pre-trained models and generating text through the model's chat interface. Here's a high-level overview of the architecture:

```mermaid
flowchart TD
    A["User Input<br>(Writing Instruction)"] --> B["Transformers Pipeline"]
    
    subgraph "Transformers Pipeline"
        B1["AutoTokenizer"] --> B2["AutoModelForCausalLM"]
        B2 --> B3["model.chat() Method"]
    end
    
    B --> C["Long-form Text Generation<br>(10,000+ words)"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
```

Sources: [README.md:28-49]()

## Available Models

LongWriter provides two pre-trained models that can be deployed with the Transformers library:

| Model Name | Base Model | Parameters | Context Length |
|------------|------------|------------|----------------|
| LongWriter-glm4-9b | GLM-4-9B | 9 billion | 128K tokens |
| LongWriter-llama3.1-8b | Meta-Llama-3.1-8B | 8 billion | 128K tokens |

Both models are fine-tuned to excel at generating long-form content (10,000+ words) while maintaining coherence and quality.

Sources: [README.md:34-35]()

## Basic Model Loading

To load a LongWriter model using the Transformers library, follow this process:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant GPU as "GPU Memory"
    
    User->>Tokenizer: Load tokenizer
    Note over Tokenizer: trust_remote_code=True
    
    User->>Model: Load model
    Note over Model: torch_dtype=torch.bfloat16<br>trust_remote_code=True<br>device_map="auto"
    
    Model->>GPU: Allocate memory
    Note over GPU: Model weights loaded to GPU
    
    User->>Model: Set to evaluation mode
    Note over Model: model.eval()
```

The code to load the model is as follows:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)

# Load model
model = AutoModelForCausalLM.from_pretrained(
    "THUDM/LongWriter-glm4-9b", 
    torch_dtype=torch.bfloat16, 
    trust_remote_code=True, 
    device_map="auto"
)

# Set model to evaluation mode
model = model.eval()
```

Sources: [README.md:36-40]()

## Generating Long-form Content

After loading the model, you can use the `chat()` method to generate long-form content. This method handles the interaction between the user query and the model's response:

```mermaid
flowchart TD
    A["User Query"] --> B["model.chat()"]
    C["Chat History (Optional)"] --> B
    D["Generation Parameters"] --> B
    
    subgraph "model.chat() Function"
        E["Tokenization"] --> F["Forward Pass"]
        F --> G["Token Generation"]
        G --> H["Decoding"]
    end
    
    B --> I["Generated Response"]
    B --> J["Updated History"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
```

The code to generate content is:

```python
# Define query
query = "Write a 10000-word China travel guide"

# Generate response
response, history = model.chat(
    tokenizer, 
    query, 
    history=[], 
    max_new_tokens=32768,
    temperature=0.5
)

# Print response
print(response)
```

Key parameters for generation:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `tokenizer` | Tokenizer object | loaded tokenizer |
| `query` | User input prompt | string |
| `history` | Chat history | empty list for first interaction |
| `max_new_tokens` | Maximum length of generated text | 32768 (for long outputs) |
| `temperature` | Controls randomness | 0.5 (lower = more deterministic) |

Sources: [README.md:41-44]()

## Memory Considerations

When generating extremely long texts, memory management becomes crucial. Here are some strategies to optimize memory usage:

1. **Use lower precision**: The example uses `torch.bfloat16` which reduces memory usage while maintaining reasonable quality.

2. **Device mapping**: The `device_map="auto"` parameter allows the model to be automatically distributed across available GPUs or offloaded to CPU when necessary.

3. **Batch size**: For standard deployment, keep batch size to 1 as larger batches can significantly increase memory usage.

4. **Gradient checkpointing**: Not needed for inference but can be useful for fine-tuning.

5. **Model offloading**: For very large models or limited GPU resources, consider using CPU offloading for some layers.

Sources: [README.md:36-40]()

## Transformers vs. vLLM Comparison

While both Transformers and vLLM can deploy LongWriter models, there are significant differences in performance and requirements:

| Feature | Transformers | vLLM |
|---------|--------------|------|
| Setup Complexity | Simpler to set up | Requires additional installation |
| Generation Speed | Standard speed | Much faster (10,000+ words in one minute) |
| Memory Efficiency | Standard memory usage | Better memory efficiency |
| Integration | Natively supported in many Python environments | Requires separate API calls |
| Customization | More flexible for custom logic | More optimized for throughput |

For high-performance requirements or production settings, consider using vLLM deployment as described in [vLLM Deployment](#5.2).

Sources: [README.md:18](), [README.md:49]()

## Deployment with Web Interface

If you want to deploy a chatbot interface similar to the one shown in the teaser video, you can use the `trans_web_demo.py` script which utilizes Gradio to create a web interface on top of the Transformers deployment:

```bash
CUDA_VISIBLE_DEVICES=0 python trans_web_demo.py
```

For more details on the web interface, see [Web Demo](#5.3).

Sources: [README.md:45-48]()

## Troubleshooting

Here are solutions to common issues you might encounter when deploying LongWriter models with Transformers:

1. **Out of memory errors**: 
   - Reduce `max_new_tokens`
   - Use a lower precision (e.g., `torch_dtype=torch.float16`)
   - Use `device_map="auto"` for automatic memory management

2. **Slow generation**: 
   - Consider using [vLLM Deployment](#5.2) for faster generation
   - Adjust generation parameters like temperature and top_k

3. **Model loading errors**: 
   - Ensure `trust_remote_code=True` is set for both tokenizer and model
   - Check internet connection for model downloading
   - Verify that you have sufficient disk space

4. **Unexpected outputs**: 
   - Adjust generation parameters like temperature (lower for more deterministic outputs)
   - Check the input prompt formatting
   - Ensure the model is in evaluation mode with `model.eval()`

Sources: [README.md:31-44]()

## Complete Example

Here's a complete example that includes error handling and additional generation parameters:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

try:
    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained("THUDM/LongWriter-glm4-9b", trust_remote_code=True)
    
    # Load model with proper configuration
    model = AutoModelForCausalLM.from_pretrained(
        "THUDM/LongWriter-glm4-9b", 
        torch_dtype=torch.bfloat16, 
        trust_remote_code=True, 
        device_map="auto"
    )
    
    # Set model to evaluation mode
    model = model.eval()
    
    # Define query
    query = "Write a 10000-word China travel guide"
    
    # Generate response with additional parameters
    response, history = model.chat(
        tokenizer, 
        query, 
        history=[], 
        max_new_tokens=32768,
        temperature=0.5,
        top_p=0.9,
        repetition_penalty=1.1
    )
    
    # Print response
    print(f"Generated {len(response.split())} words")
    print(response[:1000] + "...")  # Print first 1000 characters
    
except Exception as e:
    print(f"Error: {e}")
```

Sources: [README.md:36-44]()

---

# Page: vLLM Deployment

# vLLM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vllm_inference.py](vllm_inference.py)

</details>



## Purpose and Scope

This document provides a technical guide for deploying LongWriter models using vLLM (a high-performance inference framework), enabling significantly faster generation speeds. With vLLM deployment, LongWriter models can generate 10,000+ words in approximately one minute, compared to the standard Transformers deployment which takes considerably longer. This page covers setup, configuration, and usage of vLLM with LongWriter models.

For information about standard Transformers-based deployment, see [Transformers Deployment](#5.1). For web demo deployment options, see [Web Demo](#5.3).

Sources: [README.md:48-49]()

## vLLM Overview

vLLM is a high-throughput and memory-efficient inference engine designed to accelerate large language model (LLM) inference. It implements PagedAttention, an attention algorithm that effectively manages attention key and value tensors using a paging system similar to virtual memory in operating systems. This architecture enables faster inference while maintaining memory efficiency.

When used with LongWriter models, vLLM significantly improves generation speed without sacrificing quality, making it ideal for production environments where response time is critical.

```mermaid
flowchart TD
    A["LongWriter Models"] --> B{"Deployment Method"}
    
    B -->|"Standard Method"| C["Transformers Library"]
    C --> D["model.chat() API"]
    D --> E["Standard Generation\n(Slower but Simple)"]
    
    B -->|"High-performance Method"| F["vLLM Engine"]
    F --> G["LLM.generate() API"]
    G --> H["Fast Generation\n(10,000+ words in ~1 minute)"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
    style G fill:#f5f5f5,stroke:#333,stroke-width:1px
    style H fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**Deployment Comparison Diagram: LongWriter Deployment Options**

Sources: [README.md:48-49](), [vllm_inference.py:1-30]()

## vLLM Setup Requirements

To deploy LongWriter models with vLLM, you'll need to set up the appropriate environment:

1. **Hardware Requirements**:
   - NVIDIA GPU(s) with CUDA support
   - Sufficient VRAM to load the model (recommended minimum: 24GB)
   - For multi-GPU deployments, NVLink or similar high-bandwidth connections are recommended

2. **Software Requirements**:
   - Python 3.8+
   - PyTorch 2.0+
   - CUDA Toolkit compatible with your PyTorch version
   - vLLM library

3. **Installation**:
   - Install vLLM: `pip install vllm`
   - For tensor parallelism across multiple GPUs, ensure proper CUDA configuration

Sources: [vllm_inference.py:3-11]()

## vLLM Deployment Architecture

The vLLM deployment architecture consists of several key components that work together to enable efficient inference:

```mermaid
graph TD
    subgraph "vLLM Deployment Architecture"
        A["vLLM.LLM Class"] --> B["Model Loading\n(THUDM/LongWriter-glm4-9b)"]
        B --> C["Tokenizer Initialization"]
        
        D["Input Processing"] --> E["Tokenizer.build_chat_input()"]
        E --> F["Token IDs"]
        
        G["Generation Configuration"] --> H["SamplingParams\n(temperature, top_p, etc.)"]
        
        F --> I["LLM.generate()"]
        H --> I
        
        I --> J["Generated Output"]
        
        C -.-> E
    end
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
    style G fill:#f5f5f5,stroke:#333,stroke-width:1px
    style H fill:#f5f5f5,stroke:#333,stroke-width:1px
    style I fill:#f5f5f5,stroke:#333,stroke-width:1px
    style J fill:#f5f5f5,stroke:#333,stroke-width:1px
```

**vLLM Deployment Architecture Diagram: Core Components and Data Flow**

Sources: [vllm_inference.py:1-30]()

## Implementing vLLM for LongWriter

### Model Initialization

The first step in deploying LongWriter with vLLM is initializing the LLM object with appropriate configuration:

```python
from vllm import LLM, SamplingParams

model = LLM(
    model= "THUDM/LongWriter-glm4-9b",
    dtype="auto",
    trust_remote_code=True,
    tensor_parallel_size=1,
    max_model_len=32768,
    gpu_memory_utilization=1,
)
```

Key parameters in the LLM initialization:

| Parameter | Description | Default Value | Notes |
|-----------|-------------|---------------|-------|
| model | Model identifier or path | Required | Can be Hugging Face model ID or local path |
| dtype | Data type for model weights | "auto" | Options: float16, bfloat16, float32, auto |
| trust_remote_code | Allow execution of model's custom code | True | Required for LongWriter models |
| tensor_parallel_size | Number of GPUs for tensor parallelism | 1 | Increase for multi-GPU deployment |
| max_model_len | Maximum sequence length | 32768 | Supports LongWriter's long context capabilities |
| gpu_memory_utilization | GPU memory usage ratio | 1.0 | Reduce if experiencing OOM errors |

Sources: [vllm_inference.py:3-10]()

### Tokenizer and Generation Parameters

After initializing the model, configure the tokenizer and generation parameters:

```python
tokenizer = model.get_tokenizer()

stop_token_ids = [tokenizer.eos_token_id, tokenizer.get_command("<|user|>"), tokenizer.get_command("<|observation|>")]
generation_params = SamplingParams(
    temperature=0.5,
    top_p=0.8,
    top_k=50,
    max_tokens=32768,
    repetition_penalty=1,
    stop_token_ids=stop_token_ids
)
```

Important generation parameters:

| Parameter | Description | Value Range | Notes |
|-----------|-------------|-------------|-------|
| temperature | Randomness of generation | 0.0-1.0 | Lower for more deterministic output |
| top_p | Nucleus sampling parameter | 0.0-1.0 | Controls diversity of generation |
| top_k | Limits vocabulary to top-k tokens | Integer > 0 | Lower for more focused output |
| max_tokens | Maximum new tokens to generate | Integer > 0 | Set high for long-form content |
| repetition_penalty | Penalizes token repetition | ≥ 1.0 | Higher values reduce repetition |
| stop_token_ids | Tokens that stop generation | List of IDs | Model-specific; includes EOS and special tokens |

Sources: [vllm_inference.py:11-21]()

### Input Processing and Generation

The final step is processing the input and generating text:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant LLM
    participant Output
    
    User->>Tokenizer: "query = 'Write a 10000-word China travel guide'"
    Tokenizer->>Tokenizer: "tokenizer.build_chat_input(query, history=[], role='user')"
    Tokenizer->>LLM: "input_ids"
    LLM->>LLM: "model.generate(sampling_params, prompt_token_ids)"
    LLM->>Output: "outputs[0].outputs[0].text"
    Output->>User: "Generated 10,000+ word text"
```

**vLLM Generation Sequence Diagram: From User Input to Generated Output**

Sources: [vllm_inference.py:23-30]()

The complete generation workflow involves:

1. Preparing the input query
2. Converting the query to token IDs using the tokenizer
3. Calling the model's generate method with appropriate parameters
4. Extracting the generated text from the output

```python
query = "Write a 10000-word China travel guide"
input_ids = tokenizer.build_chat_input(query, history=[], role='user').input_ids[0].tolist()
outputs = model.generate(
    sampling_params=generation_params,
    prompt_token_ids=[input_ids],
)
output = outputs[0]
print(output.outputs[0].text)
```

Sources: [vllm_inference.py:23-30]()

## Performance Optimization

To achieve optimal performance with vLLM deployment, consider the following techniques:

### Multi-GPU Deployment

For faster inference, distribute the model across multiple GPUs using tensor parallelism:

```python
model = LLM(
    model="THUDM/LongWriter-glm4-9b",
    tensor_parallel_size=4,  # Use 4 GPUs
    max_model_len=32768,
    gpu_memory_utilization=0.9,
)
```

### Batch Processing

For handling multiple requests efficiently, leverage vLLM's batching capabilities:

```python
# Example of batch processing
input_texts = ["Write a story about space", "Write a 5000-word essay on climate change"]
prompt_token_ids = [tokenizer.build_chat_input(text, history=[], role='user').input_ids[0].tolist() for text in input_texts]
batch_outputs = model.generate(
    sampling_params=generation_params,
    prompt_token_ids=prompt_token_ids,
)
```

### Memory Optimization

If experiencing memory issues, adjust these parameters:

| Parameter | Effect | Recommendation |
|-----------|--------|----------------|
| gpu_memory_utilization | Controls GPU memory usage | Reduce from 1.0 to 0.8 or 0.7 |
| dtype | Data type precision | Use "bfloat16" if available, or "float16" |
| block_size | KV cache block size | Adjust based on your average sequence length |

Sources: [vllm_inference.py:3-10]()

## Troubleshooting

Common issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Out of memory error | Insufficient GPU memory | Reduce `gpu_memory_utilization`, use tensor parallelism, or use a lower precision |
| Slow generation | Single GPU deployment | Enable tensor parallelism across multiple GPUs |
| Custom code error | Missing or incompatible dependencies | Ensure `trust_remote_code=True` and check for model-specific dependencies |
| Generation stops early | Inappropriate stop tokens | Adjust `stop_token_ids` list to remove tokens that might appear in valid text |
| Low quality output | Suboptimal generation parameters | Tune temperature, top_p, and top_k values |

Sources: [vllm_inference.py:1-30](), [README.md:48-49]()

## Comparison with Transformers Deployment

| Feature | vLLM | Transformers |
|---------|------|-------------|
| Generation Speed | ~10,000 words per minute | Significantly slower |
| Memory Efficiency | Higher (PagedAttention) | Lower |
| Multi-GPU Support | Native tensor parallelism | Manual implementation required |
| Implementation Complexity | Moderate | Simple |
| API Compatibility | Requires custom input processing | Direct model.chat() API |
| Batch Processing | Efficient native support | Limited efficiency |

Sources: [README.md:35-49](), [vllm_inference.py:1-30]()

## Conclusion

vLLM deployment provides a substantial performance improvement for LongWriter models, enabling the generation of 10,000+ words in approximately one minute. This makes it particularly suitable for applications requiring fast response times with long-form content generation.

The implementation requires slightly more configuration than the standard Transformers deployment but offers significant advantages in terms of speed and efficiency. For most production environments requiring long-form content generation, vLLM is the recommended deployment method for LongWriter models.

Sources: [README.md:48-49](), [vllm_inference.py:1-30]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trans_web_demo.py](trans_web_demo.py)

</details>



The Web Demo provides an interactive interface for users to interact with LongWriter models through a user-friendly chat interface built with Gradio. This page covers the deployment, configuration, and usage of the web demo component, which allows users to experience LongWriter's long-form generation capabilities directly through a browser interface. For information about other deployment options, see [Transformers Deployment](#5.1) and [vLLM Deployment](#5.2).

## Overview

The LongWriter Web Demo is a browser-based graphical user interface that allows users to interact with LongWriter models in a chat-like format. It provides a convenient way to test and demonstrate the capabilities of LongWriter models, particularly their ability to generate long-form content exceeding 10,000 words. The demo is built using Gradio, a Python library that simplifies creating web interfaces for machine learning models.

```mermaid
flowchart TD
    A["LongWriter Models"] --> B["Web Demo"]
    B --> C["Gradio UI"]
    C --> D["User Interaction"]
    
    B -- "uses" --> E["trans_web_demo.py"]
    E -- "loads" --> F["Model & Tokenizer"]
    E -- "creates" --> G["Interactive Chat Interface"]
```

Sources: [trans_web_demo.py:1-143](), [README.md:46-48]()

## Deployment

The web demo can be easily deployed by running the `trans_web_demo.py` script. This script handles loading the model, setting up the Gradio interface, and launching a local web server.

### Requirements

Before deploying the web demo, ensure you have the following requirements installed:
- Python 3.6+
- Gradio
- PyTorch
- Transformers

### Deployment Steps

1. Make sure you have the necessary libraries installed
2. Configure the model path if you're using a custom model
3. Run the script using the following command:

```bash
CUDA_VISIBLE_DEVICES=0 python trans_web_demo.py
```

The `CUDA_VISIBLE_DEVICES` environment variable specifies which GPU(s) to use. You can modify this based on your hardware setup.

Sources: [README.md:46-48](), [trans_web_demo.py:29-30]()

## Architecture

The web demo consists of several core components that work together to provide the interactive interface:

```mermaid
classDiagram
    class TransWebDemo {
        +load_model_and_tokenizer()
        +predict()
        +demo.launch()
    }
    
    class GradioInterface {
        +Chatbot
        +TextBox
        +Button
        +Slider
    }
    
    class ModelPredictor {
        +StopOnTokens
        +TextIteratorStreamer
        +Thread
    }
    
    class LongWriterModel {
        +AutoModelForCausalLM
        +AutoTokenizer
    }
    
    TransWebDemo --> GradioInterface : creates
    TransWebDemo --> ModelPredictor : uses
    TransWebDemo --> LongWriterModel : loads
    ModelPredictor --> LongWriterModel : generates with
```

Sources: [trans_web_demo.py:1-143]()

### Key Components

1. **Model Loader**: Loads the LongWriter model and tokenizer [trans_web_demo.py:37-47]()
2. **Prediction Engine**: Handles text generation using the loaded model [trans_web_demo.py:64-104]()
3. **Gradio Interface**: Creates and manages the web UI [trans_web_demo.py:107-140]()
4. **Thread Management**: Manages asynchronous text generation [trans_web_demo.py:97-98]()

Sources: [trans_web_demo.py:37-104]()

## User Interface

The web demo provides a chat-like interface with various controls to configure the model's generation parameters.

```mermaid
graph TD
    subgraph "Gradio UI Components"
        A["Chatbot"] -- "displays conversations" --> B["User Interface"]
        C["Text Input"] -- "captures user queries" --> B
        D["Submit Button"] -- "sends queries" --> B
        E["Configuration Sliders"] -- "control generation parameters" --> B
        F["Prompt Input"] -- "sets system prompt" --> B
        G["Clear History Button"] -- "resets conversation" --> B
    end
    
    B -- "sends to" --> H["Prediction Function"]
    H -- "calls" --> I["Model.generate()"]
    I -- "streams" --> J["TextIteratorStreamer"]
    J -- "updates" --> A
```

Sources: [trans_web_demo.py:107-140]()

### UI Elements

The Gradio interface includes the following components:

| Component | Description | Configuration |
|-----------|-------------|---------------|
| Chatbot | Displays conversation history | N/A |
| User Input | Textbox for entering queries | Multi-line text area |
| Submit Button | Submits the user query | Button |
| Prompt Input | Sets a system prompt for the conversation | Multi-line text area |
| Set Prompt Button | Applies the system prompt | Button |
| Clear History | Clears the conversation history | Button |
| Maximum Length | Controls the maximum length of the generated text | Slider (0-32768) |
| Top P | Controls the diversity of the generated text | Slider (0-1) |
| Temperature | Controls the randomness of the generated text | Slider (0.01-1) |

Sources: [trans_web_demo.py:107-125]()

## Generation Parameters

The web demo allows users to customize the text generation process through several parameters:

1. **Maximum Length**: Controls the maximum number of tokens that can be generated. The default is set to 32,768, which is enough for generating extremely long content (10,000+ words).

2. **Top P (nucleus sampling)**: Controls the diversity of the generated text by only considering tokens with cumulative probability above a threshold. Default is 0.8.

3. **Temperature**: Controls the randomness of the generated text. Higher values (e.g., 1.0) make the output more random, while lower values (e.g., 0.1) make it more deterministic. Default is 0.6.

These parameters can be adjusted using sliders in the UI to find the optimal settings for different types of content generation.

Sources: [trans_web_demo.py:122-124](), [trans_web_demo.py:86-96]()

## Text Generation Process

The text generation process in the web demo follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI
    participant PredictFunction
    participant ModelGenerate
    participant TextStreamer
    
    User->>GradioUI: Enter query
    User->>GradioUI: Click Submit
    GradioUI->>PredictFunction: Call predict()
    PredictFunction->>PredictFunction: Format input for model
    PredictFunction->>ModelGenerate: Launch generate() in thread
    ModelGenerate->>TextStreamer: Stream generated tokens
    loop For each token
        TextStreamer->>PredictFunction: Yield new token
        PredictFunction->>GradioUI: Update chatbot UI
        GradioUI->>User: Display partial response
    end
```

Sources: [trans_web_demo.py:64-104](), [trans_web_demo.py:97-104]()

### Generation Workflow

1. User submits a query through the Gradio interface
2. The query and conversation history are processed into the format expected by the model
3. A `TextIteratorStreamer` is created to handle token streaming
4. The model's `generate()` function is called in a separate thread to avoid blocking the UI
5. As new tokens are generated, they are streamed to the UI and displayed in real-time
6. The generation continues until a stopping criterion is met or the maximum length is reached

Sources: [trans_web_demo.py:64-104]()

## Advanced Configurations

The web demo can be configured in several ways:

### Model Selection

By default, the web demo uses the `THUDM/LongWriter-glm4-9b` model, but this can be changed by setting the `MODEL_PATH` environment variable:

```bash
MODEL_PATH=/path/to/your/model python trans_web_demo.py
```

This allows you to use different LongWriter models, such as the LongWriter-llama3.1-8b model mentioned in the README.

Sources: [trans_web_demo.py:29-30](), [README.md:34-44]()

### Server Configuration

The web demo launches a local web server, which can be configured using parameters in the `demo.launch()` method:

```python
demo.launch(server_name="127.0.0.1", server_port=8008, inbrowser=True, share=True)
```

- `server_name`: The hostname to bind to (default is "127.0.0.1")
- `server_port`: The port to use (default is 8008)
- `inbrowser`: Whether to automatically open the demo in a browser (default is True)
- `share`: Whether to create a public link that can be shared with others (default is True)

You can modify these parameters to suit your deployment needs.

Sources: [trans_web_demo.py:142-143]()

## Usage Examples

### Basic Conversation

To have a basic conversation with the model:

1. Enter your query in the "Input..." text box
2. Click the "Submit" button
3. Wait for the model to generate a response
4. Continue the conversation by entering your next query

### Using System Prompts

To set a system prompt that guides the model's behavior:

1. Enter your system prompt in the "Prompt" text box
2. Click the "Set Prompt" button
3. Start your conversation

System prompts can be used to give the model specific instructions or context, such as "You are an expert travel guide who specializes in Asian destinations" or "Write detailed responses with at least 1000 words per topic."

### Adjusting Generation Parameters

To customize the generation output:

1. Move the "Temperature" slider to adjust randomness (higher = more creative, lower = more deterministic)
2. Move the "Top P" slider to adjust diversity (higher = more diverse vocabulary)
3. Adjust the "Maximum length" slider based on how long you want the response to be

For generating very long content (10,000+ words), keep the maximum length at or near the default of 32,768.

## Troubleshooting

Common issues and their solutions:

1. **Out of Memory Errors**: If you encounter CUDA out of memory errors, you can:
   - Reduce the batch size or maximum length
   - Use a smaller model
   - Use a GPU with more VRAM

2. **Slow Generation**: If text generation is too slow:
   - Consider using the vLLM deployment option instead for faster inference (see [vLLM Deployment](#5.2))
   - Reduce the maximum length parameter
   - Use fewer conversation turns in the history

3. **Connection Issues**: If you cannot connect to the web demo:
   - Check that the server is running and the port is not being used by another application
   - Ensure your firewall is not blocking the connection
   - Try changing the `server_name` and `server_port` parameters

## Summary

The LongWriter Web Demo provides an accessible way to interact with LongWriter models through a user-friendly web interface. It offers a range of configuration options for customizing text generation, making it suitable for both casual exploration and more serious content generation tasks. With its ability to generate extremely long content (10,000+ words), the web demo showcases the core capabilities of LongWriter models in an interactive format.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the evaluation framework used for assessing LongWriter models' performance. It covers the overall evaluation process, benchmarks, metrics, and implementation details. For more specific information about evaluation benchmarks, see [Evaluation Benchmarks](#6.1), and for detailed descriptions of the evaluation metrics, see [Evaluation Metrics](#6.2).

Sources: [README.md:70-77]()

## Overview of the Evaluation Process

The LongWriter evaluation framework is designed to assess two key aspects of long-form text generation:

1. **Quality**: How well-written, coherent, and relevant the generated content is
2. **Length**: The maximum length capability of the model

The evaluation process consists of three main steps:
1. Generating responses from models using benchmark prompts
2. Evaluating the quality of the generated content
3. Assessing the length capabilities of the models

```mermaid
flowchart TD
    subgraph "Evaluation Input"
        LM["LongWriter Models"]
        LBW["LongBench-Write Dataset"]
        LWR["LongWrite-Ruler Dataset"]
    end

    subgraph "Response Generation"
        PRED["pred.py"]
    end

    subgraph "Evaluation Process"
        EVALQ["eval_quality.py"]
        EVALL["eval_length.py"]
        GPT4["GPT-4o Quality Judge"]
    end

    subgraph "Evaluation Output"
        QUALITY["Quality Score (Sq)"]
        LENGTH["Length Score (Sl)"]
        RESULTS["Final Evaluation Results"]
    end

    LM --> PRED
    LBW --> PRED
    LWR --> PRED
    
    PRED --> EVALQ
    PRED --> EVALL
    
    GPT4 --> EVALQ
    
    EVALQ --> QUALITY
    EVALL --> LENGTH
    
    QUALITY --> RESULTS
    LENGTH --> RESULTS
```

The evaluation framework implements a comprehensive pipeline for assessing both the quality and length capabilities of LongWriter models, using specialized benchmarks and metrics.

Sources: [README.md:71-77]()

## Benchmarks for Evaluation

LongWriter utilizes two complementary benchmarks for comprehensive evaluation:

### LongBench-Write

LongBench-Write is a benchmark designed to measure both the quality of long-form text generation and the output length. It provides a suite of prompts that require models to generate coherent, well-structured, and contextually appropriate long-form content.

Key features:
- Focuses on quality evaluation
- Includes a diverse set of writing tasks
- Assesses both output length and quality
- Provides a foundation for human-like evaluation

### LongWrite-Ruler

LongWrite-Ruler serves as a lightweight stress test specifically designed to evaluate the maximum output length capability of models. It tests the model's ability to maintain coherence and quality when generating extremely long texts.

Key features:
- Specialized for testing maximum output length
- Lightweight implementation
- Serves as a stress test for model capabilities

```mermaid
graph TD
    subgraph "LongWriter Evaluation Benchmarks"
        LBW["LongBench-Write"]
        LWR["LongWrite-Ruler"]
    end

    subgraph "LongBench-Write Features"
        LBW --> LBQ["Quality Assessment"]
        LBW --> LBL["Length Measurement"]
        LBW --> LBD["Diverse Writing Tasks"]
    end

    subgraph "LongWrite-Ruler Features"
        LWR --> LWM["Maximum Length Testing"]
        LWR --> LWS["Stress Testing"]
        LWR --> LWL["Lightweight Implementation"]
    end

    subgraph "Evaluation Focus"
        LBQ --> EVALQ["Quality Score (Sq)"]
        LBL --> EVALL1["Length Component"]
        LWM --> EVALL2["Length Score (Sl)"]
    end

    EVALQ --> FINAL["Final Evaluation Results"]
    EVALL1 --> FINAL
    EVALL2 --> FINAL
```

Sources: [README.md:71-72]()

## Evaluation Implementation

The evaluation system consists of three primary Python scripts that work together to assess model performance.

### Response Generation (pred.py)

The `pred.py` script is responsible for generating text responses from LongWriter models using prompts from both LongBench-Write and LongWrite-Ruler benchmarks. It handles the process of:

1. Loading the benchmark datasets
2. Initializing the LongWriter models
3. Generating responses for each prompt
4. Saving the generated responses for evaluation

Example execution:
```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python pred.py
```

This script supports distributed execution across multiple GPUs for faster response generation.

### Quality Evaluation (eval_quality.py)

The `eval_quality.py` script evaluates the quality of generated responses, producing a quality score (Sq). This script:

1. Loads the generated responses
2. Uses GPT-4o as a judge to evaluate response quality
3. Computes quality metrics based on multiple criteria
4. Produces the final quality score (Sq)

This evaluation requires an OpenAI API key to be configured, as it uses GPT-4o for quality assessment.

### Length Evaluation (eval_length.py)

The `eval_length.py` script assesses the length capabilities of the models, producing a length score (Sl). This script:

1. Loads the generated responses
2. Analyzes the length characteristics of responses
3. Computes length-related metrics
4. Produces the final length score (Sl)

```mermaid
sequenceDiagram
    participant Models as "LongWriter Models"
    participant Pred as "pred.py"
    participant EvalQ as "eval_quality.py"
    participant EvalL as "eval_length.py"
    participant GPT4o as "GPT-4o API"
    participant Results as "Evaluation Results"
    
    Models->>Pred: Initialize models
    Note over Pred: Load benchmark datasets
    Pred->>Pred: Generate responses
    Pred->>EvalQ: Pass generated responses
    Pred->>EvalL: Pass generated responses
    
    EvalQ->>GPT4o: Send responses for quality judgment
    GPT4o->>EvalQ: Return quality assessments
    EvalQ->>EvalQ: Compute quality score (Sq)
    
    EvalL->>EvalL: Analyze response lengths
    EvalL->>EvalL: Compute length score (Sl)
    
    EvalQ->>Results: Report quality metrics
    EvalL->>Results: Report length metrics
    
    Note over Results: Combine scores for final evaluation
```

Sources: [README.md:73-77]()

## Evaluation Metrics

The evaluation framework uses two primary metrics to assess model performance:

### Quality Score (Sq)

The quality score (Sq) measures how well the generated content meets the criteria of good writing, including:

- Coherence and logical flow
- Relevance to the prompt
- Factual accuracy where applicable
- Writing style and readability
- Structure and organization

This score is determined by GPT-4o acting as a judge, evaluating the generated content against these criteria.

### Length Score (Sl)

The length score (Sl) evaluates the model's ability to generate long-form content, focusing on:

- Maximum output length
- Consistency in maintaining quality across long outputs
- The model's ability to generate complete texts without premature truncation

The combination of these two metrics provides a comprehensive assessment of LongWriter models' performance in generating high-quality, long-form content.

## Evaluation Results

The evaluation results presented in the LongWriter paper demonstrate the superior performance of LongWriter models compared to baseline models in generating long-form content.

### LongBench-Write Results

The LongBench-Write evaluation results show that LongWriter models achieve significant improvements in both quality and length metrics compared to baseline models.

![LongBench-Write Results](https://github.com/user-attachments/assets/8dbb6c02-09c4-4319-bd38-f1135457cd25)

Key findings from the LongBench-Write evaluation:
- LongWriter models consistently produce higher quality outputs
- They maintain coherence and relevance even in very long generations
- The models show better performance across diverse writing tasks

### LongWrite-Ruler Results

The LongWrite-Ruler evaluation results demonstrate the impressive maximum length capabilities of LongWriter models.

![LongWrite-Ruler Results](https://github.com/user-attachments/assets/471f6e74-ab2c-4ad7-b73f-9ec8d2c2cde5)

Key findings from the LongWrite-Ruler evaluation:
- LongWriter models can generate content exceeding 10,000 words
- The quality is maintained even at extreme lengths
- The models show robust performance in stress tests

Sources: [README.md:79-82]()

## Running the Evaluation

To evaluate a LongWriter model or compare multiple models, follow these steps:

1. **Generate responses**:
   ```bash
   CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python pred.py
   ```

2. **Evaluate quality** (requires OpenAI API key):
   ```bash
   python eval_quality.py
   ```

3. **Evaluate length**:
   ```bash
   python eval_length.py
   ```

The evaluation scripts will produce outputs that can be used to assess and compare model performance.

Sources: [README.md:73-77]()

## Conclusion

The evaluation framework for LongWriter provides a comprehensive assessment of models' capabilities in generating high-quality, long-form content. By combining quality and length metrics, the framework offers insights into both the writing quality and length capabilities of the models.

The LongBench-Write and LongWrite-Ruler benchmarks provide complementary evaluations, with the former focusing on quality and length in typical writing tasks and the latter stress-testing the maximum length capabilities.

This evaluation system has demonstrated that LongWriter models significantly outperform baseline models in generating high-quality, long-form content, making them valuable tools for applications requiring extended text generation.

---

# Page: Evaluation Benchmarks

# Evaluation Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the evaluation benchmarks used to assess LongWriter models' performance in generating long-form content. It covers two custom benchmarks - LongBench-Write and LongWrite-Ruler - including their design principles, implementation details, and how to run evaluations using these benchmarks. For information on specific evaluation metrics used alongside these benchmarks, see [Evaluation Metrics](#6.2).

## Overview of LongWriter Evaluation Approach

The LongWriter evaluation system is designed to assess two critical aspects of long-form content generation:

1. **Quality of Generated Content**: How well-written, coherent, factual, and engaging the content is
2. **Length Capabilities**: How effectively the model can generate extremely long outputs (10,000+ words)

To comprehensively evaluate these dimensions, two specialized benchmarks have been developed:

```mermaid
flowchart TD
    subgraph "Evaluation Benchmarks"
        LBW["LongBench-Write<br>Focus: Quality & Length"]
        LWR["LongWrite-Ruler<br>Focus: Maximum Length"]
    end

    subgraph "Evaluation Metrics"
        SQ["Quality Score (Sq)<br>Judge: GPT-4o"]
        SL["Length Score (Sl)<br>Automated Measurement"]
    end

    LBW -->|Evaluated with| SQ
    LBW -->|Evaluated with| SL
    LWR -->|Evaluated with| SL

    subgraph "Target Capabilities"
        QUAL["Content Quality<br>Coherence, Structure,<br>Factuality, Engagement"]
        LEN["Length Generation<br>10,000+ word capability"]
    end

    SQ -->|Measures| QUAL
    SL -->|Measures| LEN
```

Sources: README.md:71-77

## Evaluation System Architecture

The LongWriter evaluation system follows a structured pipeline that generates, processes, and scores model outputs:

```mermaid
sequenceDiagram
    participant Model as "LongWriter Models"
    participant Pred as "pred.py"
    participant Benchmarks as "Evaluation Benchmarks"
    participant QualEval as "eval_quality.py"
    participant LenEval as "eval_length.py"
    participant Judge as "GPT-4o Judge"
    participant Results as "Evaluation Results"
    
    Benchmarks ->> Pred: Supply test prompts
    Model ->> Pred: Generate responses
    Pred ->> QualEval: Pass model responses
    Pred ->> LenEval: Pass model responses
    Judge ->> QualEval: Provide quality judgments
    QualEval ->> Results: Quality Score (Sq)
    LenEval ->> Results: Length Score (Sl)
```

Sources: README.md:72-77

## LongBench-Write Benchmark

LongBench-Write is the primary benchmark for evaluating the quality and length capabilities of long-form content generation. It focuses on assessing how well models can produce high-quality, coherent text while maintaining length.

### Design and Purpose

LongBench-Write is designed to:

1. Evaluate output quality across diverse writing tasks
2. Measure output length in real-world writing scenarios
3. Test coherence and structure in long-form content
4. Assess how well models maintain quality at scale

The benchmark consists of various writing prompts that require generating substantial content, similar to real-world writing tasks such as articles, guides, stories, and reports.

### Benchmark Structure

LongBench-Write is organized into different categories of writing tasks, with each prompt designed to elicit a specific type of long-form content:

| Category | Description | Typical Length | Example Prompts |
|----------|-------------|----------------|-----------------|
| Creative Writing | Fiction, stories, narratives | 3,000-10,000+ words | "Write a romantic comedy about..." |
| Informational Content | Guides, tutorials, explanations | 5,000-10,000+ words | "Create a comprehensive guide about..." |
| Persuasive Writing | Arguments, analyses, opinions | 3,000-8,000+ words | "Analyze the pros and cons of..." |
| Professional Writing | Reports, proposals, documentation | 4,000-9,000+ words | "Write a business proposal for..." |

### Evaluation Metrics on LongBench-Write

Performance on LongBench-Write is evaluated using two primary metrics:

1. **Quality Score (Sq)**: Assessed by GPT-4o as a judge, evaluating coherence, structure, factuality, and engagement
2. **Length Score (Sl)**: Automated measurement of output length and how it matches expectations

These metrics are combined to provide a comprehensive assessment of a model's long-form content generation capabilities.

Sources: README.md:72-77, README.md:79-80

## LongWrite-Ruler Benchmark

LongWrite-Ruler is a specialized benchmark designed specifically as a lightweight stress test of a model's maximum output length capability. Unlike LongBench-Write, which balances quality and length assessment, LongWrite-Ruler focuses exclusively on testing how far models can extend their generation.

### Design and Purpose

LongWrite-Ruler is designed to:

1. Test the absolute maximum length a model can generate
2. Identify where models begin to degrade or stop generating
3. Provide a standardized measure of length capability
4. Serve as a lightweight test that can be quickly run

### Benchmark Structure

LongWrite-Ruler uses a limited set of simple prompts that explicitly request extremely long outputs:

| Prompt Type | Description | Target Length |
|-------------|-------------|---------------|
| Direct Length Request | "Write a 20,000-word essay about..." | 15,000-25,000 words |
| Continuation Tasks | "Continue this story for as long as possible..." | Unlimited |
| Structured Length Tasks | "Write a 50-chapter book outline..." | Based on structure |

### Evaluation Focus

LongWrite-Ruler primarily evaluates:

1. **Maximum Token Generation**: How many tokens a model can generate before stopping
2. **Coherence at Length**: Whether the model maintains basic coherence throughout
3. **Degradation Points**: At what length the model begins to degrade, repeat, or lose structure

Unlike LongBench-Write, LongWrite-Ruler does not heavily weigh quality factors beyond basic coherence, as its primary purpose is to stress-test length capabilities.

Sources: README.md:72-77, README.md:81-82

## Evaluation Process

The evaluation process for LongWriter models follows a standardized workflow to ensure consistent and reliable results.

### Running Evaluations

To evaluate LongWriter models using these benchmarks, the following process is used:

1. **Generate Model Responses**:
   ```bash
   CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python pred.py
   ```
   This script runs the model on the benchmark prompts and saves the responses for evaluation.

2. **Evaluate Quality**:
   ```bash
   python eval_quality.py
   ```
   This script uses GPT-4o as a judge to evaluate the quality of the generated responses, producing a quality score (Sq).

3. **Evaluate Length**:
   ```bash
   python eval_length.py
   ```
   This script measures the length of the generated responses and calculates a length score (Sl).

### Detailed Evaluation Architecture

```mermaid
flowchart TD
    A["LongWriter Models"] --> B["pred.py<br>Generate Responses"]
    
    C["LongBench-Write<br>Quality & Length Benchmark"] --> B
    D["LongWrite-Ruler<br>Maximum Length Test"] --> B
    
    B --> E["eval_quality.py<br>Content Quality Assessment"]
    B --> F["eval_length.py<br>Length Measurement"]
    
    G["GPT-4o<br>Quality Judge"] --> E
    
    E -->|"Quality Score (Sq)"| H["Evaluation Results"]
    F -->|"Length Score (Sl)"| H
```

The evaluation system uses GPT-4o as an external judge for quality assessment, requiring an OpenAI API key configured in the evaluation scripts.

Sources: README.md:73-77

## Quality Assessment with GPT-4o

The quality assessment component of the evaluation system uses GPT-4o as a judge to evaluate various aspects of the generated content.

### Quality Criteria

GPT-4o evaluates the generated content based on several criteria:

| Criteria | Description | Weight |
|----------|-------------|--------|
| Coherence | Logical flow and consistency throughout the text | High |
| Structure | Organization, paragraphing, and sectioning | Medium-High |
| Factuality | Accuracy of information (for factual content) | High |
| Engagement | Writing style, interest level, and readability | Medium |
| Relevance | How well the content addresses the prompt | High |
| Completeness | Whether all aspects of the prompt are addressed | Medium-High |

### Configuration for Quality Assessment

When running quality evaluations, ensure that your OpenAI API key is properly configured in the evaluation script:

```python
# Configuration in eval_quality.py
openai.api_key = "YOUR_OPENAI_API_KEY"
```

Sources: README.md:77

## Evaluation Results

The README provides evaluation results for both benchmarks, showcasing the performance of LongWriter models compared to other systems.

### LongBench-Write Results

The LongBench-Write results demonstrate that LongWriter models achieve superior performance in both quality and length compared to baseline models, particularly the LongWriter-glm4-9b model which shows significant improvements.

### LongWrite-Ruler Results

The LongWrite-Ruler results show that LongWriter models have dramatically improved maximum generation length capabilities, with models capable of generating 10,000+ words consistently.

Sources: README.md:79-82

## Running Your Own Evaluations

To run evaluations on your own models or with custom prompts, you'll need to follow these steps:

1. Ensure you have the necessary dependencies installed.
2. Configure your model path in the evaluation scripts.
3. Prepare your benchmark prompts (or use the provided benchmarks).
4. Run the evaluation pipeline:
   - Generate model responses with `pred.py`
   - Evaluate quality with `eval_quality.py` (requires OpenAI API key)
   - Evaluate length with `eval_length.py`
   - Analyze the results

The evaluation code is available in the `evaluation/` directory of the LongWriter repository.

Sources: README.md:72-77

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the evaluation metrics used to assess the performance of LongWriter models. It focuses specifically on the quality and length metrics implemented in the evaluation system. For information about the evaluation benchmarks themselves, see [Evaluation Benchmarks](#6.1).

## Overview of Metrics

LongWriter models are evaluated using two primary metrics:

1. **Quality Score (S_q)**: Measures the quality of the generated content
2. **Length Score (S_l)**: Measures the model's ability to generate long-form content

These metrics are designed to comprehensively assess the models' performance in generating high-quality, lengthy outputs - the core capability of LongWriter models.

Sources: [README.md:76-77]()

## Evaluation Framework

The evaluation metrics are applied within a structured framework that processes model outputs through multiple stages:

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        A["LongWriter Models"] --> B["pred.py<br>Generate Responses"]
        B --> C["eval_quality.py"]
        B --> D["eval_length.py"]
        E["GPT-4o Judge"] --> C
        C -->|"Quality Score (Sq)"| F["Evaluation Results"]
        D -->|"Length Score (Sl)"| F
    end
```

The evaluation process uses dedicated scripts to generate and assess model outputs, with each script focusing on a specific dimension of performance.

Sources: [README.md:73-77]()

## Quality Score (S_q)

The Quality Score (S_q) measures the quality of the text generated by LongWriter models. This metric focuses on attributes such as coherence, relevance, informativeness, and overall writing quality.

### Calculation Method

The Quality Score is determined through a judge-based evaluation approach:

```mermaid
flowchart LR
    A["Model Response"] --> B["eval_quality.py"]
    C["Evaluation Prompt"] --> B
    D["GPT-4o API"] --> B
    B --> E["Quality Score (Sq)"]
    
    subgraph "Quality Evaluation Process"
        B
    end
```

The evaluation relies on GPT-4o as a quality judge to assess responses based on predefined evaluation criteria. The score represents how well the model's output meets these quality standards.

### Implementation Details

The quality evaluation is implemented in `eval_quality.py`, which:
1. Takes generated responses as input
2. Formulates evaluation prompts with quality assessment criteria
3. Sends these prompts to GPT-4o for analysis
4. Processes and aggregates GPT-4o's judgments into a final quality score

This approach allows for a comprehensive assessment of output quality that aligns with human judgments.

Sources: [README.md:77]()

## Length Score (S_l)

The Length Score (S_l) quantifies the model's ability to generate lengthy, coherent content. This metric is particularly important for LongWriter models, which are designed to generate outputs exceeding 10,000 words.

### Calculation Method

The Length Score is calculated through the analysis of model output length characteristics:

```mermaid
flowchart LR
    A["Model Response"] --> B["eval_length.py"]
    B --> C["Token Count Analysis"]
    B --> D["Maximum Length Assessment"]
    C --> E["Output Length Statistics"]
    D --> F["Length Capability Metrics"]
    E --> G["Length Score (Sl)"]
    F --> G
    
    subgraph "Length Evaluation Process"
        B
        C
        D
        E
        F
    end
```

The evaluation measures both the typical and maximum output lengths a model can generate without significant quality degradation.

### Implementation Details

The length evaluation is implemented in `eval_length.py`, which:
1. Analyzes the token count of generated responses
2. Assesses the model's ability to maintain coherence at different output lengths
3. Calculates statistics on output length capabilities
4. Compiles these measurements into the final Length Score (S_l)

The script specifically focuses on the model's performance on the LongWrite-Ruler benchmark, which is designed as a stress test for maximum output length.

Sources: [README.md:77]()

## Evaluation Process

The complete evaluation process combines both metrics to provide a comprehensive assessment of LongWriter models:

```mermaid
sequenceDiagram
    participant Model as "LongWriter Model"
    participant Pred as "pred.py"
    participant Benchmark as "Evaluation Benchmarks"
    participant EvalQ as "eval_quality.py"
    participant EvalL as "eval_length.py"
    participant GPT4o as "GPT-4o API"
    participant Results as "Evaluation Results"
    
    Benchmark->>Pred: Provide evaluation prompts
    Pred->>Model: Send prompts for generation
    Model->>Pred: Return generated responses
    
    Pred->>EvalQ: Pass responses for quality evaluation
    Pred->>EvalL: Pass responses for length evaluation
    
    EvalQ->>GPT4o: Request quality judgment
    GPT4o->>EvalQ: Return quality assessments
    
    EvalQ->>Results: Report Quality Score (Sq)
    EvalL->>Results: Report Length Score (Sl)
    
    Note over Results: Combined evaluation results provide comprehensive assessment
```

To run the evaluation:

1. First, generate model responses using:
   ```bash
   CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python pred.py
   ```

2. Then evaluate quality and length:
   ```bash
   python eval_quality.py
   python eval_length.py
   ```

Sources: [README.md:73-77]()

## Practical Interpretation of Metrics

When interpreting evaluation results:

| Metric | Meaning | Range | Ideal Score |
|--------|---------|-------|------------|
| Quality Score (S_q) | Measures coherence, relevance, and overall writing quality | Variable (depends on implementation) | Higher is better |
| Length Score (S_l) | Measures ability to generate long-form content | Variable (depends on implementation) | Higher is better |

The combined evaluation of both metrics provides a holistic view of a model's performance in generating high-quality, long-form content.

## Example Evaluation Results

The LongWriter paper presents evaluation results for various models, demonstrating the effectiveness of the evaluation metrics in distinguishing model capabilities:

| Model | Quality Score (S_q) | Length Score (S_l) |
|-------|---------------------|-------------------|
| Base models | Lower | Lower |
| LongWriter models | Higher | Higher |

These results showcase how the evaluation metrics effectively capture improvements in both quality and length generation capabilities.

Sources: [README.md:79-82]()

## Relationship to Benchmarks

The evaluation metrics are applied to two main benchmarks:

1. **LongBench-Write**: A comprehensive benchmark assessing both quality and length
2. **LongWrite-Ruler**: A specialized benchmark focused on maximum output length capabilities

The combination of these benchmarks with the quality and length metrics provides a thorough evaluation framework for assessing long-form text generation capabilities.

Sources: [README.md:72-73]()