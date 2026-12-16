<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · page 3 Evaluation System · fetched 2026-12-07 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRM/eval/README.md](PRM/eval/README.md)
- [PRM/eval/bon.py](PRM/eval/bon.py)
- [PRM/eval/process_bench.py](PRM/eval/process_bench.py)

</details>



## Purpose and Scope

The Evaluation System provides a comprehensive framework for assessing the performance of Process Reward Models (PRMs) on mathematical reasoning tasks. This system supports three distinct evaluation methodologies: ProcessBench evaluation with multi-GPU batch inference, Best-of-N (BoN) answer selection, and PRMBench integration.

For information about the training system that produces models to be evaluated, see [Training System](#2). For details on the infrastructure used to run evaluations, see [Infrastructure & Environment](#5).

**Sources:** [PRM/eval/README.md:1-29]()

## System Architecture

The evaluation system is organized around three independent evaluation scripts, each targeting different aspects of PRM performance. All evaluation methods use the `AutoModelForTokenClassification` API from Hugging Face Transformers to load PRMs and compute step-level rewards.

```mermaid
graph TB
    subgraph Models["Model Sources"]
        HF["jinachris/PURE-PRM-7B<br/>(Hugging Face)"]
        CUSTOM["Custom Checkpoints<br/>(~/ckpt/)"]
    end
    
    subgraph Scripts["Evaluation Scripts"]
        PB["process_bench.py<br/>Multi-GPU + Batch"]
        BON["bon.py<br/>Single-GPU"]
        MR["mr_eval/<br/>PRMBench"]
    end
    
    subgraph Datasets["Benchmark Datasets"]
        PB_DS["Qwen/ProcessBench<br/>(gsm8k, math, olympiadbench, omnimath)"]
        BON_DS["RLHFlow/Deepseek-GSM8K-Test<br/>RLHFlow/Deepseek-MATH500-Test"]
        MR_DS["PRMBench Dataset"]
    end
    
    subgraph Compute["Computation Strategy"]
        MULTI["Accelerator + DistributedSampler<br/>torchrun --nproc_per_node"]
        SINGLE["Single Process<br/>python script.py"]
    end
    
    subgraph Outputs["Evaluation Metrics"]
        F1["F1 Score<br/>(error_acc * correct_acc)"]
        ACC["Accuracy<br/>(correct / total)"]
        REWARD["Outcome Rewards<br/>(sum of step rewards)"]
    end
    
    HF --> PB
    HF --> BON
    HF --> MR
    CUSTOM --> PB
    CUSTOM --> BON
    
    PB --> PB_DS
    BON --> BON_DS
    MR --> MR_DS
    
    PB --> MULTI
    BON --> SINGLE
    
    PB --> F1
    BON --> ACC
    BON --> REWARD
    MR --> ACC
```

**Sources:** [PRM/eval/README.md:1-29](), [PRM/eval/process_bench.py:1-184](), [PRM/eval/bon.py:1-102]()

## Model Loading and Tokenization

All evaluation scripts use a consistent approach to load PRMs via the `AutoModelForTokenClassification` API. The models are loaded with `torch.bfloat16` precision and `trust_remote_code=True` to support custom model implementations.

| Component | ProcessBench | Best-of-N | Configuration |
|-----------|-------------|-----------|---------------|
| Model Class | `AutoModelForTokenClassification` | `AutoModelForTokenClassification` | Token classification head |
| Device Strategy | `accelerator.device` (multi-GPU) | `"auto"` (single-GPU) | Accelerate vs device_map |
| Precision | `torch.bfloat16` | `torch.bfloat16` | Memory efficiency |
| Trust Code | `True` | `True` | Custom model support |
| Eval Mode | `model.eval()` | `model.eval()` | No gradient computation |

```mermaid
graph LR
    subgraph Loading["Model Loading Pipeline"]
        PATH["model_path<br/>(jinachris/PURE-PRM-7B)"]
        TOK["AutoTokenizer.from_pretrained()"]
        MODEL["AutoModelForTokenClassification.from_pretrained()"]
    end
    
    subgraph Config["Configuration"]
        DTYPE["torch_dtype=torch.bfloat16"]
        TRUST["trust_remote_code=True"]
        DEVICE["device_map='auto' or accelerator.device"]
    end
    
    subgraph Processing["Token Processing"]
        SEP["Step Separator Token<br/>(default: newline)"]
        MASK["Token Masks<br/>(score_ids)"]
        IDS["Input IDs<br/>(question + steps + separators)"]
    end
    
    PATH --> TOK
    PATH --> MODEL
    DTYPE --> MODEL
    TRUST --> MODEL
    DEVICE --> MODEL
    
    TOK --> SEP
    MODEL --> MASK
    SEP --> IDS
    MASK --> IDS
```

**Sources:** [PRM/eval/process_bench.py:95-99](), [PRM/eval/bon.py:33-42]()

## ProcessBench Evaluation

ProcessBench evaluation uses the `process_bench.py` script with distributed inference via `torchrun` and the Accelerate library. This is the most efficient evaluation method, supporting multi-GPU parallelism and batch processing.

### Command-Line Interface

```bash
torchrun --nproc_per_node=4 process_bench.py \
  --model jinachris/PURE-PRM-7B \
  --batch_size 24 \
  --num_of_workers 4 \
  --separator "\n" \
  --temperature 0.1
```

**Arguments:**
- `-m, --model`: Model path (Hugging Face Hub or local checkpoint)
- `-b, --batch_size`: Batch size per GPU (default: 24)
- `-w, --num_of_workers`: DataLoader workers (default: 4)
- `-s, --separator`: Step separator token (default: `"\n"`)
- `-t, --temperature`: Temperature for outcome reward calculation (default: 0.1)

**Sources:** [PRM/eval/README.md:3-13](), [PRM/eval/process_bench.py:172-179]()

### Benchmark Datasets

ProcessBench evaluates across four mathematical reasoning benchmarks from the `Qwen/ProcessBench` dataset:

| Dataset | Error Samples | Correct Samples | Total | Domain |
|---------|--------------|-----------------|-------|--------|
| gsm8k | 207 | 193 | 400 | Grade school math |
| math | 594 | 406 | 1000 | High school competition |
| olympiadbench | 661 | 339 | 1000 | Math olympiad |
| omnimath | 759 | 241 | 1000 | Diverse mathematical topics |

**Sources:** [PRM/eval/process_bench.py:84-89]()

### Batch Processing Pipeline

The `collate_fn()` function assembles batches by concatenating question prompts with completion steps and separator tokens:

```mermaid
graph TB
    subgraph Input["Input Processing"]
        BATCH["Batch of Samples"]
        PROMPT["Problem Text<br/>(tokenized)"]
        STEPS["Completion Steps<br/>(list of strings)"]
    end
    
    subgraph Tokenization["Token Assembly"]
        CONCAT["Concatenate:<br/>prompt + step1 + sep + step2 + sep + ..."]
        PAD["Right Pad to Max Length<br/>(pad_token_id)"]
        SCORE["Track score_ids<br/>(positions of separators)"]
    end
    
    subgraph Output["Batch Output"]
        IDS["input_ids<br/>(batch_size, seq_len)"]
        LABELS["labels<br/>(batch_size,)"]
        SIDS["score_ids<br/>(list of lists)"]
    end
    
    BATCH --> PROMPT
    BATCH --> STEPS
    PROMPT --> CONCAT
    STEPS --> CONCAT
    CONCAT --> PAD
    CONCAT --> SCORE
    PAD --> IDS
    SCORE --> SIDS
    BATCH --> LABELS
```

**Sources:** [PRM/eval/process_bench.py:17-48]()

### Distributed Inference

ProcessBench uses Accelerate's distributed training utilities to parallelize inference:

1. **Accelerator Setup**: `accelerator = Accelerator()` initializes distributed environment [process_bench.py:94]()
2. **Model Preparation**: `model = accelerator.prepare(model)` wraps model for distributed inference [process_bench.py:98]()
3. **DistributedSampler**: Splits dataset across GPUs without duplication [process_bench.py:104-110]()
4. **Gathering Results**: `gather_objects()` collects results from all processes [process_bench.py:54-67]()

**Sources:** [PRM/eval/process_bench.py:94-119]()

### Reward Calculation and Metrics

For each sample, the script computes:

1. **Step Rewards**: Probability difference between positive and negative classes
   - `score = prob[:, 1] - prob[:, 0]` [process_bench.py:136]()
2. **Outcome Reward**: Temperature-weighted sum of step rewards
   - `pred_or = ((-score / temperature).softmax(dim=-1) * score).sum()` [process_bench.py:137]()
3. **Match Prediction**: Binary classification based on outcome reward sign [process_bench.py:138-141]()

**Metrics Reported:**
- **Error Accuracy**: Accuracy on samples with incorrect solutions (label != -1)
- **Correct Accuracy**: Accuracy on samples with correct solutions (label == -1)
- **F1 Score**: Harmonic mean of error and correct accuracies: `2 * acc1 * acc2 / (acc1 + acc2)`
- **Average F1**: Mean F1 across all four benchmarks

**Sources:** [PRM/eval/process_bench.py:133-165]()

## Best-of-N (BoN) Evaluation

The `bon.py` script implements Best-of-N answer selection, where the PRM scores multiple candidate solutions and selects the one with the highest outcome reward. This evaluation tests the PRM's ability to identify correct solutions from a pool of candidates.

### Datasets and Structure

BoN evaluation uses two datasets with multiple candidate answers per question:

- **GSM8K**: `RLHFlow/Deepseek-GSM8K-Test`
- **MATH500**: `RLHFlow/Deepseek-MATH500-Test`

Each dataset entry contains:
- `prompt`: The math problem text
- `answers`: List of candidate solutions
- `label`: Binary labels indicating correct (1) or incorrect (0) solutions

**Sources:** [PRM/eval/bon.py:7-12]()

### Step Reward Computation

The `make_step_rewards()` function converts raw logits to step-level process rewards:

```mermaid
graph LR
    subgraph Input["Input"]
        LOGITS["logits<br/>(seq_len, num_labels)"]
        MASK["token_masks<br/>(boolean array)"]
    end
    
    subgraph Processing["Reward Calculation"]
        FILTER["logits[token_mask]<br/>(num_steps, 2)"]
        SOFTMAX["softmax(dim=-1)<br/>(probabilities)"]
        DIFF["probs[:, 1] - probs[:, 0]<br/>(process_reward)"]
    end
    
    subgraph Weighting["Weighted Sum"]
        WEIGHT["softmax(-reward / 0.1)<br/>(attention weights)"]
        WEIGHTED["weight * process_reward<br/>(min approximation)"]
    end
    
    LOGITS --> FILTER
    MASK --> FILTER
    FILTER --> SOFTMAX
    SOFTMAX --> DIFF
    DIFF --> WEIGHT
    WEIGHT --> WEIGHTED
```

The weighted sum with negative temperature (`-process_reward / 0.1`) approximates the minimum step reward, which is particularly useful for answer selection.

**Sources:** [PRM/eval/bon.py:14-27]()

### Evaluation Loop

For each question:
1. Tokenize the question prompt
2. For each candidate answer:
   - Split into steps by double newlines (`"\n\n"`)
   - Build input sequence: `question + step1 + sep + step2 + sep + ...`
   - Track separator positions in `score_ids`
   - Compute logits and extract step rewards
   - Sum step rewards to get outcome reward
3. Select answer with highest outcome reward
4. Check if selected answer is correct (label == 1)

**Sources:** [PRM/eval/bon.py:56-101]()

### Performance Limitations

The current implementation has known limitations:

> **Note:** This script currently lacks multi-GPU/batch inference and may run slowly. We welcome contributions to accelerate it following the approach in `process_bench.py` – PRs are encouraged!

**Current Characteristics:**
- Single-GPU execution only
- Sequential processing of answers (no batching)
- TODO comment at line 94: `# TODO: batch input & output`

**Sources:** [PRM/eval/README.md:23-29](), [PRM/eval/bon.py:94]()

## PRMBench Integration

PRMBench evaluation is integrated through the `mr_eval/` directory, which implements the official PRMBench protocol. The implementation is available in the official PRMBench repository as a contributed commit.

### Execution

```bash
bash mr_eval/scripts/examples/direct_run.sh
```

### Implementation Details

The PURE repository's PRMBench integration is based on a specific commit in the official PRMBench repository:
- Repository: `https://github.com/ssmisya/PRMBench`
- Commit: `3e9a9d10b88c1599e24bec5869bfa5caba2bcf40`

**Sources:** [PRM/eval/README.md:15-21]()

## Common Evaluation Components

### Step Separator Configuration

All evaluation scripts use a configurable step separator token to identify positions where rewards should be computed. The default separator is a newline character (`"\n"`), but this can be customized:

**ProcessBench:**
```bash
--separator "\n"  # Must match training configuration
```

**Best-of-N:**
```python
step_separator = "\n"
step_separator_token = tokenizer(step_separator, add_special_tokens=False, return_tensors='pt')['input_ids']
```

> **Important:** The separator must match the one used during training with TRL.

**Sources:** [PRM/eval/process_bench.py:177](), [PRM/eval/bon.py:44-49]()

### Score Position Tracking

Both scripts maintain lists of token positions (`score_ids`) where separator tokens appear and rewards should be extracted:

```mermaid
graph LR
    subgraph Sequence["Token Sequence"]
        Q["Question Tokens"]
        S1["Step 1 Tokens"]
        SEP1["[SEP]"]
        S2["Step 2 Tokens"]
        SEP2["[SEP]"]
        S3["Step 3 Tokens"]
        SEP3["[SEP]"]
    end
    
    subgraph Indices["score_ids"]
        ID1["index of SEP1"]
        ID2["index of SEP2"]
        ID3["index of SEP3"]
    end
    
    SEP1 -.-> ID1
    SEP2 -.-> ID2
    SEP3 -.-> ID3
```

**Validation:**
- ProcessBench: No explicit validation in code
- Best-of-N: Asserts all score positions contain separator tokens [bon.py:87]()

**Sources:** [PRM/eval/process_bench.py:19-28](), [PRM/eval/bon.py:71-87]()

## Output and Results

### ProcessBench Output

For each benchmark dataset, ProcessBench reports:
- Error accuracy (percentage)
- Correct accuracy (percentage)
- F1 score
- Average F1 across all benchmarks

Example output format:
```
gsm8k error acc: 85.5, correct acc: 92.3, f1: 88.8
math error acc: 78.2, correct acc: 85.1, f1: 81.5
olympiadbench error acc: 74.3, correct acc: 80.9, f1: 77.5
omnimath error acc: 71.8, correct acc: 78.4, f1: 75.0
ProcessBench. Average F1: 80.7
```

Results are also saved to `outputs/{model_name}/` directory.

**Sources:** [PRM/eval/process_bench.py:148-165]()

### Best-of-N Output

For each dataset, reports:
```
Accuracy on GSM8K: 0.XXX
Accuracy on MATH500: 0.XXX
```

**Sources:** [PRM/eval/bon.py:101]()

## Implementation Details

### Environment Configuration

Both scripts set:
```python
os.environ["TOKENIZERS_PARALLELISM"] = "false"
```
to avoid tokenizer parallelism warnings in multi-process environments.

**Sources:** [PRM/eval/process_bench.py:182]()

### Random Seed

ProcessBench sets a fixed random seed for reproducibility:
```python
set_seed(42)
```

The `set_seed()` function sets seeds for Python's random module, NumPy, PyTorch CPU, and PyTorch CUDA.

**Sources:** [PRM/eval/process_bench.py:69-73](), [PRM/eval/process_bench.py:181]()

### Model Inference Context

Both scripts use:
- `torch.no_grad()`: Disables gradient computation
- `accelerator.autocast()` (ProcessBench): Automatic mixed precision for efficiency
- `model.eval()`: Sets model to evaluation mode

**Sources:** [PRM/eval/process_bench.py:129-131](), [PRM/eval/bon.py:89-92]()

---

