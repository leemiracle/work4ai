# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of LongBench v2, a benchmark designed to assess the ability of Large Language Models (LLMs) to handle long-context problems requiring deep understanding and reasoning across realistic multitasks. LongBench v2 is an evolution of the original LongBench framework, with significantly increased context lengths and task complexity.

For detailed information about the benchmark structure and task categories, see [Benchmark Structure](#2). For installation and setup instructions, see [Getting Started](#3).

Sources: [README.md:1-29]()

## What is LongBench v2?

LongBench v2 is a comprehensive evaluation framework that contains 503 challenging multiple-choice questions across six major task categories. It is designed to test LLMs on realistic long-context scenarios with the following key characteristics:

- **Length**: Context lengths range from 8,000 to 2,000,000 words, with most contexts under 128,000 words
- **Difficulty**: Problems are challenging enough that even human experts using search tools within documents achieve only 53.7% accuracy under time constraints
- **Coverage**: Includes diverse real-world tasks from various domains
- **Reliability**: Uses a standardized multiple-choice question format for consistent evaluation

The benchmark is intended to provide a reliable evaluation standard for the development of future superhuman long-context AI systems, with particular emphasis on reasoning ability and inference-time compute scaling.

Sources: [README.md:12-16]()

## Core System Architecture

The following diagram illustrates the high-level architecture of the LongBench v2 evaluation framework:

```mermaid
flowchart TD
    A["Hugging Face Dataset Library"] -->|"load_dataset('THUDM/LongBench-v2')"| B["LongBench v2 Dataset"]
    
    C["LLM Model"] -->|"vllm serve command"| D["vLLM Server"]
    
    B --> E["pred.py"]
    D -->|"OpenAI-compatible API"| E
    
    E -->|"--rag N option"| F["retrieve.py"]
    F -->|"top-N retrieved contexts"| E
    
    E -->|"generates predictions"| G["Model Predictions"]
    G --> H["result.py"]
    H -->|"processes results"| I["Evaluation Results"]
    
    K["Configuration Files"] --> E
    K --> D
```

**Key Components:**
- **Dataset**: Loaded via Hugging Face's dataset library
- **Model Server**: Deployed with vLLM for efficient inference
- **Prediction System**: Managed by `pred.py`, supporting various evaluation modes
- **Retrieval System**: Optional component through `retrieve.py` for RAG evaluation
- **Results Processor**: Analyzes and exports evaluation results

Sources: [README.md:32-40](), [README.md:64-89]()

## Data Format

All data in LongBench v2 follows a standardized format designed for multiple-choice question evaluation:

```mermaid
classDiagram
    class LongBenchDataPoint {
        _id: string
        domain: string
        sub_domain: string
        difficulty: "easy" | "hard"
        length: "short" | "medium" | "long"
        question: string
        choice_A: string
        choice_B: string
        choice_C: string
        choice_D: string
        answer: "A" | "B" | "C" | "D"
        context: string
    }
```

This consistent structure enables uniform evaluation across diverse task categories while providing important metadata about each question's domain, difficulty, and length classification.

Sources: [README.md:41-57]()

## Task Categories and Context Lengths

LongBench v2 encompasses six major task categories, with contexts ranging from short (8K words) to extremely long (2M words):

| Task Category | Description | Context Range |
|---------------|-------------|--------------|
| Single-document QA | Questions requiring understanding of a single long document | 8K-128K words |
| Multi-document QA | Questions spanning multiple documents | 8K-128K words |
| Long in-context learning | Tasks requiring pattern recognition from examples | 8K-128K words |
| Long-dialogue history understanding | Comprehension of extended conversations | 8K-128K words |
| Code repo understanding | Analysis of code repositories | 8K-2M words |
| Long structured data understanding | Processing structured information | 8K-128K words |

The distribution of context lengths ensures comprehensive evaluation across different scales of long-context understanding.

Sources: [README.md:12-14](), [README.md:17-24]()

## Evaluation Workflow

The LongBench v2 evaluation process follows a standardized workflow:

```mermaid
sequenceDiagram
    participant User
    participant DataLoader as "HF Dataset Loader"
    participant ModelServer as "vLLM Server"
    participant Predictor as "pred.py"
    participant Retriever as "retrieve.py (optional)"
    participant Evaluator as "result.py"
    
    User->>DataLoader: Load LongBench-v2 dataset
    DataLoader-->>User: Return dataset
    
    User->>ModelServer: Deploy model via vLLM
    Note over ModelServer: Model running at localhost:8000
    
    User->>Predictor: Run prediction with model name
    
    alt RAG Evaluation Mode
        Predictor->>Retriever: Get top-N contexts
        Retriever-->>Predictor: Return retrieved contexts
    end
    
    Predictor->>ModelServer: Send prompts with context
    ModelServer-->>Predictor: Return model predictions
    
    Predictor-->>User: Save raw predictions
    
    User->>Evaluator: Process results
    Evaluator-->>User: Return evaluation metrics
```

This workflow consists of three main steps:
1. **Model Deployment**: Using vLLM to serve the model with an OpenAI-compatible API
2. **Model Inference**: Running predictions with various evaluation settings
3. **Results Analysis**: Processing and exporting the evaluation results

Sources: [README.md:64-89]()

## Evaluation Settings

LongBench v2 supports multiple evaluation settings to comprehensively assess different aspects of model capabilities:

| Evaluation Mode | Command Flag | Description |
|-----------------|-------------|-------------|
| Standard | (default) | Direct evaluation with full context |
| Chain-of-Thought | `--cot` | Prompts model to show reasoning before answering |
| No-Context | `--no_context` | Tests model without providing long context (pure memorization) |
| RAG | `--rag N` | Uses top-N retrieved contexts for retrieval-augmented generation |

These evaluation modes allow for a more nuanced understanding of model performance across different aspects of long-context understanding.

Sources: [README.md:81-85]()

## Getting Started

To use LongBench v2, you can load the dataset through Hugging Face:

```python
from datasets import load_dataset
dataset = load_dataset('THUDM/LongBench-v2', split='train')
```

For model evaluation, follow these steps:

1. **Deploy Model with vLLM**:
   ```bash
   vllm serve MODEL_PATH --api-key token-abc123 --tensor-parallel-size 4 --gpu-memory-utilization 0.95 --max_model_len MAX_LEN --trust-remote-code
   ```

2. **Run Model Inference**:
   ```bash
   python pred.py --model MODEL_NAME [--cot] [--no_context] [--rag N]
   ```

3. **Export Results**:
   ```bash
   python result.py
   ```

For more detailed instructions on setup and configuration, see [Getting Started](#3) and [Core Components](#4).

Sources: [README.md:32-40](), [README.md:64-89]()

## License and Citation

LongBench v2 is released under the MIT License. When using this benchmark in research, please cite the appropriate papers as detailed in the repository.

Sources: [LICENSE:1-21](), [README.md:91-111]()

---

# Page: Benchmark Structure

# Benchmark Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the organization, task categories, and data format of the LongBench v2 benchmark. It explains how the benchmark is structured to evaluate the long-context understanding and reasoning capabilities of Large Language Models (LLMs). For information on how to use the benchmark for evaluation, see [Getting Started](#3).

## Overview

LongBench v2 is a comprehensive benchmark designed to assess LLMs' abilities to handle long-context problems requiring deep understanding and reasoning across real-world multitasks. The benchmark consists of 503 challenging multiple-choice questions with contexts ranging from 8,000 to 2,000,000 words.

```mermaid
mindmap
  root(("LongBench v2"))
    Key Features
      "Context range: 8K-2M words"
      "503 multiple-choice questions"
      "Human experts achieve only 53.7% accuracy"
      "Six task categories"
      "Standardized evaluation format"
    Design Goals
      "Deep understanding assessment"
      "Realistic long-context reasoning"
      "Reliable evaluation metrics"
      "Coverage of diverse use cases"
```

Sources: [README.md:12-14]()

## Task Categories

LongBench v2 encompasses six major task categories that cover a wide range of long-context understanding challenges:

| Category | Description | Key Characteristics |
|----------|-------------|---------------------|
| Single-document QA | Questions that require understanding of a single long document | Deep comprehension, information retrieval, factual reasoning |
| Multi-document QA | Questions that require synthesizing information across multiple documents | Cross-document reasoning, information integration |
| Long in-context learning | Tasks that require learning from examples within the context | Pattern recognition, adaptation to in-context examples |
| Long-dialogue history understanding | Understanding and reasoning over extended conversation histories | Dialogue coherence, contextual reference resolution |
| Code repo understanding | Comprehension of large code repositories | Code structure understanding, functionality analysis |
| Long structured data understanding | Analysis of structured data like tables, lists, or databases | Structure interpretation, data relationship comprehension |

```mermaid
graph TD
    A["LongBench v2 Categories"] --> B["Single-document QA"]
    A --> C["Multi-document QA"]
    A --> D["Long in-context learning"]
    A --> E["Long-dialogue history understanding"]
    A --> F["Code repo understanding"]
    A --> G["Long structured data understanding"]
    
    B --> B1["Deep single-document comprehension"]
    C --> C1["Cross-document reasoning"]
    D --> D1["Pattern recognition from examples"]
    E --> E1["Extended conversation understanding"]
    F --> F1["Code repository comprehension"]
    G --> G1["Structured data analysis"]
```

Sources: [README.md:14]()

## Data Organization

### Context Length Distribution

The benchmark is organized into three primary context length categories, allowing for evaluation across varying levels of context length requirements.

| Context Length Category | Word Count Range | Description |
|-------------------------|------------------|-------------|
| Short | 8K-32K words | Texts that fit within standard context windows of most LLMs |
| Medium | 32K-128K words | Extended contexts requiring specialized model capabilities |
| Long | 128K-2M words | Extremely long contexts pushing the boundaries of current models |

The majority of the dataset falls under 128K words, representing realistic use cases while still including extremely long contexts to test the limits of advanced models.

```mermaid
graph LR
    A["Context Length Categories"] --> B["Short (8K-32K words)"]
    A --> C["Medium (32K-128K words)"]
    A --> D["Long (128K-2M words)"]
    
    B --> B1["Standard context window range"]
    C --> C1["Extended context capabilities"]
    D --> D1["Boundary-pushing contexts"]
```

Sources: [README.md:12](), [README.md:19-20]()

### Difficulty Levels

LongBench v2 is specifically designed to be challenging, with two difficulty levels:

| Difficulty | Description |
|------------|-------------|
| Easy | Questions requiring straightforward information retrieval or understanding |
| Hard | Questions requiring deep reasoning, synthesis of multiple information pieces, or complex analysis |

The benchmark is intentionally challenging, with human experts achieving only 53.7% accuracy under a 15-minute time constraint, highlighting its value in evaluating advanced reasoning capabilities.

Sources: [README.md:14]()

## Data Format

All data in LongBench v2 follows a standardized format to ensure consistency across evaluation. Each entry is structured as a JSON object with the following fields:

```
{
    "_id": "Unique identifier for each piece of data",
    "domain": "The primary domain category of the data",
    "sub_domain": "The specific sub-domain category within the domain",
    "difficulty": "The difficulty level of the task, either 'easy' or 'hard'",
    "length": "The length category of the task, which can be 'short', 'medium', or 'long'",
    "question": "The input/command for the task",
    "choice_A": "Option A", "choice_B": "Option B", "choice_C": "Option C", "choice_D": "Option D",
    "answer": "The groundtruth answer, denoted as A, B, C, or D",
    "context": "The long context required for the task"
}
```

```mermaid
classDiagram
    class BenchmarkEntry {
        String _id
        String domain
        String sub_domain
        String difficulty
        String length
        String question
        String choice_A
        String choice_B
        String choice_C
        String choice_D
        String answer
        String context
    }
```

The multiple-choice format provides a reliable evaluation framework and enables consistent assessment across different models and task types.

Sources: [README.md:42-56]()

## Data Loading and Access

The LongBench v2 dataset is hosted on Hugging Face and can be loaded using the Hugging Face datasets library:

```python
from datasets import load_dataset
dataset = load_dataset('THUDM/LongBench-v2', split='train')
```

The dataset can also be downloaded directly from the Hugging Face repository for manual loading.

```mermaid
flowchart LR
    A["Dataset Access Methods"] --> B["Hugging Face datasets API"]
    A --> C["Direct download from HF repository"]
    
    B --> D["dataset = load_dataset('THUDM/LongBench-v2', split='train')"]
    C --> E["https://huggingface.co/datasets/THUDM/LongBench-v2"]
```

Sources: [README.md:34-38]()

## Benchmark Composition and Distribution

The benchmark's 503 questions are distributed across the six task categories, with varying levels of difficulty and context lengths. This distribution ensures comprehensive evaluation of long-context understanding capabilities across different domains and complexity levels.

```mermaid
graph TD
    A["LongBench v2 Composition"] --> B["Task Categories"]
    A --> C["Context Lengths"]
    A --> D["Difficulty Levels"]
    
    B --> B1["Single-document QA"]
    B --> B2["Multi-document QA"]
    B --> B3["Long in-context learning"]
    B --> B4["Long-dialogue history"]
    B --> B5["Code repo understanding"]
    B --> B6["Structured data understanding"]
    
    C --> C1["Short (8K-32K words)"]
    C --> C2["Medium (32K-128K words)"]
    C --> C3["Long (128K-2M words)"]
    
    D --> D1["Easy"]
    D --> D2["Hard"]
```

The benchmark was developed in collaboration with nearly 100 highly educated individuals from diverse professional backgrounds, ensuring breadth and practicality across various domains. Both automated and manual review processes were employed to maintain high quality and appropriate difficulty.

Sources: [README.md:14]()

## Relation to Original LongBench

LongBench v2 builds upon the original LongBench (v1), with significant improvements in length, difficulty, and coverage. The original LongBench files are maintained in the repository under the `LongBench/` directory for historical reference. For information about the original LongBench, see [Legacy Information](#7).

Sources: [README.md:10]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/model2maxlen.json](config/model2maxlen.json)
- [config/model2path.json](config/model2path.json)

</details>



This guide provides step-by-step instructions for setting up and running evaluations with LongBench v2, a benchmark designed for assessing long-context understanding in Large Language Models (LLMs). For details about the benchmark structure and task categories, see [Benchmark Structure](#2). For advanced usage options, refer to [Advanced Usage](#5).

## Prerequisites

Before getting started with LongBench v2, ensure you have:

- Python 3.8 or higher installed
- Sufficient GPU resources (recommended: at least one GPU with 24GB+ VRAM)
- Git (for repository cloning)
- Basic familiarity with running Python scripts and command-line operations

## Installation

1. Clone the LongBench repository:
   ```bash
   git clone https://github.com/THUDM/LongBench.git
   cd LongBench
   ```

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

Sources: [README.md:60-60]()

## System Components

The LongBench v2 evaluation system consists of several key components that work together to assess model performance on long-context tasks.

### LongBench v2 Evaluation Pipeline

```mermaid
flowchart TD
    A["DatasetLoader"] -->|"load_dataset('THUDM/LongBench-v2')"| B["LongBench v2 Dataset"]
    
    B --> C["pred.py"]
    
    D["vLLM Server\n(vllm serve MODEL_PATH)"] --> C
    
    subgraph "ConfigFiles"
        E["config/model2path.json"]
        F["config/model2maxlen.json"]
    end
    
    E --> C
    F --> C
    
    C --> G["ModelPredictions\n(pred_results/MODEL_NAME_pred.json)"]
    
    G --> H["result.py"]
    
    H --> I["EvaluationResults\n(results/results.json)"]
```

Sources: [README.md:32-89](), [config/model2path.json:1-13](), [config/model2maxlen.json:1-18]()

## Dataset Setup

LongBench v2 data is available through the Hugging Face datasets library. You can load it using the following Python code:

```python
from datasets import load_dataset
dataset = load_dataset('THUDM/LongBench-v2', split='train')
```

Alternatively, you can download the file directly from the Hugging Face repository and load it locally.

Sources: [README.md:34-39]()

### Data Format

All data in LongBench v2 follows a standardized multiple-choice question format:

```json
{
    "_id": "Unique identifier for each piece of data",
    "domain": "The primary domain category of the data",
    "sub_domain": "The specific sub-domain category within the domain",
    "difficulty": "The difficulty level of the task ('easy' or 'hard')",
    "length": "The length category ('short', 'medium', or 'long')",
    "question": "The input/command for the task",
    "choice_A": "Option A", "choice_B": "Option B", 
    "choice_C": "Option C", "choice_D": "Option D",
    "answer": "The groundtruth answer (A, B, C, or D)",
    "context": "The long context required for the task"
}
```

Sources: [README.md:41-57]()

## Model Configuration

Before running evaluations, you need to configure your model in two configuration files:

1. `config/model2path.json`: Maps model names to their paths (typically Hugging Face model IDs)
2. `config/model2maxlen.json`: Specifies the maximum context length for each model

### Example Configuration

The repository includes configurations for several popular models:

| Model Name | Path | Max Context Length |
|------------|------|-------------------|
| GLM-4-9B-Chat | THUDM/glm-4-9b-chat | 120000 |
| Llama-3.1-8B-Instruct | meta-llama/Llama-3.1-8B-Instruct | 120000 |
| Qwen2.5-72B-Instruct | Qwen/Qwen2.5-72B-Instruct | 120000 |
| claude-3.5-sonnet-20241022 | - | 200000 |

To add your own model, simply add entries to both configuration files following the same format.

Sources: [config/model2path.json:1-13](), [config/model2maxlen.json:1-18]()

## Evaluation Workflow

The LongBench v2 evaluation process consists of three main steps:

```mermaid
sequenceDiagram
    participant User
    participant vLLM as "vLLM Server"
    participant Pred as "pred.py"
    participant Result as "result.py"
    
    User->>vLLM: Deploy model with context window settings
    Note over vLLM: Running at http://127.0.0.1:8000/v1
    
    User->>Pred: Run inference with model name
    Pred->>vLLM: Send prompts with questions
    vLLM-->>Pred: Return model predictions
    Pred-->>User: Save raw predictions
    
    User->>Result: Process results
    Result-->>User: Return final evaluation metrics
```

Sources: [README.md:64-89]()

### Step 1: Deploy the Model with vLLM

First, deploy your model using [vLLM](https://docs.vllm.ai/en/latest/serving/openai_compatible_server.html) with the appropriate parameters:

```bash
vllm serve MODEL_PATH --api-key token-abc123 --tensor-parallel-size 4 --gpu-memory-utilization 0.95 --max_model_len MODEL_CONTEXT_LENGTH --trust-remote-code
```

For example, to deploy GLM-4-9B-Chat:

```bash
vllm serve THUDM/glm-4-9b-chat --api-key token-abc123 --tensor-parallel-size 4 --gpu-memory-utilization 0.95 --max_model_len 131072 --trust-remote-code
```

Key parameters:
- `--tensor-parallel-size`: Number of tensor parallelism slices (use higher values for larger models)
- `--gpu-memory-utilization`: Controls GPU memory usage (0.0-1.0)
- `--max_model_len`: Maximum context length the model can handle

Sources: [README.md:64-75]()

### Step 2: Run Model Inference

Once your model is deployed, modify the `URL` and `API_KEY` variables in `pred.py` to match your serving instance. Then run inference using:

```bash
python pred.py --model MODEL_NAME
```

Example:
```bash
python pred.py --model GLM-4-9B-Chat
```

Sources: [README.md:76-86]()

### Step 3: Export Results

After running inference, export the evaluation results:

```bash
python result.py
```

This will process the raw predictions and generate final evaluation metrics.

Sources: [README.md:87-89]()

## Advanced Options

When running the prediction script, you can use several options to evaluate different aspects of model performance:

```mermaid
flowchart TD
    A["pred.py"] --> B{"Evaluation Mode"}
    
    B -->|"--model MODEL_NAME"| C["Standard Evaluation"]
    B -->|"--model MODEL_NAME --cot"| D["Chain-of-Thought"]
    B -->|"--model MODEL_NAME --no_context"| E["No Context (Memorization)"]
    B -->|"--model MODEL_NAME --rag N"| F["RAG with N contexts"]
    
    C --> G["result.py"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Metrics"]
```

- `--cot`: Enable evaluation under the Chain-of-Thought (CoT) setting. For more details, see [Chain-of-Thought Evaluation](#5.2).
- `--no_context`: Test model performance without providing the long context (testing pure memorization). For more details, see [No-Context Evaluation](#5.3).
- `--rag N`: Use top-N retrieved contexts during RAG evaluation (set to 0 by default to disable RAG). For more details, see [RAG Evaluation](#5.1).

Sources: [README.md:83-86]()

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Out of memory errors | Reduce `--gpu-memory-utilization` or increase `--tensor-parallel-size` |
| Model loading failures | Verify the model path in `config/model2path.json` |
| vLLM installation issues | Follow the [official vLLM installation guide](https://docs.vllm.ai/en/latest/getting_started/installation.html) |
| Unexpected evaluation results | Check if the model's context length in `config/model2maxlen.json` matches its actual capability |
| Slow evaluation | For very large models (70B+), increase tensor parallelism to utilize more GPUs |

For more specific details about the core components, refer to [Core Components](#4).

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pred.py](pred.py)

</details>



This page provides an overview of the main system components in LongBench v2 and explains how they interact with each other. It covers the high-level architecture, key components, configuration mechanisms, and data flow within the evaluation framework. For detailed information about specific components, see [Prediction System (pred.py)](#4.1), [Model Configuration](#4.2), and [vLLM Integration](#4.3).

## System Architecture Overview

LongBench v2 is designed as a modular evaluation framework for assessing long-context capabilities in large language models. The system consists of several interconnected components that work together to load datasets, serve models, run predictions, and process results.

```mermaid
flowchart TD
    A["Hugging Face Datasets"] -->|"load_dataset()"| B["LongBench v2 Dataset"]
    
    C["LLM Model"] -->|"Deploy with"| D["vLLM Server"]
    
    B --> E["pred.py"]
    D -->|"OpenAI-compatible API"| E
    
    E -->|"Optional"| F["retrieve.py"]
    F -->|"Retrieved contexts"| E
    
    E -->|"Generates predictions"| G["Model Predictions"]
    G --> H["result.py"]
    H -->|"Processes"| I["Evaluation Results"]
    
    J["Configuration Files"] -->|"Load model paths\nand context lengths"| E
    
    subgraph "Config Files"
        K["model2path.json"]
        L["model2maxlen.json"]
    end
    
    J --- K
    J --- L
```

**System Architecture: Main Components and Data Flow**

Sources: [README.md:30-90](), [pred.py:1-20]()

## Key Components

### Dataset Loading System

The dataset loading system retrieves the LongBench v2 benchmark data, which contains multiple-choice questions with long contexts ranging from 8k to 2M words across six task categories.

```python
from datasets import load_dataset
dataset = load_dataset('THUDM/LongBench-v2', split='train')
```

The dataset follows a standardized format with fields including question, choices (A-D), answer, context, and metadata (domain, difficulty, length).

Sources: [README.md:33-38](), [pred.py:127-128]()

### Model Serving System (vLLM)

LongBench v2 uses vLLM to deploy and serve language models with an OpenAI-compatible API interface. vLLM optimizes inference for large language models and allows setting parameters like tensor parallelism and context window size.

```mermaid
flowchart LR
    A["Model Path\n(e.g., THUDM/glm-4-9b-chat)"] --> B["vLLM Server"]
    B -->|"OpenAI-compatible API"| C["http://127.0.0.1:8000/v1"]
    
    subgraph "vLLM Parameters"
        D["--tensor-parallel-size"]
        E["--gpu-memory-utilization"]
        F["--max_model_len"]
    end
    
    D --> B
    E --> B
    F --> B
```

**Model Serving with vLLM**

Sources: [README.md:64-75](), [pred.py:75-79]()

### Prediction System (pred.py)

The prediction system (`pred.py`) is the core component that handles the entire evaluation process. It:
1. Loads the dataset and configuration
2. Constructs prompts based on evaluation mode
3. Queries the model through the vLLM server
4. Extracts answers and calculates accuracy

```mermaid
flowchart TD
    A["pred.py"] --> B{"Prompting Strategy"}
    
    B -->|"Standard"| C["template_0shot"]
    B -->|"Chain-of-Thought"| D["template_0shot_cot"]
    B -->|"No Context"| E["template_no_context"]
    B -->|"RAG"| F["template_rag"]
    
    C --> G["query_llm()"]
    D --> G
    E --> G
    F --> G
    
    G --> H["extract_answer()"]
    H --> I["Save Results"]
    
    J["Config Files"] --> K["model2path.json"]
    J --> L["model2maxlen.json"]
    
    K --> G
    L --> G
```

**Prediction System Components**

Sources: [pred.py:13-56](), [pred.py:70-114]()

### Result Processing System (result.py)

The result processing system analyzes the prediction outputs and calculates evaluation metrics. While not shown in the provided code snippets, this component is referenced in the README as the final step in the evaluation process.

Sources: [README.md:89]()

## Configuration System

LongBench v2 uses a configuration system based on JSON files to manage model paths and context limitations.

### Model Path Configuration

The `model2path.json` file maps user-friendly model names to their actual paths or identifiers. This allows users to refer to models by simple names while the system handles the mapping to appropriate model repositories or API endpoints.

```
{
    "GLM-4-9B-Chat": "THUDM/glm-4-9b-chat",
    "Llama-3.1-70B-Instruct": "meta-llama/Llama-3.1-70B-Instruct",
    // Other model mappings
}
```

Sources: [pred.py:12](), [pred.py:37-38]()

### Context Length Configuration

The `model2maxlen.json` file specifies the maximum context window length for each supported model. This is crucial for long-context evaluation as it determines how much of the provided context can be processed by the model.

```
{
    "GLM-4-9B-Chat": 131072,
    "Llama-3.1-70B-Instruct": 131072,
    // Other model length settings
}
```

When a prompt exceeds the maximum length, the system truncates it by keeping the first and last portions of the context:

```python
if len(input_ids) > max_len:
    input_ids = input_ids[:max_len//2] + input_ids[-max_len//2:]
    prompt = tokenizer.decode(input_ids, skip_special_tokens=True)
```

Sources: [pred.py:13](), [pred.py:24-35]()

## Evaluation Modes

LongBench v2 supports multiple evaluation modes to comprehensively assess model capabilities:

```mermaid
flowchart TD
    A["LongBench v2\nEvaluation Modes"] --> B["Standard Evaluation"]
    A --> C["Chain-of-Thought (CoT)"]
    A --> D["No-Context Evaluation"]
    A --> E["RAG Evaluation"]
    
    subgraph "Prompt Templates"
        F["template_0shot.txt"]
        G["template_0shot_cot.txt"]
        H["template_no_context.txt"]
        I["template_rag.txt"]
    end
    
    B --- F
    C --- G
    D --- H
    E --- I
    
    J["CLI Arguments"] --> K["--cot"]
    J --> L["--no_context"]
    J --> M["--rag N"]
    
    K -->|"Enables"| C
    L -->|"Enables"| D
    M -->|"Enables with\ntop-N contexts"| E
```

**Evaluation Modes and Their CLI Arguments**

Sources: [pred.py:16-20](), [pred.py:80-92](), [pred.py:151-157]()

### Standard Evaluation

In standard evaluation mode, the model is presented with the question, choices, and the full context. This tests the basic ability to comprehend and reason over long contexts.

Sources: [pred.py:20](), [pred.py:92]()

### Chain-of-Thought Evaluation

When using the `--cot` flag, the system prompts the model to generate intermediate reasoning steps before providing the final answer. This tests the model's ability to break down complex reasoning tasks over long contexts.

Sources: [pred.py:19](), [pred.py:91](), [pred.py:95-96](), [pred.py:100-106]()

### No-Context Evaluation

The `--no_context` flag enables evaluation without providing the long context, testing the model's memorization capabilities rather than its context processing abilities.

Sources: [pred.py:18](), [pred.py:88]()

### RAG Evaluation

When using the `--rag N` parameter, the system uses the top-N retrieved contexts from an external retrieval system, allowing evaluation of models augmented with retrieval capabilities.

Sources: [pred.py:17](), [pred.py:83-86]()

## Workflow Sequence

The following diagram illustrates the complete workflow sequence for evaluating a model in LongBench v2:

```mermaid
sequenceDiagram
    participant User
    participant Dataset as "Dataset Loader"
    participant vLLM as "vLLM Server"
    participant pred as "pred.py"
    participant result as "result.py"
    
    User->>vLLM: Deploy model (vllm serve)
    Note over vLLM: Model running at http://127.0.0.1:8000/v1
    
    User->>pred: Run inference (python pred.py --model MODEL)
    pred->>Dataset: Load LongBench v2 dataset
    Dataset-->>pred: Dataset loaded
    
    loop For each question in dataset
        alt RAG Enabled (--rag N)
            pred->>pred: Get top-N contexts from retrieved_context
        end
        
        pred->>pred: Prepare prompt based on evaluation mode
        pred->>vLLM: Send prompt to model API
        vLLM-->>pred: Return model response
        
        alt CoT Enabled (--cot)
            pred->>pred: Save reasoning as response_cot
            pred->>vLLM: Follow-up for final answer
            vLLM-->>pred: Return final answer
        end
        
        pred->>pred: Extract answer and judge correctness
        pred->>pred: Save results to output file
    end
    
    User->>result: Process results (python result.py)
    result-->>User: Final evaluation metrics
```

**Complete Workflow Sequence for LongBench v2 Evaluation**

Sources: [README.md:64-90](), [pred.py:70-114](), [pred.py:115-149]()

## Integration Points

The system provides several integration points for customization:

1. **Model Integration**: Add new models by updating the configuration files
   - Add model path mapping to `model2path.json`
   - Add context length to `model2maxlen.json`

2. **Evaluation Mode Extensions**: Create new prompt templates for additional evaluation strategies

3. **RAG Integration**: Connect custom retrieval systems by modifying the retrieved context handling

Sources: [pred.py:12-13](), [pred.py:17-20](), [pred.py:82-86]()

For detailed information about specific components, see [Prediction System (pred.py)](#4.1), [Model Configuration](#4.2), and [vLLM Integration](#4.3).

---

# Page: Prediction System (pred.py)

# Prediction System (pred.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pred.py](pred.py)

</details>



This document details the Prediction System in LongBench v2, which is responsible for running inference on language models and evaluating their performance across the benchmark's tasks. The pred.py script handles model inference with support for various evaluation strategies including standard prompting, Chain-of-Thought (CoT), context-free evaluation, and Retrieval-Augmented Generation (RAG).

For information about model configuration, see [Model Configuration](#4.2). For details about RAG evaluation, see [RAG Evaluation](#5.1).

## 1. System Overview

The Prediction System serves as the central component for evaluating language models on the LongBench v2 benchmark. It enables the assessment of long-context capabilities using different prompting strategies, handling all aspects from dataset loading to result generation.

**Key functions:**
- Loading the LongBench v2 dataset
- Processing data through various prompting strategies
- Communicating with language models via vLLM API
- Extracting answers from model responses
- Saving evaluation results for further analysis

**Diagram: High-Level Architecture**

```mermaid
flowchart TD
    A["LongBench v2 Dataset"] --> B["pred.py"]
    B <--> C["vLLM Server"]
    D["Configuration Files"] --> B
    E["Prompt Templates"] --> B
    B --> F["Evaluation Results"]

    subgraph "Configuration"
        D
    end
    
    subgraph "Templates"
        E
    end
    
    B --> B1["query_llm()"]
    B --> B2["extract_answer()"]
    B --> B3["get_pred()"]
```

Sources: [pred.py:1-159](), [README.md:63-86]()

## 2. Configuration and Initialization

The Prediction System relies on several configuration files and initialization steps to establish the evaluation environment.

### 2.1 Configuration Files

The system loads model-specific configurations from JSON files:

- `model2path.json`: Maps model names to their implementation paths
- `model2maxlen.json`: Defines maximum context length for each model

```mermaid
flowchart LR
    A["pred.py"] --> B["model2path.json"]
    A --> C["model2maxlen.json"]
    B --> D["Model Paths"]
    C --> E["Max Context Lengths"]
```

Sources: [pred.py:12-13]()

### 2.2 Prompt Templates

The system uses different prompt templates for various evaluation strategies:

- `0shot.txt`: Standard evaluation prompt
- `0shot_cot.txt`: Chain-of-Thought prompt
- `0shot_cot_ans.txt`: CoT answer extraction prompt
- `0shot_no_context.txt`: Prompt for evaluation without context
- `0shot_rag.txt`: Prompt for RAG evaluation

```mermaid
flowchart LR
    A["pred.py"] --> B["prompts/0shot.txt"]
    A --> C["prompts/0shot_cot.txt"]
    A --> D["prompts/0shot_cot_ans.txt"]
    A --> E["prompts/0shot_no_context.txt"]
    A --> F["prompts/0shot_rag.txt"]
```

Sources: [pred.py:17-21]()

## 3. Core Functions

The Prediction System has three core functions that handle the evaluation process:

### 3.1 Model Query Function (`query_llm`)

The `query_llm` function handles communication with language models through the OpenAI-compatible API exposed by vLLM:

- Truncates prompts to fit within model context windows
- Manages API communication with retry logic
- Returns model responses

```mermaid
flowchart TD
    A["query_llm()"] --> B["Truncate prompt"]
    B --> C{"Model in model_map?"}
    C -->|Yes| D["Map model name to path"]
    C -->|No| D
    D --> E["Create chat completion"]
    E --> F["Return response"]
    
    subgraph "Error handling"
        E --> G["Retry (up to 5 times)"]
        G --> E
    end
```

Sources: [pred.py:23-56]()

### 3.2 Answer Extraction (`extract_answer`)

The `extract_answer` function processes model responses to extract multiple-choice answers:

- Uses regular expressions to identify answer patterns
- Attempts to match "The correct answer is (X)" format
- Falls back to alternative patterns if needed
- Returns the extracted answer (A, B, C, or D) or None

Sources: [pred.py:58-68]()

### 3.3 Prediction Generation (`get_pred`)

The `get_pred` function processes each data item and generates predictions:

- Initializes the tokenizer for the selected model
- Sets up OpenAI client for the vLLM server
- Selects appropriate prompt template based on evaluation strategy
- Handles prompt construction with context, question, and choices
- Manages different query flows for standard vs. CoT evaluation
- Extracts answers and judges correctness
- Saves results to output file

```mermaid
flowchart TD
    A["get_pred()"] --> B["Initialize tokenizer & client"]
    B --> C["For each data item"]
    C --> D{"Select prompting strategy"}
    D -->|Standard| E["Apply standard prompt template"]
    D -->|CoT| F["Apply CoT prompt template"]
    D -->|No Context| G["Apply no-context template"]
    D -->|RAG| H["Apply RAG template with retrieved contexts"]
    
    E --> I["Query model"]
    G --> I
    H --> I
    
    F --> J["Query model for reasoning"]
    J --> K["Apply CoT answer template"]
    K --> L["Query model for final answer"]
    
    I --> M["Extract answer"]
    L --> M
    M --> N["Save result to file"]
```

Sources: [pred.py:70-113]()

## 4. Evaluation Strategies

The Prediction System supports four distinct evaluation strategies:

### 4.1 Standard Evaluation

The default evaluation mode that provides the full context and directly asks the model to select the correct answer.

- **Template**: `prompts/0shot.txt`
- **Command**: `python pred.py --model MODEL_NAME`

### 4.2 Chain-of-Thought (CoT) Evaluation

A two-step process that first asks the model to reason through the problem, then extract a final answer.

- **Templates**: `prompts/0shot_cot.txt` and `prompts/0shot_cot_ans.txt`
- **Command**: `python pred.py --model MODEL_NAME --cot`
- **Process**:
  1. First query: Request reasoning with `0shot_cot.txt`
  2. Second query: Request final answer with `0shot_cot_ans.txt`

### 4.3 No-Context Evaluation

Tests the model's performance without providing the context, evaluating memorization ability.

- **Template**: `prompts/0shot_no_context.txt`
- **Command**: `python pred.py --model MODEL_NAME --no_context`

### 4.4 RAG Evaluation

Uses retrieved contexts instead of the full original context, testing retrieval-augmented evaluation.

- **Template**: `prompts/0shot_rag.txt`
- **Command**: `python pred.py --model MODEL_NAME --rag N`
- **Process**: Uses the top-N retrieved contexts from the `retrieved_context` field

```mermaid
flowchart TD
    A["Evaluation Strategy"] --> B["Standard"]
    A --> C["Chain-of-Thought (CoT)"]
    A --> D["No-Context"]
    A --> E["RAG"]
    
    B --> F["Direct Answer Selection"]
    C --> G["Reasoning Step"] --> H["Answer Extraction Step"]
    D --> I["Answer Without Context"]
    E --> J["Answer with Retrieved Contexts"]
```

Sources: [pred.py:81-104](), [README.md:83-85]()

## 5. Parallel Processing Workflow

The Prediction System uses Python's multiprocessing to evaluate models in parallel:

```mermaid
flowchart TD
    A["main() function"] --> B["Parse command line arguments"]
    B --> C["Load dataset"]
    C --> D["Check for cached results"]
    D --> E["Split data into N chunks"]
    E --> F["Spawn N processes"]
    F --> G["Each process runs get_pred()"]
    G --> H["Results saved to output file"]
```

1. The dataset is split into `n_proc` subsets
2. Multiple processes are spawned, each processing a subset
3. All processes write to the same output file
4. Results are automatically cached to avoid re-processing

Sources: [pred.py:115-148]()

## 6. Command-Line Interface

The Prediction System provides a command-line interface with several parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--save_dir`, `-s` | string | `"results"` | Directory to save results |
| `--model`, `-m` | string | `"GLM-4-9B-Chat"` | Model to evaluate |
| `--cot`, `-cot` | flag | `False` | Enable Chain-of-Thought evaluation |
| `--no_context`, `-nc` | flag | `False` | Enable no-context evaluation |
| `--rag`, `-rag` | integer | `0` | Number of retrieved contexts for RAG (0 = disabled) |
| `--n_proc`, `-n` | integer | `16` | Number of parallel processes |

Sources: [pred.py:151-158]()

## 7. Output Format

The system generates a JSONL file with the following information for each evaluated item:

- Original data fields (`_id`, `domain`, `question`, etc.)
- `response`: The raw model response
- `response_cot`: The reasoning chain (CoT mode only)
- `pred`: The extracted answer (A, B, C, or D)
- `judge`: Boolean indicating whether the prediction matches the ground truth

Output files are named based on the evaluation strategy:
- Standard: `MODEL_NAME.jsonl`
- CoT: `MODEL_NAME_cot.jsonl`
- No Context: `MODEL_NAME_no_context.jsonl`
- RAG: `MODEL_NAME_rag_N.jsonl`

Sources: [pred.py:119-125](), [pred.py:107-112]()

## 8. Integration with Other Components

```mermaid
flowchart LR
    A["LongBench v2\nDataset"] --> B["pred.py"]
    C["vLLM Server"] <--> B
    D["retrieve.py"] -->|Optional| B
    B --> E["result.py"]
    
    subgraph "Configuration"
        F["model2path.json"]
        G["model2maxlen.json"]
    end
    
    F --> B
    G --> B
```

The Prediction System interfaces with:
- The LongBench v2 dataset (loaded via Hugging Face datasets)
- vLLM Server for model inference
- Retrieval system (optional, for RAG evaluation)
- Configuration files for model paths and context limits
- Result processing script for final evaluation metrics

Sources: [pred.py:1-159](), [README.md:63-86]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/model2maxlen.json](config/model2maxlen.json)
- [config/model2path.json](config/model2path.json)

</details>



This document explains how models are configured in LongBench v2, focusing on how model paths and context length limits are specified. The model configuration system enables the benchmark framework to interface with various large language models (LLMs) during evaluation. For information on how to run predictions using these models, see [Prediction System (pred.py)](#4.1). For details on vLLM integration, see [vLLM Integration](#4.3).

## Configuration Files

LongBench v2 uses two primary configuration files to manage model settings:

1. `model2path.json`: Maps model names to their Hugging Face repository paths
2. `model2maxlen.json`: Defines the maximum context length for each model

These files work together to ensure that models are correctly accessed and operate within their context window constraints.

```mermaid
flowchart LR
    A["User Specifies Model"] --> B["Model Name"]
    B --> C["model2path.json"]
    B --> D["model2maxlen.json"]
    C --> E["HF Repository Path"]
    D --> F["Maximum Context Length"]
    E --> G["Model Loading"]
    F --> G
    G --> H["Evaluation System"]
```

Sources: [config/model2path.json:1-13](), [config/model2maxlen.json:1-18](), [README.md:62-76]()

## Model Paths Configuration

The `model2path.json` file maintains a mapping between friendly model names and their corresponding Hugging Face repository paths. When running the evaluation, users refer to models by their friendly names (e.g., "GLM-4-9B-Chat"), and the system resolves these to the appropriate repository paths.

Here's the structure of the model path configuration:

```mermaid
classDiagram
    class ModelPathConfig {
        "GLM-4-9B-Chat": "THUDM/glm-4-9b-chat"
        "Llama-3.1-8B-Instruct": "meta-llama/Llama-3.1-8B-Instruct"
        "Llama-3.1-70B-Instruct": "meta-llama/Llama-3.1-70B-Instruct"
        "Qwen2.5-7B-Instruct": "Qwen/Qwen2.5-7B-Instruct"
        ...
    }
```

Example of accessing a model path:

```
Model Name: "GLM-4-9B-Chat" → Repository Path: "THUDM/glm-4-9b-chat"
```

Sources: [config/model2path.json:1-13]()

## Context Length Configuration

The `model2maxlen.json` file specifies the maximum context length that each model supports. This is critical for LongBench v2, as different models have varying context window sizes, and the benchmark includes tasks with contexts ranging from 8k to 2M words.

Here's the structure of the context length configuration:

```mermaid
classDiagram
    class ContextLengthConfig {
        "GLM-4-9B-Chat": 120000
        "Llama-3.1-8B-Instruct": 120000
        "Llama-3.1-70B-Instruct": 120000
        "claude-3.5-sonnet-20241022": 200000
        ...
    }
```

Most models in the current configuration are set to 120,000 tokens, with Claude 3.5 Sonnet having an extended window of 200,000 tokens.

Sources: [config/model2maxlen.json:1-18]()

## Integration with Evaluation Workflow

The model configuration files are integrated into the LongBench v2 evaluation workflow as follows:

```mermaid
sequenceDiagram
    participant User
    participant Config as "Configuration Files"
    participant vLLM as "vLLM Server"
    participant Pred as "pred.py"
    
    User->>Config: Add model to config files
    User->>vLLM: Deploy model with specified max_model_len
    Note over vLLM: vllm serve [model_path] --max_model_len [context_length]
    
    User->>Pred: Run prediction (python pred.py --model [model_name])
    Pred->>Config: Look up model_path in model2path.json
    Pred->>Config: Check context length in model2maxlen.json
    Pred->>vLLM: Make API requests with appropriate context
    vLLM->>Pred: Return model predictions
    Pred->>User: Output results
```

Sources: [README.md:62-86]()

## Adding Custom Models

To add a custom model to LongBench v2, you need to update both configuration files:

1. Add the model name and its Hugging Face repository path to `model2path.json`
2. Add the model name and its maximum context length to `model2maxlen.json`

```mermaid
flowchart TD
    A["Identify Custom Model"] --> B["Update model2path.json"]
    A --> C["Update model2maxlen.json"]
    B --> D["Format: 'model_name': 'repo_path'"]
    C --> E["Format: 'model_name': context_length"]
    D --> F["Save Configuration Files"]
    E --> F
    F --> G["Use in Evaluation"]
```

Example of adding a custom model:

1. Add to `model2path.json`:
   ```json
   "Custom-Model-Name": "organization/custom-model-repo"
   ```

2. Add to `model2maxlen.json`:
   ```json
   "Custom-Model-Name": 120000
   ```

Sources: [config/model2path.json:1-13](), [config/model2maxlen.json:1-18](), [README.md:62-63]()

## Configuration and vLLM Parameters

When deploying a model with vLLM, the maximum context length specified in `model2maxlen.json` should match the `--max_model_len` parameter:

| Configuration Parameter | vLLM Parameter | Purpose |
|-------------------------|----------------|---------|
| Value in `model2maxlen.json` | `--max_model_len` | Sets the maximum context window size |
| N/A | `--tensor-parallel-size` | Controls tensor parallelism for distributed inference |
| N/A | `--gpu-memory-utilization` | Controls GPU memory usage |

Example deployment command for GLM-4-9B-Chat:

```bash
vllm serve THUDM/glm-4-9b-chat --api-key token-abc123 --tensor-parallel-size 4 --gpu-memory-utilization 0.95 --max_model_len 131072 --trust-remote-code
```

The `--max_model_len` value should be consistent with (or exceed) the value specified in `model2maxlen.json` for the corresponding model.

Sources: [README.md:64-76]()

## Usage in Prediction Script

The prediction script (`pred.py`) uses the model name specified by the `--model` argument to look up the corresponding model path and maximum context length from the configuration files.

```mermaid
flowchart LR
    A["pred.py --model MODEL_NAME"] --> B["Load Configuration"]
    B --> C["model2path.json"]
    B --> D["model2maxlen.json"]
    C --> E["Resolve HF Repository Path"]
    D --> F["Check Context Limitations"]
    E --> G["Make API Requests to vLLM"]
    F --> G
    G --> H["Process Responses"]
    H --> I["Generate Predictions"]
```

The system handles various models transparently by abstracting the model-specific details into the configuration files, allowing the same evaluation code to work with different models.

Sources: [README.md:78-86]()

## Supported Models

The current configuration includes support for a variety of LLMs with different architectures and sizes:

| Model Family | Examples | Context Length |
|--------------|----------|----------------|
| GLM | GLM-4-9B-Chat | 120,000 tokens |
| Llama | Llama-3.1-8B-Instruct, Llama-3.1-70B-Instruct | 120,000 tokens |
| Qwen | Qwen2.5-7B-Instruct, Qwen2.5-72B-Instruct | 120,000 tokens |
| Mistral | Mistral-Large-Instruct-2407, Mistral-Large-Instruct-2411 | 120,000 tokens |
| Claude | claude-3.5-sonnet-20241022 | 200,000 tokens |
| OpenAI | gpt-4o-2024-08-06, gpt-4o-mini-2024-07-18 | 120,000 tokens |
| Anthropic | o1-mini-2024-09-12, o1-preview-2024-09-12 | 120,000 tokens |

Sources: [config/model2path.json:1-13](), [config/model2maxlen.json:1-18]()

## Best Practices

When working with model configurations in LongBench v2:

1. Ensure both configuration files are consistently updated when adding new models
2. Match the `--max_model_len` parameter in vLLM with the value in `model2maxlen.json`
3. For larger models (70B+), increase the `--tensor-parallel-size` parameter to distribute the model across more GPUs
4. Use the exact model name as defined in the configuration files when running the prediction script

Sources: [README.md:62-86]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains how vLLM is integrated into the LongBench v2 benchmark system to enable efficient model deployment and inference acceleration. It covers the setup, configuration, and usage of vLLM within the evaluation pipeline. For information about the prediction system that interacts with vLLM, see [Prediction System (pred.py)](#4.1). For details on model configuration that affects vLLM deployment, see [Model Configuration](#4.2).

## Overview

vLLM is a high-throughput and memory-efficient inference and serving engine for LLMs. In LongBench v2, vLLM serves as the backbone for model deployment, enabling efficient handling of models with large context windows and providing a standardized API interface for the prediction system.

```mermaid
flowchart LR
    A["Model Weights\n(HuggingFace)"] --> B["vLLM Server"]
    B -->|"OpenAI-compatible API"| C["pred.py"]
    D["model2path.json"] --> B
    E["model2maxlen.json"] --> B
    
    subgraph "Configuration Files"
        D
        E
    end
    
    C --> F["Prediction Results"]
```

Sources: [README.md:64-75]()

## Installation and Requirements

LongBench v2 requires vLLM version 0.5.3.post1, which can be installed via pip using the provided requirements file:

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1]()

## Model Deployment Process

### Deployment Architecture

The vLLM server sits between the raw model weights and the prediction script, providing an optimized inference engine with an OpenAI-compatible API.

```mermaid
sequenceDiagram
    participant User
    participant vLLM as "vLLM Server"
    participant Model as "LLM Model"
    participant Pred as "pred.py"
    
    User->>vLLM: Deploy model (vllm serve command)
    activate vLLM
    vLLM->>Model: Load model weights
    activate Model
    Model-->>vLLM: Model loaded
    vLLM-->>User: Server running at http://127.0.0.1:8000/v1
    
    User->>Pred: Run inference (python pred.py)
    activate Pred
    Pred->>vLLM: Send API request with prompt
    vLLM->>Model: Process inference
    Model-->>vLLM: Generate response
    vLLM-->>Pred: Return prediction
    Pred-->>User: Save prediction results
    deactivate Pred
```

Sources: [README.md:64-86]()

### Deployment Command

To deploy a model using vLLM, use the `vllm serve` command with appropriate parameters:

```bash
vllm serve MODEL_PATH_OR_ID --api-key token-abc123 --tensor-parallel-size 4 --gpu-memory-utilization 0.95 --max_model_len 131072 --trust-remote-code
```

Example with GLM-4-9B-Chat:

```bash
vllm serve THUDM/glm-4-9b-chat --api-key token-abc123 --tensor-parallel-size 4 --gpu-memory-utilization 0.95 --max_model_len 131072 --trust-remote-code
```

Sources: [README.md:69-70]()

### Key Parameters

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `MODEL_PATH_OR_ID` | Path or Hugging Face ID of the model | - | Required |
| `--api-key` | API key for authentication | - | Optional but recommended for security |
| `--tensor-parallel-size` | Number of GPUs for tensor parallelism | 1 | Higher values (e.g., 8) needed for larger models like Llama-3.1-70B |
| `--gpu-memory-utilization` | Fraction of GPU memory to use | 0.9 | Adjust based on system constraints |
| `--max_model_len` | Maximum context length | Model default | Should match model's context window size |
| `--trust-remote-code` | Allow executing code from model repo | - | Required for some models |

Sources: [README.md:71-74]()

## Integration with Prediction System

### Configuration Setup

Before running inference, you need to configure `pred.py` to communicate with the vLLM server:

1. Modify the `URL` and `API_KEY` variables in `pred.py` to match your vLLM deployment
2. Ensure the model is properly registered in the configuration files in the `config/` directory

```mermaid
flowchart TD
    A["vLLM Server\nRunning at URL"] -->|"API endpoint"| B["pred.py"]
    C["API_KEY in pred.py"] -->|"Authentication"| B
    D["config/model2path.json"] -->|"Model path"| B
    E["config/model2maxlen.json"] -->|"Context length"| B
    
    B -->|"Sends prompts"| A
    A -->|"Returns completions"| B
    B -->|"Processes"| F["Prediction Results"]
```

Sources: [README.md:78-79]()

### Running Inference

Once the model is deployed and configured, inference can be run using the `pred.py` script:

```bash
python pred.py --model MODEL_NAME
```

Example with GLM-4-9B-Chat:

```bash
python pred.py --model GLM-4-9B-Chat
```

The command connects to the vLLM server, sends prompts for each test instance, and collects the model's responses.

Sources: [README.md:80-85]()

## Performance Considerations

### Hardware Requirements

The hardware requirements for vLLM depend on the size of the model being evaluated:

- Small models (≤10B parameters): At least 1-2 GPUs with 24GB+ VRAM each
- Medium models (10B-30B parameters): 2-4 GPUs with 40GB+ VRAM each
- Large models (>30B parameters): 4-8 GPUs with 80GB+ VRAM each

### Tensor Parallelism

vLLM uses tensor parallelism to distribute model computation across multiple GPUs, which is critical for handling large models with long context windows:

```mermaid
flowchart LR
    subgraph "Tensor Parallelism"
        A["GPU 1"] -->|"Layer 1-N"| E["Model\nPartition 1"]
        B["GPU 2"] -->|"Layer 1-N"| F["Model\nPartition 2"]
        C["GPU 3"] -->|"Layer 1-N"| G["Model\nPartition 3"]
        D["GPU 4"] -->|"Layer 1-N"| H["Model\nPartition 4"]
    end
    
    I["Input Tokens"] --> A & B & C & D
    E & F & G & H --> J["Aggregated Output"]
```

For optimal performance:
- Increase `--tensor-parallel-size` for larger models (e.g., 8 for 70B+ parameter models)
- Adjust `--gpu-memory-utilization` based on available GPU memory
- Consider using a higher number of lower-tier GPUs rather than fewer high-tier ones for better cost efficiency

Sources: [README.md:72]()

### Context Length Management

vLLM handles long context efficiently by utilizing:

1. Paged Attention mechanism for memory management
2. Continuous batching for higher throughput

The `--max_model_len` parameter should be set to match the model's maximum context window size as specified in `model2maxlen.json`.

Sources: [README.md:74]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Out of memory errors | Insufficient GPU memory | Reduce `--gpu-memory-utilization`, increase `--tensor-parallel-size`, or use GPUs with more VRAM |
| API connection errors | Incorrect URL or API key | Verify the URL and API_KEY in `pred.py` match your vLLM deployment |
| Model loading failures | Incompatible model format | Ensure `--trust-remote-code` is used for models requiring custom code |
| Slow inference | Inefficient parallelism setup | Optimize `--tensor-parallel-size` for your hardware configuration |

### Best Practices

1. Start the vLLM server before running inference scripts
2. Monitor GPU memory usage during deployment and adjust parameters accordingly
3. For multi-GPU setups, ensure all GPUs are on the same node for optimal performance
4. Run a small test batch before full evaluation to verify configuration

## Conclusion

vLLM serves as a critical component in the LongBench v2 evaluation pipeline, enabling efficient deployment and inference for long-context LLMs. By following the deployment and configuration guidelines outlined in this document, you can effectively evaluate models using the LongBench v2 benchmark.

Sources: [README.md:64-75]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pred.py](pred.py)

</details>



This page covers advanced evaluation features in LongBench v2 that go beyond standard model assessment. We focus on specialized evaluation techniques designed to test different aspects of long-context understanding and reasoning capabilities.

For information about basic setup and core components, see [Core Components](#4).

```mermaid
flowchart TD
    A["pred.py Command Line Options"] --> B["Standard Evaluation"]
    A --> C["Chain-of-Thought\n(--cot)"]
    A --> D["No-Context Evaluation\n(--no_context)"]
    A --> E["Retrieval-Augmented Generation\n(--rag N)"]
    
    B --> F["template_0shot.txt"]
    C --> G["template_0shot_cot.txt\ntemplate_0shot_cot_ans.txt"]
    D --> H["template_no_context.txt"]
    E --> I["template_rag.txt"]
    
    F --> J["Model Inference"]
    G --> J
    H --> J
    I --> J
    
    K["retrieve.py"] --> E
```

Sources: [pred.py:17-20](), [pred.py:154-156]()

## Evaluation Modes

LongBench v2 offers several specialized evaluation modes that can be enabled through command-line arguments to the `pred.py` script. Each mode tests different aspects of model capabilities.

| Evaluation Mode | Command Flag | Purpose |
|----------------|-------------|---------|
| Standard | (default) | Basic evaluation with full context |
| Chain-of-Thought | `--cot` | Tests reasoning capabilities |
| No-Context | `--no_context` | Tests knowledge without context |
| RAG | `--rag N` | Tests with retrieved context chunks |

Sources: [pred.py:152-158]()

## RAG Evaluation

The Retrieval-Augmented Generation (RAG) mode evaluates models with only the most relevant portions of the context rather than the entire document. This tests a model's ability to work with retrieval systems in a realistic setting.

### How It Works

1. Instead of passing the full context to the model, the system uses pre-retrieved context chunks
2. Only the top-N most relevant chunks are provided to the model
3. The model must answer questions based on these limited retrieved chunks

### Usage

To evaluate a model in RAG mode, use the `--rag` parameter followed by the number of chunks to retrieve:

```bash
python pred.py --model GLM-4-9B-Chat --rag 5
```

This retrieves the top 5 most relevant context chunks for each question.

```mermaid
sequenceDiagram
    participant Data as "Dataset"
    participant Retriever as "retrieve.py"
    participant Predictor as "pred.py"
    participant Model as "LLM Model"
    
    Data->>Predictor: Load dataset item
    Predictor->>Retriever: Request top-N chunks
    Retriever->>Predictor: Return retrieved chunks
    Predictor->>Model: Query with RAG template
    Model->>Predictor: Return prediction
    Predictor->>Predictor: Extract answer
    Predictor->>Predictor: Save results
```

Sources: [pred.py:82-86](), [pred.py:156]()

### Implementation Details

When RAG mode is enabled:

1. The system expects each dataset item to have a `retrieved_context` field containing pre-retrieved chunks
2. Retrieved chunks are sorted by their chunk index (`c_idx`)
3. The chunks are formatted and combined into a single context string
4. The RAG-specific prompt template (`prompts/0shot_rag.txt`) is used

The output file name will include the RAG parameter value (e.g., `GLM-4-9B-Chat_rag_5.jsonl`).

Sources: [pred.py:82-86](), [pred.py:119]()

## Chain-of-Thought Evaluation

Chain-of-Thought (CoT) evaluation assesses a model's reasoning capabilities by prompting it to generate a step-by-step thought process before providing a final answer.

### How It Works

1. The model is first prompted to generate reasoning using a CoT-specific template
2. The generated reasoning is captured as `response_cot`
3. A follow-up prompt is sent that includes both the original question and the reasoning
4. The model produces a final answer based on its reasoning

```mermaid
flowchart LR
    A["Dataset Item"] --> B["CoT Prompt"]
    B --> C["LLM"]
    C --> D["Reasoning Chain"]
    D --> E["Answer Extraction Prompt"]
    E --> F["LLM"]
    F --> G["Final Answer"]
    
    subgraph "First Pass"
        B
        C
        D
    end
    
    subgraph "Second Pass"
        E
        F
        G
    end
```

Sources: [pred.py:90](), [pred.py:100-106]()

### Usage

To evaluate a model using Chain-of-Thought prompting:

```bash
python pred.py --model GLM-4-9B-Chat --cot
```

### Implementation Details

When CoT mode is enabled:

1. The system uses the CoT-specific prompt template (`prompts/0shot_cot.txt`)
2. The model generates a longer response (max_new_tokens increased to 1024)
3. The reasoning is saved in the `response_cot` field of the result
4. A follow-up prompt (`prompts/0shot_cot_ans.txt`) is sent that incorporates the reasoning
5. The final answer is extracted from the second response

The output file name will include the CoT indicator (e.g., `GLM-4-9B-Chat_cot.jsonl`).

Sources: [pred.py:90](), [pred.py:95-106](), [pred.py:122]()

## No-Context Evaluation

No-Context evaluation tests a model's ability to answer questions without providing the long context document. This effectively measures a model's memorization of facts rather than its understanding of the provided context.

### How It Works

1. The context document is completely omitted from the prompt
2. Only the question and multiple-choice options are provided
3. The model must rely on its pre-trained knowledge to answer

```mermaid
flowchart TD
    A["Dataset Item"] --> B["Skip Context"]
    B --> C["No-Context Prompt"]
    C --> D["LLM"]
    D --> E["Model Response"]
    E --> F["Answer Extraction"]
    F --> G["A, B, C, or D"]
```

Sources: [pred.py:87-88](), [pred.py:155]()

### Usage

To evaluate a model without providing context:

```bash
python pred.py --model GLM-4-9B-Chat --no_context
```

### Implementation Details

When No-Context mode is enabled:

1. The system uses the no-context prompt template (`prompts/0shot_no_context.txt`)
2. The context field is ignored when formatting the prompt
3. The model is effectively evaluated on the same questions, but must rely on its parametric knowledge

The output file name will include the no-context indicator (e.g., `GLM-4-9B-Chat_no_context.jsonl`).

Sources: [pred.py:87-88](), [pred.py:120]()

## Combining Evaluation Modes

LongBench v2 does not currently support combining different evaluation modes (such as RAG with CoT). Each mode must be run separately.

```mermaid
flowchart TD
    A["Dataset"] --> B["Standard\nEvaluation"]
    A --> C["Chain-of-Thought\nEvaluation"]
    A --> D["No-Context\nEvaluation"]
    A --> E["RAG\nEvaluation"]
    
    B --> F["results/model.jsonl"]
    C --> G["results/model_cot.jsonl"]
    D --> H["results/model_no_context.jsonl"]
    E --> I["results/model_rag_N.jsonl"]
    
    F --> J["result.py"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Final Metrics"]
```

Sources: [pred.py:119-125](), [README.md:80-85]()

## Choosing the Right Evaluation Mode

Different evaluation modes highlight different model capabilities:

| Mode | When to Use | What It Measures |
|------|------------|-----------------|
| Standard | Default evaluation | Overall long-context understanding |
| Chain-of-Thought | Reasoning-focused tasks | Step-by-step reasoning capabilities |
| No-Context | Testing parametric knowledge | Model's factual recall without context |
| RAG | Realistic retrieval scenarios | Performance with retrieved chunks |

For comprehensive model assessment, it's recommended to run all evaluation modes and compare performance across them.

Sources: [README.md:80-85]()

## Advanced Processing Options

In addition to the evaluation modes, LongBench v2 provides additional processing options:

### Parallel Processing

By default, `pred.py` processes examples using multiple parallel processes. You can control the number of parallel processes with the `--n_proc` argument:

```bash
python pred.py --model GLM-4-9B-Chat --n_proc 8
```

This is particularly useful for large evaluations to speed up the process.

Sources: [pred.py:157](), [pred.py:141-148]()

### Custom Save Directory

You can specify a custom directory for saving results:

```bash
python pred.py --model GLM-4-9B-Chat --save_dir custom_results
```

Sources: [pred.py:152]()

## Technical Implementation Details

### Prompt Templates

All evaluation modes use different prompt templates located in the `prompts/` directory:

| Mode | Template File |
|------|--------------|
| Standard | `prompts/0shot.txt` |
| Chain-of-Thought | `prompts/0shot_cot.txt` and `prompts/0shot_cot_ans.txt` |
| No-Context | `prompts/0shot_no_context.txt` |
| RAG | `prompts/0shot_rag.txt` |

The prompts are loaded at runtime and populated with the appropriate content.

Sources: [pred.py:17-20]()

### Answer Extraction

All evaluation modes use the same answer extraction logic to determine the final multiple-choice selection (A, B, C, or D) from the model's response:

1. The system looks for patterns like "The correct answer is (A)" or "The correct answer is A"
2. If a valid answer is found, it's compared to the ground truth
3. The result is stored in the `judge` field (true/false)

Sources: [pred.py:58-68](), [pred.py:109-110]()

### Context Truncation

For very long contexts that exceed a model's maximum context length, LongBench v2 applies a truncation strategy:

1. Encode the prompt using the model's tokenizer
2. If the token count exceeds the model's maximum length:
   - Keep the first half of the tokens
   - Keep the last half of the tokens
   - Discard the middle portion

This ensures that both the beginning and end of the context are preserved.

Sources: [pred.py:24-35]()

---

# Page: RAG Evaluation

# RAG Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pred.py](pred.py)

</details>



## Purpose and Scope

This document explains how to use and understand the Retrieval-Augmented Generation (RAG) evaluation feature in LongBench v2. RAG evaluation allows you to assess how models perform when provided with relevant retrieved contexts instead of the full document, which is especially useful for evaluating models in real-world scenarios where direct access to complete documents may not be feasible.

For information about other evaluation modes like Chain-of-Thought, see [Chain-of-Thought Evaluation](#5.2), and for information about No-Context evaluation, see [No-Context Evaluation](#5.3).

Sources: [README.md:83-85]()

## Overview of RAG in LongBench v2

RAG evaluation in LongBench v2 replaces the full context document with a selected number of top-N retrieved text chunks relevant to the question. This approach simulates how models would perform in production environments where retrieval systems are commonly used to find relevant information from large document collections.

```mermaid
flowchart TD
    A["LongBench v2 Dataset"] --> B["Question + Multiple Choice Options"]
    C["Original Long Context"] --> D["Retrieval System"]
    B --> D
    D --> E["Top-N Retrieved Chunks"]
    B --> F["RAG Prompt Construction"]
    E --> F
    F --> G["LLM Model"]
    G --> H["Prediction"]
    H --> I["Evaluation Results"]
    
    subgraph "RAG Evaluation Process"
        D
        E
        F
    end
```

Sources: [pred.py:82-86](), [README.md:85]()

## Setting Up RAG Evaluation

### Prerequisites

Before running RAG evaluation, you need:

1. The model deployed with vLLM (as described in [Core Components](#4))
2. Access to the retrieved contexts for each question (pre-computed)

### Command Line Usage

To enable RAG evaluation, use the `--rag N` parameter when running the prediction script, where N is the number of top retrieved chunks to include:

```bash
python pred.py --model MODEL_NAME --rag N
```

For example, to evaluate GLM-4-9B-Chat with the top 5 retrieved chunks:

```bash
python pred.py --model GLM-4-9B-Chat --rag 5
```

Sources: [README.md:85](), [pred.py:156]()

## How RAG Works in LongBench v2

### Retrieval Process and Integration

While the actual retrieval process is handled in a separate component (`retrieve.py`), the integration of retrieved contexts happens in the prediction pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Pred as "pred.py"
    participant Retriever as "retrieve.py (external)"
    participant LLM as "LLM Model"
    
    User->>Pred: Run "python pred.py --rag N"
    Note over Pred: Load dataset with pre-computed retrieved contexts
    
    loop For each question
        Pred->>Pred: Extract top-N retrieved chunks
        Pred->>Pred: Sort chunks by original index
        Pred->>Pred: Format chunks into context string
        Pred->>Pred: Construct RAG prompt
        Pred->>LLM: Send RAG prompt
        LLM->>Pred: Return prediction
        Pred->>Pred: Extract answer and evaluate
    end
    
    Pred->>User: Save results to "_rag_N.jsonl" file
```

The main steps in the RAG evaluation process are:

1. Load the dataset which contains pre-computed retrieved contexts
2. For each question, extract the top-N retrieved chunks based on the command line parameter
3. Sort the chunks to maintain the original document order
4. Format the chunks into a context string with clear chunk demarcations
5. Construct the RAG-specific prompt using the retrieved context instead of the full document
6. Send the prompt to the LLM and process the response

Sources: [pred.py:82-86](), [pred.py:17](), [pred.py:119-120]()

## Implementation Details

### RAG-Specific Components

The RAG evaluation implementation uses several key components:

1. **RAG Template**: A specific prompt template (`0shot_rag.txt`) designed for RAG evaluation
2. **Retrieved Context Processing**: Logic to extract, sort, and format retrieved chunks
3. **Command Line Parameter**: The `--rag N` parameter to control how many chunks to use

### Code Flow for RAG Evaluation

When the `--rag` parameter is greater than 0, the following code flow executes:

1. The RAG template is selected instead of the standard template
2. The `retrieved_context` field is used to extract the top-N chunks
3. Chunks are sorted by their original index (`c_idx`) to maintain document coherence
4. Chunks are formatted as a string with "Retrieved chunk N: [content]" markers
5. This formatted string replaces the full context in the prompt
6. The output file is named with a `_rag_N` suffix to indicate RAG evaluation with N chunks

```
Template Selection → Retrieved Context Processing → Prompt Construction → LLM Query → Result Processing
```

Sources: [pred.py:82-86](), [pred.py:17](), [pred.py:119-120]()

## Data Structure and Format

### Retrieved Context Format

The retrieved contexts are expected to be in the following format in the dataset:

```json
{
  "retrieved_context": [
    {
      "c_idx": 0,
      "content": "Text content of the first retrieved chunk"
    },
    {
      "c_idx": 1,
      "content": "Text content of the second retrieved chunk"
    },
    ...
  ]
}
```

Each entry in the `retrieved_context` array contains:
- `c_idx`: The original index of the chunk in the document
- `content`: The text content of the retrieved chunk

### Prompt Structure

The RAG prompt (`0shot_rag.txt`) is structured to provide clear instruction to the model about working with retrieved chunks rather than the full document.

Sources: [pred.py:82-86]()

## Output and Results Analysis

### Output File Format

RAG evaluation results are saved in a JSONL file with the naming convention:

```
[model_name]_rag_[N].jsonl
```

For example, `GLM-4-9B-Chat_rag_5.jsonl` for GLM-4-9B-Chat with top-5 retrieved chunks.

### Result Analysis

The results file contains the standard evaluation information plus RAG-specific fields:
- Original question and answer options
- The retrieved context used (limited to the first 1000 characters for display)
- The model's response
- The extracted answer prediction
- A judgment of correctness

You can analyze these results using `result.py` to generate summary statistics across all evaluation modes.

Sources: [pred.py:119-120](), [pred.py:108-112]()

## Practical Considerations

### When to Use RAG Evaluation

RAG evaluation is particularly useful for:
- Assessing how well models can work with retrieval systems
- Testing model performance with limited but relevant context
- Comparing the efficiency of different retrieval strategies
- Evaluating models with context windows smaller than the full document length

### Comparing RAG vs. Standard Evaluation

By running both standard evaluation and RAG evaluation, you can compare:
1. Whether models perform better with full context or retrieved chunks
2. How many retrieved chunks are needed for optimal performance
3. The efficiency tradeoffs between processing full documents vs. retrieved chunks

Sources: [README.md:85]()

## Technical Reference

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `--rag N` | Enable RAG evaluation with top-N retrieved chunks | 0 (disabled) | `--rag 5` |
| `--model` | Model name to evaluate | Required | `--model GLM-4-9B-Chat` |
| `--save_dir` | Directory to save results | "results" | `--save_dir my_results` |

Sources: [pred.py:152-157]()

---

# Page: Chain-of-Thought Evaluation

# Chain-of-Thought Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pred.py](pred.py)

</details>



This document explains Chain-of-Thought (CoT) evaluation in LongBench v2, a specialized evaluation technique that assesses language models' reasoning capabilities on long-context tasks. For information about other evaluation methods, see [RAG Evaluation](#5.1) or [No-Context Evaluation](#5.3).

## 1. Overview

Chain-of-Thought evaluation is designed to elicit step-by-step reasoning from language models before they produce a final answer. Unlike standard evaluation, which directly asks models for answers, CoT prompts models to verbalize their reasoning process, providing insights into their problem-solving capabilities and potentially improving performance on complex tasks.

In LongBench v2, CoT evaluation is particularly valuable for understanding how models process and reason through long contexts ranging from 8K to 2M words.

```mermaid
flowchart TD
    A["Standard Evaluation"] --> B["Direct Answer"]
    C["Chain-of-Thought\nEvaluation"] --> D["Reasoning Steps"] --> E["Final Answer"]
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
```

Sources: [pred.py:93-105](). [README.md:83-83]()

## 2. Implementation Details

CoT evaluation in LongBench v2 is implemented as a two-stage prompting process within the prediction system.

### 2.1 Prompt Templates

LongBench v2 uses two specialized prompt templates for CoT evaluation:

1. **Initial CoT Prompt** (`prompts/0shot_cot.txt`): Instructs the model to think through the problem step-by-step before answering.
2. **Answer Extraction Prompt** (`prompts/0shot_cot_ans.txt`): Takes the model's reasoning and asks for a final answer selection.

```mermaid
flowchart LR
    subgraph "Template Files"
        T1["template_0shot_cot.txt"]
        T2["template_0shot_cot_ans.txt"]
    end
    
    subgraph "pred.py"
        P1["template_0shot_cot\nvariable"]
        P2["template_0shot_cot_ans\nvariable"]
    end
    
    T1 --> P1
    T2 --> P2
    
    style T1 fill:#f5f5f5
    style T2 fill:#f5f5f5
    style P1 fill:#f5f5f5
    style P2 fill:#f5f5f5
```

Sources: [pred.py:19-21]()

### 2.2 Two-Stage Query Process

When CoT evaluation is enabled, the system:

1. First queries the model with the reasoning prompt and allows a larger output (up to 1024 tokens)
2. Stores the reasoning response in `response_cot`
3. Creates a second prompt that includes the original question and the model's reasoning
4. Queries the model again to extract the final answer (A, B, C, or D)

```mermaid
sequenceDiagram
    participant User
    participant pred.py as "pred.py"
    participant LLM as "Language Model"
    
    User->>pred.py: Run with --cot flag
    Note over pred.py: Load CoT templates
    
    pred.py->>LLM: Send initial CoT prompt
    Note over LLM: Generate reasoning steps<br/>(max_new_tokens=1024)
    LLM->>pred.py: Return reasoning
    
    Note over pred.py: Store in item['response_cot']
    
    pred.py->>LLM: Send follow-up answer prompt<br/>(with reasoning included)
    Note over LLM: Extract final answer<br/>(max_new_tokens=128)
    LLM->>pred.py: Return final answer
    
    Note over pred.py: Extract answer letter (A,B,C,D)<br/>Store in item['pred']
```

Sources: [pred.py:100-106]()

## 3. Code Implementation

The core implementation of Chain-of-Thought evaluation is in the `pred.py` file. The process is triggered by the `--cot` command-line argument.

### 3.1 Key Code Sections

#### Template Selection

When the `--cot` flag is set, the system selects the CoT-specific prompt template:

```python
if args.cot:
    template = template_0shot_cot
else:
    template = template_0shot
```

Sources: [pred.py:89-93]()

#### Reasoning Generation and Answer Extraction

The two-stage query process is implemented in the following section:

```python
if args.cot:
    output = query_llm(prompt, model, tokenizer, client, temperature=0.1, max_new_tokens=1024)
else:
    output = query_llm(prompt, model, tokenizer, client, temperature=0.1, max_new_tokens=128)

if output == '':
    continue

if args.cot: # extract answer
    response = output.strip()
    item['response_cot'] = response
    prompt = template_0shot_cot_ans.replace('$DOC$', context.strip()).replace('$Q$', item['question'].strip()).replace('$C_A$', item['choice_A'].strip()).replace('$C_B$', item['choice_B'].strip()).replace('$C_C$', item['choice_C'].strip()).replace('$C_D$', item['choice_D'].strip()).replace('$COT$', response)
    output = query_llm(prompt, model, tokenizer, client, temperature=0.1, max_new_tokens=128)
    if output == '':
        continue
```

Sources: [pred.py:95-106]()

### 3.2 Output Handling

The system differentiates CoT evaluations in the results filename and includes both the reasoning chain and final answer in the output:

```python
if args.cot:
    out_file = os.path.join(args.save_dir, args.model.split("/")[-1] + "_cot.jsonl")
```

Sources: [pred.py:122-123]()

## 4. Using Chain-of-Thought Evaluation

### 4.1 Running CoT Evaluation

To evaluate a model using the Chain-of-Thought approach, add the `--cot` flag to the prediction command:

```bash
python pred.py --model MODEL_NAME --cot
```

Where `MODEL_NAME` refers to a model defined in the configuration files (`config/model2path.json` and `config/model2maxlen.json`).

Sources: [README.md:83-83](), [pred.py:154]()

### 4.2 Complete Data Flow

The diagram below illustrates the full data flow during CoT evaluation, from dataset loading to results export:

```mermaid
flowchart TD
    subgraph "Input Data"
        D["THUDM/LongBench-v2\nDataset"]
    end
    
    subgraph "pred.py execution flow"
        L["load_dataset()"] --> P["process_items()"]
        P --> Q["query_llm() - First Stage"]
        Q --> S["Store CoT Response"]
        S --> R["query_llm() - Second Stage"]
        R --> E["extract_answer()"]
        E --> W["Write Results"]
    end
    
    subgraph "Output Files"
        O["{model_name}_cot.jsonl"]
    end
    
    D --> L
    W --> O
    
    style D fill:#f5f5f5
    style L fill:#f5f5f5
    style P fill:#f5f5f5
    style Q fill:#f5f5f5
    style S fill:#f5f5f5
    style R fill:#f5f5f5
    style E fill:#f5f5f5
    style W fill:#f5f5f5
    style O fill:#f5f5f5
```

Sources: [pred.py:70-113](), [pred.py:127-148]()

## 5. CoT Integration with Model Server

LongBench v2 uses vLLM as the model server backend to efficiently process the CoT queries:

```mermaid
flowchart LR
    subgraph "pred.py"
        C["--cot flag"]
        T1["template_0shot_cot"]
        T2["template_0shot_cot_ans"]
        Q["query_llm()"]
    end
    
    subgraph "vLLM Server"
        S["chat.completions.create()"]
        M["Model Instance"]
    end
    
    C -->|"enables"| T1
    T1 -->|"used by"| Q
    Q -->|"sends to"| S
    S -->|"processes with"| M
    M -->|"returns to"| Q
    Q -->|"stores reasoning"| T2
    T2 -->|"used by"| Q
    
    style C fill:#f5f5f5
    style T1 fill:#f5f5f5
    style T2 fill:#f5f5f5
    style Q fill:#f5f5f5
    style S fill:#f5f5f5
    style M fill:#f5f5f5
```

Sources: [pred.py:15-42](), [README.md:64-75]()

## 6. Advantages of CoT Evaluation

Chain-of-Thought evaluation offers several benefits compared to standard evaluation:

| Feature | Standard Evaluation | CoT Evaluation |
|---------|---------------------|----------------|
| Output tokens | 128 tokens | 1024 tokens for reasoning + 128 tokens for answer |
| Insight into reasoning | No | Yes |
| Handles complex tasks | Limited | Better |
| Evaluation insight | Only accuracy | Accuracy + reasoning quality |
| Result organization | `{model_name}.jsonl` | `{model_name}_cot.jsonl` |

Sources: [pred.py:95-97](), [pred.py:120-125]()

## 7. Performance Considerations

When using Chain-of-Thought evaluation, be aware of:

1. **Increased Token Usage**: CoT generates significantly more tokens (up to 1024 for reasoning) compared to standard evaluation (128 tokens).
2. **Longer Processing Time**: The two-stage process requires two model queries per question instead of one.
3. **Larger Output Files**: Results include both reasoning chains and final answers, increasing storage requirements.

Sources: [pred.py:95-97](), [pred.py:100-106]()

## 8. Relationship to Other Evaluation Methods

LongBench v2 provides multiple evaluation methods that can be compared against CoT results:

```mermaid
graph TD
    subgraph "LongBench v2 Evaluation Methods"
        S["Standard Evaluation"]
        C["Chain-of-Thought\nEvaluation (--cot)"]
        N["No-Context\nEvaluation (--no_context)"]
        R["RAG Evaluation\n(--rag N)"]
    end
    
    P["pred.py"] -->|"different\nflags"| S
    P -->|"--cot"| C
    P -->|"--no_context"| N
    P -->|"--rag N"| R
    
    style S fill:#f5f5f5
    style C fill:#f5f5f5
    style N fill:#f5f5f5
    style R fill:#f5f5f5
    style P fill:#f5f5f5
```

Sources: [README.md:81-86](), [pred.py:152-157]()

---

# Page: No-Context Evaluation

# No-Context Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pred.py](pred.py)

</details>



## Purpose and Scope

No-Context Evaluation is a specialized evaluation mode in LongBench v2 that tests a model's performance on long-context tasks without providing the actual context. This effectively measures the model's prior knowledge and memorization capabilities rather than its ability to process and reason with long contexts. This page documents how to use the no-context evaluation feature, how it works internally, and how to interpret the results.

For information about standard evaluation with the full context, see [Core Components](#4.1).
For information about Chain-of-Thought evaluation, see [Chain-of-Thought Evaluation](#5.2).
For information about Retrieval-Augmented Generation evaluation, see [RAG Evaluation](#5.1).

## Overview

In LongBench v2's standard evaluation, models are provided with long contexts (ranging from 8k to 2M words) and asked to answer questions that require understanding and reasoning about these contexts. However, some models might perform well not because they effectively process the provided context, but because they have already memorized the relevant information during pre-training.

The No-Context Evaluation mode addresses this concern by withholding the context during inference, requiring the model to rely solely on its pre-trained knowledge to answer questions. This creates a baseline measurement that helps distinguish between a model's ability to process provided information versus its reliance on memorized data.

```mermaid
flowchart TD
    A["LongBench v2 Dataset"] --> B["pred.py Evaluation System"]
    
    B --> C{"Evaluation Mode"}
    C -->|"Standard"| D["Full Context Evaluation"]
    C -->|"--cot"| E["Chain-of-Thought\nEvaluation"]
    C -->|"--no_context"| F["No-Context Evaluation"]
    C -->|"--rag N"| G["RAG\nEvaluation"]
    
    F --> H["Template Selection\n(template_no_context)"]
    H --> I["Context Removal"]
    I --> J["Model Inference"]
    J --> K["Result Processing"]
    
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [pred.py:155-156]()

## How No-Context Evaluation Works

When No-Context Evaluation mode is activated through the `--no_context` flag, the system uses a specific prompt template that omits the context from the input to the model. The model is then asked to answer multiple-choice questions using only its pre-trained knowledge. This flow is handled by the `pred.py` script, which manages all evaluation modes in LongBench v2.

```mermaid
sequenceDiagram
    participant User
    participant PredScript as "pred.py"
    participant PromptProcessor as "Prompt Processor"
    participant ModelClient as "OpenAI Client (vLLM)"
    participant ResultHandler as "Result Handler"
    
    User->>PredScript: Run with --no_context flag
    PredScript->>PredScript: Load dataset
    PredScript->>PromptProcessor: Process each data item
    
    PromptProcessor->>PromptProcessor: Select no_context template
    Note over PromptProcessor: From prompts/0shot_no_context.txt
    
    PromptProcessor->>PromptProcessor: Prepare prompt without context
    PromptProcessor->>ModelClient: Send prompt to model
    ModelClient->>PromptProcessor: Return model response
    
    PromptProcessor->>ResultHandler: Extract answer (A/B/C/D)
    ResultHandler->>PredScript: Judge correctness
    PredScript->>User: Write results to file
```

Sources: [pred.py:80-113](), [pred.py:155-156]()

### Template Selection

In the standard evaluation, the system uses a template that incorporates the context from the dataset. For No-Context Evaluation, a different template (`template_no_context`) is loaded from `prompts/0shot_no_context.txt`. This template is structured to frame the question without including any context material.

```mermaid
flowchart LR
    A["pred.py"] --> B["Template Selection"]
    
    B --> C{"args.no_context?"}
    C -->|"Yes"| D["template_no_context"]
    C -->|"No"| E["Other templates\n(standard, CoT, RAG)"]
    
    D --> F["prompts/0shot_no_context.txt"]
    F --> G["Question + Choices\nWithout Context"]
```

Sources: [pred.py:18](), [pred.py:87-88]()

## Implementation Details

### Command Line Arguments

No-Context Evaluation is enabled by adding the `--no_context` or `-nc` flag when running the `pred.py` script. This flag is defined in the argument parser at the end of the script.

```
python pred.py --model [MODEL_NAME] --no_context
```

The implementation of the argument parser sets up `args.no_context` as a boolean flag:

Sources: [pred.py:155]()

### File Naming Convention

When No-Context Evaluation is active, the output files follow a specific naming convention to distinguish them from standard evaluation results:

```
[SAVE_DIR]/[MODEL_NAME]_no_context.jsonl
```

This naming convention helps to organize and differentiate results from different evaluation modes.

Sources: [pred.py:121-122]()

### Prompt Processing

The core of No-Context Evaluation is in how prompts are constructed. The system:

1. Determines if `args.no_context` is True
2. Selects the appropriate template (`template_no_context`)
3. Creates a prompt that includes the question and choices but omits the context
4. Sends this prompt to the model via the OpenAI/vLLM client

The prompt construction happens in the following lines:

Sources: [pred.py:87-88](), [pred.py:93]()

### Result Processing

After receiving the model's response, the system:

1. Extracts the letter answer (A, B, C, or D) using the `extract_answer` function
2. Compares the predicted answer with the ground truth
3. Writes the results to the output file

Sources: [pred.py:58-68](), [pred.py:108-113]()

## Comparison with Other Evaluation Modes

LongBench v2 supports multiple evaluation modes, each serving a different purpose in understanding model capabilities. The following table compares these modes:

| Evaluation Mode | Command Flag | Purpose | Context Handling |
|-----------------|--------------|---------|------------------|
| Standard | (default) | Evaluate basic understanding of long contexts | Full context provided |
| Chain-of-Thought | `--cot` | Evaluate reasoning capabilities | Full context with reasoning prompting |
| No-Context | `--no_context` | Measure memorization/prior knowledge | No context provided |
| RAG | `--rag N` | Evaluate with retrieval augmentation | Top-N retrieved context chunks |

This comparison highlights that No-Context Evaluation serves as an important baseline measurement to understand how much a model's performance depends on memorization versus actual processing of the provided context.

```mermaid
graph TD
    A["LongBench v2\nEvaluation Modes"] --> B["Standard\nEvaluation"]
    A --> C["Chain-of-Thought\nEvaluation"]
    A --> D["No-Context\nEvaluation"]
    A --> E["RAG\nEvaluation"]
    
    B -->|"Purpose"| B1["Measure basic\nlong context understanding"]
    C -->|"Purpose"| C1["Assess reasoning\ncapabilities"]
    D -->|"Purpose"| D1["Measure memorization and\nprior knowledge baseline"]
    E -->|"Purpose"| E1["Evaluate with\nexternal retrieval"]
    
    D -->|"Key Question"| D2["How much does model know\nwithout seeing context?"]
    D -->|"Technical Implementation"| D3["Uses template_no_context\nOmits context from prompt"]
```

Sources: [pred.py:153-157](), [README.md:83-85]()

## Usage Guide

To run No-Context Evaluation on a model, follow these steps:

1. Ensure the model is properly configured in the configuration files (`config/model2path.json` and `config/model2maxlen.json`)
2. Deploy the model with vLLM as described in the [Getting Started](#3) guide
3. Run the evaluation script with the `--no_context` flag:

```bash
python pred.py --model GLM-4-9B-Chat --no_context
```

4. After completion, run the results export script:

```bash
python result.py
```

The results will be saved in the specified output directory (default: `results/`) with the filename pattern `[MODEL_NAME]_no_context.jsonl`.

Sources: [README.md:83-85](), [pred.py:121-122]()

## Interpreting Results

No-Context Evaluation results provide valuable insights when compared with standard evaluation results:

1. **Similar performance** between no-context and standard evaluation may indicate that the model is primarily relying on memorized information rather than effectively processing the provided context.

2. **Significantly better performance** in standard evaluation compared to no-context suggests that the model is effectively utilizing the provided context to improve its answers.

3. **Performance gaps across different task types** can reveal which types of information the model has better memorized during pre-training.

By comparing no-context results with other evaluation modes, researchers can gain a more nuanced understanding of a model's true capabilities in handling long contexts versus leveraging memorized knowledge.

```mermaid
flowchart TD
    A["No-Context Evaluation\nResults"] --> B["Compare with\nStandard Evaluation"]
    
    B --> C{"Performance\nGap?"}
    
    C -->|"Small gap"| D["Model likely relies on\nmemorized knowledge"]
    C -->|"Large gap"| E["Model effectively utilizes\nprovided context"]
    
    A --> F["Analyze by Task Type"]
    F --> G["Identify memorization\npatterns across domains"]
    
    A --> H["Compare with\nRAG Evaluation"]
    H --> I["Assess value of\nretrieval vs. memorization"]
```

Sources: [README.md:83-85]()

## Technical Components Relationship

The following diagram illustrates how the No-Context Evaluation feature relates to specific code components within the LongBench v2 codebase:

```mermaid
graph TD
    A["pred.py main function"] -->|"Processes args"| B["args.no_context flag"]
    B -->|"Influences"| C["Template Selection"]
    C -->|"Loads"| D["template_no_context"]
    D -->|"From file"| E["prompts/0shot_no_context.txt"]
    
    A -->|"Calls"| F["get_pred function"]
    F -->|"Processes each item"| G["Item Processing Logic"]
    
    G -->|"Uses"| C
    G -->|"Calls"| H["query_llm function"]
    H -->|"Sends prompt to"| I["OpenAI/vLLM Client"]
    
    G -->|"Calls"| J["extract_answer function"]
    J -->|"Parses"| K["Model Response"]
    
    G -->|"Writes to"| L["Output File"]
    L -->|"Named"| M["[MODEL]_no_context.jsonl"]
```

Sources: [pred.py:70-113](), [pred.py:121-122](), [pred.py:150-159]()

By providing a specialized evaluation mode that omits context, LongBench v2 enables more comprehensive assessment of model capabilities, distinguishing between genuine long-context processing abilities and reliance on pre-trained knowledge.

---

# Page: Results and Analysis

# Results and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to process, export, and analyze evaluation results from LongBench v2. It covers the workflow for turning raw model predictions into meaningful evaluation metrics, methods for comparing model performance across different evaluation settings, and techniques for visualizing results. For information about running model inference to generate predictions, see [Prediction System (pred.py)](#4.1).

## Results Processing Workflow

After running model inference using `pred.py`, the raw predictions are stored in JSON files. These files contain the model's responses to each question in the benchmark. The `result.py` script processes these raw predictions to calculate accuracy metrics and generate summary statistics.

```mermaid
flowchart TD
    A["pred.py"] -->|"generates"| B["Raw Predictions 
    (predictions/{model_name}.json)"]
    B --> C["result.py"]
    C -->|"processes"| D["Accuracy Calculation"]
    C -->|"aggregates"| E["Category Stats"]
    C -->|"exports"| F["Final Results 
    (results/{model_name}.json)"]
    
    subgraph "Results Processing Pipeline"
        C
        D
        E
    end
```

Sources: README.md:87-89

## Exporting Evaluation Results

After completing model inference with `pred.py`, you can generate final evaluation results by running the `result.py` script. This script analyzes the raw predictions and calculates performance metrics.

```bash
python result.py
```

This script reads the prediction files from the `predictions/` directory and generates result files in the `results/` directory. The results are saved in JSON format with detailed metrics for each task category and subcategory.

Sources: README.md:87-89

## Understanding Results Format

The results exported by `result.py` are structured as follows:

```mermaid
classDiagram
    class ResultJSON {
        +float overall_accuracy
        +dict domain_accuracies
        +dict subdomain_accuracies
        +dict length_accuracies
        +dict difficulty_accuracies
        +dict question_details
    }
    
    class DomainAccuracies {
        +float single_document_qa
        +float multi_document_qa
        +float long_in_context_learning
        +float long_dialogue_history
        +float code_repo_understanding
        +float structured_data_understanding
    }
    
    ResultJSON --> DomainAccuracies
```

### Results Metrics

The key metrics in the results file include:

| Metric | Description |
|--------|-------------|
| overall_accuracy | The average accuracy across all questions in the benchmark |
| domain_accuracies | Accuracy broken down by main task categories |
| subdomain_accuracies | Accuracy broken down by specific subtask types |
| length_accuracies | Accuracy broken down by context length categories (short, medium, long) |
| difficulty_accuracies | Accuracy broken down by difficulty level (easy, hard) |
| question_details | Detailed per-question analysis including model prediction and correctness |

Sources: README.md:42-57

## Analyzing Results Across Evaluation Settings

LongBench v2 supports multiple evaluation settings to test different aspects of model capabilities. Analyzing results across these settings can provide deeper insights into model strengths and weaknesses.

```mermaid
flowchart LR
    A["Standard Setting"] -->|"Baseline performance"| E["Comparative Analysis"]
    B["Chain-of-Thought (--cot)"] -->|"Reasoning ability"| E
    C["No-Context (--no_context)"] -->|"Memorization ability"| E
    D["RAG (--rag N)"] -->|"Retrieval-enhanced performance"| E
    
    E --> F["Performance Analysis Across Settings"]
    
    subgraph "Evaluation Settings"
        A
        B
        C
        D
    end
```

To compare results across different settings:

1. Run model inference with each setting:
   ```bash
   # Standard setting
   python pred.py --model MODEL_NAME
   
   # Chain-of-Thought setting
   python pred.py --model MODEL_NAME --cot
   
   # No-Context setting
   python pred.py --model MODEL_NAME --no_context
   
   # RAG setting with top-10 retrieved contexts
   python pred.py --model MODEL_NAME --rag 10
   ```

2. Run `result.py` after each inference to generate results for that setting.

3. Compare the generated result files to analyze how different settings affect model performance.

Sources: README.md:80-86

## Standard vs. Chain-of-Thought Results

Chain-of-Thought (CoT) evaluation assesses a model's ability to reason through complex problems by prompting it to show its work before providing an answer. Comparing standard and CoT results can reveal whether a model benefits from explicit reasoning steps.

```mermaid
flowchart TD
    A["Model Prediction"] --> B{"Evaluation Setting"}
    B -->|"Standard"| C["Direct Answer Extraction"]
    B -->|"CoT"| D["Extract Reasoning Chain"]
    D --> E["Extract Final Answer"]
    
    C --> F["Accuracy Calculation"]
    E --> F
    
    F --> G["Standard vs. CoT Comparison"]
```

Typically, models that have strong reasoning capabilities show improved performance in the CoT setting compared to the standard setting, especially on complex reasoning tasks.

Sources: README.md:83

## Evaluating Memorization vs. Context Understanding

The `--no_context` evaluation setting tests a model's ability to answer questions without being provided the context document. This setting helps distinguish between a model's internal knowledge (memorization) and its ability to use the provided context.

```mermaid
flowchart LR
    A["With Context"] --> C["Performance Gap Analysis"]
    B["No Context (--no_context)"] --> C
    
    C --> D["Context-Dependent Performance"]
    C --> E["Memorization-Dependent Performance"]
```

A large performance drop when context is removed indicates that the model is effectively using the provided context rather than relying on memorized information.

Sources: README.md:84

## Retrieval-Augmented Generation Analysis

The RAG evaluation setting tests how well models can make use of retrieved information. This is particularly relevant for very long contexts that exceed the model's context window.

```mermaid
flowchart TD
    A["Full Context"] -->|"Too large?"| B{"Retrieval Needed?"}
    B -->|"No"| C["Standard Evaluation"]
    B -->|"Yes"| D["retrieve.py"]
    D -->|"Top-N Relevant Chunks"| E["RAG Evaluation"]
    
    C --> F["Compare RAG vs. Standard"]
    E --> F
```

Analyzing RAG results can help understand:
- How well a model can utilize retrieved information
- Whether retrieval helps or hurts performance on different task types
- The optimal number of retrieved chunks (N) for a given model

Sources: README.md:85-86

## Result Visualization Techniques

Visualizing results can provide more intuitive understanding of model performance. Here are some recommended visualization approaches:

### Performance by Category

Create bar charts showing performance across different task categories:

```
Category 1: ███████████ 55%
Category 2: ████████████████ 75% 
Category 3: ██████████████ 65%
```

### Length vs. Performance Analysis

Plot accuracy against context length to analyze how performance varies with increasing context length:

```
Accuracy (%)
^
80|    x     
70|  x   x
60|x       x
50|          x
40|            x
   +------------->
   8k   64k  128k  Context Length (words)
```

### Difficulty Analysis

Compare performance on easy vs. hard questions across different models:

| Model | Easy Questions | Hard Questions | Gap |
|-------|----------------|----------------|-----|
| Model A | 75% | 45% | 30% |
| Model B | 65% | 50% | 15% |
| Model C | 80% | 40% | 40% |

This can reveal which models are more robust to increasing difficulty.

Sources: README.md:44-56

## Benchmark Comparison

To understand how your model compares to state-of-the-art models, you can reference the LongBench v2 leaderboard mentioned in the README. This can help contextualize your model's performance relative to other leading models.

The current state-of-the-art performance is around 57.7% for the best model (o1-preview with reasoning), compared to the human expert baseline of 53.7%.

Sources: README.md:14-16, 26-27

## Advanced Analysis

For deeper analysis of model performance, consider these approaches:

1. **Error pattern analysis**: Examine the types of questions where the model most frequently makes mistakes to identify specific weakness areas.

2. **Cross-setting performance correlation**: Analyze the correlation between performance in different settings (standard, CoT, no-context, RAG) to understand the relationships between different model capabilities.

3. **Context utilization efficiency**: For different context lengths, calculate the "efficiency" metric that measures how well the model utilizes the available context.

4. **Reasoning chain quality assessment**: For CoT evaluation, analyze the quality and coherence of the reasoning chains to identify specific reasoning failures.

Sources: README.md:12-16, 83-85

---

# Page: Legacy Information

# Legacy Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LongBench/LICENSE](LongBench/LICENSE)
- [LongBench/README.md](LongBench/README.md)

</details>



This document provides historical context about the original LongBench (v1), its structure, and how it differs from the current version. For information about the current benchmark structure and usage, see [Benchmark Structure](#2).

## Overview of LongBench v1

LongBench was originally developed as the first bilingual, multitask benchmark specifically designed to assess long context understanding capabilities of large language models (LLMs). Version 1 was officially published alongside a paper on August 29, 2023, providing a standardized way to evaluate how well LLMs could process and reason with lengthy inputs.

The original benchmark featured a collection of tasks spanning across different categories, languages (primarily Chinese and English), and context lengths, with most tasks having average lengths ranging from 5,000 to 15,000 tokens.

Sources: [LongBench/README.md:9-15]()

## Architecture and Design Philosophy

LongBench v1 was built with several key design principles:

1. **Bilingual Coverage**: Including both Chinese and English tasks to provide a more comprehensive evaluation of multilingual capabilities with long contexts
2. **Multitask Evaluation**: Covering diverse types of tasks requiring different reasoning skills
3. **Automated Evaluation**: Employing fully automated metrics to evaluate model performance efficiently and at low cost
4. **Long Context Focus**: Specifically testing model performance on inputs longer than typical benchmark datasets

```mermaid
flowchart TD
    A["LongBench v1"] --> B["Task Categories"]
    A --> C["Languages"]
    A --> D["Evaluation System"]
    
    B --> B1["Single-document QA"]
    B --> B2["Multi-document QA"]
    B --> B3["Summarization"]
    B --> B4["Few-shot learning"]
    B --> B5["Synthetic Tasks"]
    B --> B6["Code Completion"]
    
    C --> C1["English (14 tasks)"]
    C --> C2["Chinese (5 tasks)"]
    C --> C3["Code (2 tasks)"]
    
    D --> D1["Automated Metrics"]
    D --> D2["Zero-shot Evaluation"]
    D --> D3["Middle Truncation"]
```

Sources: [LongBench/README.md:10-13](), [LongBench/README.md:17-24]()

## Task Categories and Datasets

The original LongBench comprised six major categories with 21 different tasks. The distribution across languages was:
- 14 English tasks
- 5 Chinese tasks
- 2 code tasks

```mermaid
mindmap
  root(("LongBench v1"))
    Task Categories
      Multi-document QA
        HotpotQA
        2WikiMQA
        Musique
        DuReader "(zh)"
      Single-document QA
        NarrativeQA
        Qasper
        MultiFieldQA-en
        MultiFieldQA-zh
      Summarization
        GovReport
        QMSum
        VCSUM "(zh)"
      Few-shot learning
        TREC
        TriviaQA
        NQ
        LSHT "(zh)" 
      Synthetic Tasks
        PassageCount
        PassageRetrieval-en
        PassageRetrieval-zh
      Code Completion
        LCC
        RepoBench-P
```

The table below shows the task distribution across languages in the original benchmark:

| Task Type | #English Tasks | #Chinese Tasks | #Code Tasks |
|:-------:|:--------------------:|:--------------------:|:------------------:|
| Multi-document QA | 3 | 1 | - |
| Single-document QA | 3 | 1 | - |
| Summarization | 3 | 1 | - |
| Few-shot learning | 3 | 1 | - |
| Synthetic Tasks | 2 | 1 | - |
| Code Completion | - | - | 2 |

Sources: [LongBench/README.md:17-24](), [LongBench/README.md:157-228]()

## Data Format and Structure

In LongBench v1, all data followed a standardized format to ensure consistent evaluation across different tasks:

```json
{
    "input": "The input/command for the task, usually short, such as questions in QA, queries in Few-shot tasks, etc",
    "context": "The long context required for the task, such as documents, cross-file code, few-shot examples in Few-shot tasks",
    "answers": "A List of all true answers",
    "length": "Total length of the first three items (counted in characters for Chinese and words for English)",
    "dataset": "The name of the dataset to which this piece of data belongs",
    "language": "The language of this piece of data",
    "all_classes": "All categories in classification tasks, null for non-classification tasks",
    "_id": "Random id for each piece of data"
}
```

This consistent data format allowed for straightforward model evaluation across diverse task types while maintaining structural uniformity.

Sources: [LongBench/README.md:114-126]()

## Evaluation Methodology

LongBench v1 employed several key evaluation methodologies:

### Context Handling

For text exceeding the processing length capability of a model, the original benchmark truncated from the middle of the text, preserving information from the beginning and end. This approach was based on research from "Lost in the Middle" which found that this truncation method has the least impact on model performance.

### Evaluation Pipeline

```mermaid
sequenceDiagram
    participant DataLoader as "Dataset Loader"
    participant Model as "LLM Model"
    participant Evaluator as "Evaluation Script"
    
    DataLoader->>DataLoader: Load task dataset
    DataLoader->>Model: Send prompt with context
    
    alt Context too long
        Model->>Model: Middle truncation
    end
    
    Model->>Model: Generate response
    Model->>Evaluator: Return prediction
    Evaluator->>Evaluator: Apply task-specific metrics
    Evaluator->>Evaluator: Calculate scores
```

The evaluation focused on zero-shot performance, where models had to respond to queries without additional training or fine-tuning specifically for the benchmark tasks.

Sources: [LongBench/README.md:49-50](), [LongBench/README.md:128-143]()

## Transition to Current Version

On August 29, 2023, with the release of the LongBench paper, several significant updates were made to the benchmark, marking the transition to what is effectively LongBench v2:

1. **Dataset Enhancements**:
   - Added MultiNews dataset for multi-document summarization
   - Added SAMSum to Few-shot learning tasks, replacing the previous QA task NQ (Natural Questions)
   - Resampled TriviaQA and RepoBench-P to ensure more appropriate data lengths

2. **Length Distribution Improvements**:
   - Introduced LongBench-E with uniform sampling according to length
   - Created comparable amounts of test data in the length intervals of 0-4k, 4-8k, and 8k+
   - Provided better evaluation of model performance across different input lengths

3. **Code and Evaluation Tools**:
   - Made all evaluation codes public
   - Added code for retrieval-based and summarization-based long context compression strategies

```mermaid
flowchart LR
    subgraph "LongBench v1"
        A1["Original Datasets"]
        A2["Variable Length Distribution"]
        A3["Limited Evaluation Code"]
    end
    
    subgraph "LongBench v2"
        B1["Enhanced Datasets (MultiNews, SAMSum)"]
        B2["LongBench-E (Uniform Length)"]
        B3["Public Evaluation Code"]
        B4["Compression Strategies"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A3 -.-> B4
```

Sources: [LongBench/README.md:33-36]()

## Legacy Model Performance

The original LongBench provided performance metrics for various models across different task categories. Below is a representative sample of model performance from LongBench v1:

| Model | English Avg | Chinese Avg | Single-Doc QA | Multi-Doc QA | Summarization | Few-shot Learning | Code Completion | Synthetic Tasks |
|-------|:-------:|:-------:|:-------:|:-------:|:-------:|:-------:|:-------:|:-------:|
| GPT-3.5-Turbo-16k | 44.0 | 44.5 | 39.8/61.2 | 38.7/28.7 | 26.5/16.0 | 67.1/29.2 | 54.1 | 37.8/77.5 |
| ChatGLM2-6B-32k | 40.9 | 41.7 | 32.9/51.6 | 33.7/37.6 | 27.6/16.2 | 59.1/27.7 | 52.7 | 39.2/64.5 |
| Llama2-7B-chat-4k | 31.0 | 14.3 | 24.9/11.9 | 22.6/5.2 | 24.7/0.2 | 60.0/19.8 | 48.1 | 5.9/0.5 |

*Note: Where two values are shown (x/y), the first is for English tasks and the second for Chinese tasks.*

These results formed the initial benchmark for comparing long-context capabilities of different LLMs, with GPT-3.5-Turbo-16k showing the strongest overall performance in the original evaluation.

Sources: [LongBench/README.md:51-74]()

## Acknowledgements

The original LongBench built upon numerous datasets created by previous researchers, including HotpotQA, 2WikiMultihopQA, MuSiQue, DuReader, NarrativeQA, Qasper, GovReport, QMSum, MultiNews, VCSUM, TriviaQA, TREC, SAMSum, LSHT, LCC, and RepoBench-P.

Sources: [LongBench/README.md:231-233](), [LongBench/LICENSE:1-21]()