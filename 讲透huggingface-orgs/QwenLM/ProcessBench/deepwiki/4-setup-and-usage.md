<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/ProcessBench · page 4 Setup and Usage · fetched 2026-11-18 -->

# Setup and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/example.sh](code/example.sh)
- [code/run_eval.py](code/run_eval.py)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing ProcessBench dependencies, configuring the evaluation system, and running mathematical reasoning evaluations. It covers both the general LLM evaluation pipeline and the Process Reward Model evaluation approach.

For detailed information about the evaluation methodologies themselves, see [General LLM Evaluation](#2.1) and [Process Reward Model Evaluation](#2.2). For information about prompt templates used during evaluation, see [Prompt Templates](#3).

## Prerequisites

ProcessBench requires a GPU-enabled environment with sufficient memory to run large language models. The system is designed to work with CUDA-compatible hardware and leverages tensor parallelism for multi-GPU setups.

### Hardware Requirements

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| GPU Memory | 24GB VRAM | 80GB+ VRAM for 70B+ models |
| System RAM | 32GB | 64GB+ |
| Storage | 100GB free space | 500GB+ for model caching |
| GPU Count | 1 CUDA GPU | 2-8 GPUs for tensor parallelism |

### Software Dependencies

The system requires Python 3.8+ with specific versions of key ML libraries to ensure compatibility with the vLLM inference engine and model serving infrastructure.

**Installation Setup Flow**
```mermaid
flowchart TD
    PYTHON["Python 3.8+<br/>Environment Setup"]
    DEPS["Install Dependencies<br/>requirements.txt"]
    TORCH["torch==2.4.0<br/>GPU Support"]
    TRANS["transformers==4.46.1<br/>Model Loading"]
    VLLM["vllm==0.6.3.post1<br/>Inference Engine"]
    VALIDATE["Validation<br/>torch.cuda.is_available()"]
    
    PYTHON --> DEPS
    DEPS --> TORCH
    DEPS --> TRANS  
    DEPS --> VLLM
    TORCH --> VALIDATE
    TRANS --> VALIDATE
    VLLM --> VALIDATE
    
    style PYTHON fill:#f9f9f9
    style VALIDATE fill:#e8f5e8
```

Sources: [requirements.txt:1-4]()

## Installation

### Step 1: Clone Repository and Install Dependencies

```bash
git clone https://github.com/QwenLM/ProcessBench
cd ProcessBench
pip install -r requirements.txt
```

The core dependencies specified in `requirements.txt` include:
- `torch==2.4.0` - PyTorch framework for tensor operations and CUDA support
- `transformers==4.46.1` - Hugging Face library for model loading and tokenization  
- `vllm==0.6.3.post1` - High-performance inference engine with PagedAttention

Sources: [requirements.txt:1-4]()

### Step 2: Verify GPU Setup

Ensure CUDA is properly configured and accessible to PyTorch:

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
```

The evaluation system automatically detects available GPUs and configures tensor parallelism via `torch.cuda.device_count()` in the vLLM initialization.

Sources: [code/run_eval.py:53]()

## Configuration Options

The main evaluation script `run_eval.py` accepts several command-line arguments that control the evaluation behavior, model selection, and output generation.

**Command Line Interface Structure**
```mermaid
flowchart LR
    subgraph "Required Arguments"
        MODEL_PATH["--model_path<br/>Model identifier or path"]
    end
    
    subgraph "Dataset Selection"
        CONFIGS["--configs<br/>gsm8k, math<br/>olympiadbench, omnimath"]
    end
    
    subgraph "Generation Strategy"
        VOTING["--use_voting<br/>Enable ensemble voting"]
        VOTING_N["--voting_n<br/>Number of generations (default: 8)"]
    end
    
    subgraph "Output Control"
        OUTPUT_DIR["--output_dir<br/>Result directory (default: ./outputs)"]
    end
    
    MODEL_PATH --> RUN_EVAL["run_eval.py"]
    CONFIGS --> RUN_EVAL
    VOTING --> RUN_EVAL
    VOTING_N --> RUN_EVAL
    OUTPUT_DIR --> RUN_EVAL
    
    style MODEL_PATH fill:#ffebee
    style RUN_EVAL fill:#e8f5e8
```

### Core Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model_path` | str | Required | Hugging Face model identifier or local path |
| `--configs` | List[str] | All configs | Dataset configurations to evaluate |
| `--output_dir` | str | `./outputs` | Directory for storing results |
| `--use_voting` | bool | False | Enable ensemble voting mechanism |
| `--voting_n` | int | 8 | Number of generations for voting |

Sources: [code/run_eval.py:35-42]()

### Dataset Configuration Options

The system supports four mathematical reasoning benchmarks, each accessible via the `--configs` argument:

- `gsm8k` - Grade School Math 8K problems
- `math` - Competition mathematics problems  
- `olympiadbench` - Mathematical olympiad problems
- `omnimath` - Comprehensive mathematics benchmark

If no configs are specified, all four datasets are evaluated by default.

Sources: [code/run_eval.py:36-37](), [code/run_eval.py:69-70]()

## Running Evaluations

### Basic Evaluation

The simplest evaluation run uses deterministic generation with temperature 0 for consistent results:

```bash
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --configs gsm8k
```

This command evaluates the Qwen2.5-72B-Instruct model on the GSM8K dataset using single-generation mode.

Sources: [code/example.sh:5-7]()

### Ensemble Voting Evaluation  

For improved reliability, enable voting with multiple generations:

```bash
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --configs gsm8k math \
    --use_voting \
    --voting_n 8
```

The voting mechanism generates multiple solutions and uses majority vote for the final prediction.

**Voting Generation Process**
```mermaid
flowchart TD
    INPUT["Input Problem<br/>apply_chat_template()"]
    GENERATE["Generate N Solutions<br/>SamplingParams(n=voting_n)"]
    EXTRACT["Extract Answers<br/>extract_answer()"]
    FILTER["Filter Valid Predictions<br/>Remove None values"]
    VOTE["Majority Vote<br/>Counter().most_common()"]
    OUTPUT["Final Prediction<br/>int(pred)"]
    
    INPUT --> GENERATE
    GENERATE --> EXTRACT
    EXTRACT --> FILTER
    FILTER --> VOTE
    VOTE --> OUTPUT
    
    style GENERATE fill:#fff3e0
    style VOTE fill:#e8f5e8
```

Sources: [code/run_eval.py:98-108]()

### Multi-Dataset Evaluation

Evaluate across all supported benchmarks:

```bash
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --output_dir ./results
```

When no `--configs` are specified, the system defaults to evaluating all four datasets.

Sources: [code/run_eval.py:69-70]()

## Model Initialization and Serving

The evaluation system initializes models using vLLM for high-performance inference with automatic optimization features:

**vLLM Configuration Pipeline**
```mermaid
flowchart TB
    subgraph "Model Loading"
        TOKENIZER["AutoTokenizer.from_pretrained()<br/>args.model_path"]
        TEMPLATE["critique_template.txt<br/>Prompt template loading"]
    end
    
    subgraph "vLLM Engine Setup"  
        LLM_INIT["LLM() Initialization"]
        GPU_MEM["gpu_memory_utilization=0.95"]
        TENSOR_PAR["tensor_parallel_size<br/>torch.cuda.device_count()"]
        PREFIX_CACHE["enable_prefix_caching=True"]
        SWAP["swap_space=16"]
        MAX_SEQS["max_num_seqs=20"]
    end
    
    subgraph "Sampling Configuration"
        TEMP_CHECK{"use_voting?"}
        DETERMINISTIC["temperature=0<br/>seed=42"]
        STOCHASTIC["temperature=1.0<br/>top_p=0.9<br/>n=voting_n"]
    end
    
    TOKENIZER --> LLM_INIT
    TEMPLATE --> LLM_INIT
    
    LLM_INIT --> GPU_MEM
    LLM_INIT --> TENSOR_PAR
    LLM_INIT --> PREFIX_CACHE
    LLM_INIT --> SWAP
    LLM_INIT --> MAX_SEQS
    
    LLM_INIT --> TEMP_CHECK
    TEMP_CHECK -->|False| DETERMINISTIC
    TEMP_CHECK -->|True| STOCHASTIC
    
    style LLM_INIT fill:#e8f5e8
    style TEMP_CHECK fill:#fff3e0
```

The system automatically configures tensor parallelism based on available GPU count and enables prefix caching for memory efficiency during batch inference.

Sources: [code/run_eval.py:46-47](), [code/run_eval.py:50-56](), [code/run_eval.py:57-66]()

## Output Structure and Analysis

### Generated Output Files

Each evaluation run produces structured JSONL files containing detailed results:

| File Pattern | Content | Description |
|--------------|---------|-------------|
| `{config}_error.jsonl` | Problems with process errors | Items where `label != -1` |
| `{config}_correct.jsonl` | Correct reasoning processes | Items where `label == -1` |

**Output Data Schema**
```mermaid
flowchart LR
    subgraph "Input Data Fields"
        ID["id: Problem identifier"]
        GENERATOR["generator: Solution source"] 
        PROBLEM["problem: Math problem text"]
        STEPS["steps: Step-by-step solution"]
        FINAL_ANS["final_answer_correct: bool"]
        LABEL["label: Ground truth error step"]
    end
    
    subgraph "Generated Fields"
        CRITIQUE["generated_critique: Model output"]
        PREDICTION["prediction: Extracted answer"]
        MATCH["match: pred == label"]
    end
    
    ID --> CRITIQUE
    GENERATOR --> CRITIQUE  
    PROBLEM --> CRITIQUE
    STEPS --> CRITIQUE
    FINAL_ANS --> CRITIQUE
    LABEL --> MATCH
    
    CRITIQUE --> PREDICTION
    PREDICTION --> MATCH
    
    style CRITIQUE fill:#e8f5e8
    style MATCH fill:#fff3e0
```

Sources: [code/run_eval.py:86-114](), [code/run_eval.py:117-125]()

### Performance Metrics

The system calculates three key evaluation metrics for each dataset:

- **Error Accuracy** (`acc1`) - Correctly identified process errors
- **Correct Accuracy** (`acc2`) - Correctly identified valid processes  
- **F1 Score** (`f1`) - Harmonic mean of error and correct accuracy

```bash
gsm8k error acc: 85.2, correct acc: 92.1, f1: 88.5
```

The F1 calculation uses: `f1 = 2 * acc1 * acc2 / (acc1 + acc2)`

Sources: [code/run_eval.py:127-130]()

## Answer Extraction and Validation

The system uses a robust pattern-matching approach to extract numerical answers from generated text:

**Answer Processing Pipeline**  
```mermaid
flowchart TD
    TEXT["Generated Text<br/>Model output"]
    REGEX["extract_answer()<br/>\\boxed{([^}]*)} pattern"]
    MATCHES["re.findall()<br/>All boxed expressions"]
    LAST["matches[-1].strip()<br/>Take final answer"]
    CONVERT["int(pred)<br/>Convert to integer"]
    VALIDATE["Prediction validation<br/>Handle exceptions"]
    
    TEXT --> REGEX
    REGEX --> MATCHES
    MATCHES --> LAST
    LAST --> CONVERT
    CONVERT --> VALIDATE
    
    style REGEX fill:#fff3e0
    style VALIDATE fill:#e8f5e8
```

The `extract_answer()` function specifically looks for LaTeX-style boxed answers and handles cases where conversion to integer fails by returning `None`.

Sources: [code/run_eval.py:12-17](), [code/run_eval.py:92-96](), [code/run_eval.py:105-108]()

## Common Usage Patterns

### Batch Evaluation Workflow

For systematic evaluation across multiple models and datasets:

```bash
# Set working directory
work_dir=/path/to/ProcessBench
cd ${work_dir}

# Evaluate specific model on all datasets
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --output_dir ./results/qwen2.5-72b

# Enable voting for improved reliability
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --use_voting \
    --voting_n 8 \
    --output_dir ./results/qwen2.5-72b-voting
```

Sources: [code/example.sh:1-7]()

### Memory Management

For large models, the system automatically optimizes memory usage through:

- GPU memory utilization set to 95% of available VRAM
- Tensor parallelism across all available GPUs  
- Prefix caching to reduce redundant computations
- Swap space allocation for overflow handling

These optimizations are configured automatically in the vLLM initialization without requiring manual tuning.

Sources: [code/run_eval.py:52-55]()