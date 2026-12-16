<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongBench · page 3 Getting Started · fetched 2026-11-19 -->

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

