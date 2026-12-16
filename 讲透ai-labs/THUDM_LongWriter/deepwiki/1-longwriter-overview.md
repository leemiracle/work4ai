<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongWriter · page 1 LongWriter Overview · fetched 2026-11-19 -->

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

