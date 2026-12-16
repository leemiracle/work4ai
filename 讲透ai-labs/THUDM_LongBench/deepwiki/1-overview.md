<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongBench · page 1 Overview · fetched 2026-11-19 -->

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

