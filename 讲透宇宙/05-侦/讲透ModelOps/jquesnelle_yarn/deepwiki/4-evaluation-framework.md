<!-- source: DeepWiki mcp.deepwiki.com · repo jquesnelle/yarn · page 4 Evaluation Framework · fetched 2026-11-28 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/proofpile-long-small-8k.csv](data/proofpile-long-small-8k.csv)
- [eval.sh](eval.sh)
- [paper/yarn.pdf](paper/yarn.pdf)

</details>



The Evaluation Framework in YaRN is a comprehensive system for assessing the performance of context-extended large language models. This framework enables rigorous testing of models across various context lengths and benchmarks, providing quantitative metrics to demonstrate the effectiveness of the YaRN technique. For information about specific benchmark evaluations, see [Benchmark Evaluations](#4.2).

## Framework Overview

The evaluation framework provides tools to measure two primary aspects of model performance:

1. **Perplexity evaluation** across different context lengths to measure how well models handle long contexts
2. **Benchmark evaluation** on standard LLM evaluation datasets to ensure general capabilities remain intact

```mermaid
flowchart TD
    A["Context-Extended Models"] --> B["Evaluation Framework"]
    
    B --> C["Perplexity Evaluation<br>(eval/perplexity.py)"]
    B --> D["Benchmark Evaluation<br>(eval-harness.sh)"]
    
    C --> E["Datasets"]
    D --> F["lm-evaluation-harness"]
    
    E --> E1["ProofPile"]
    E --> E2["GovReport"]
    E --> E3["PG19"]
    
    F --> F1["MMLU"]
    F --> F2["ARC"]
    F --> F3["Hellaswag"]
    F --> F4["TruthfulQA"]
    
    C --> G["CSV Results Files"]
    D --> H["JSON Results Files"]
```

Sources: [eval.sh:1-41]()</sup>, [README.md:70-75]() 

## Core Components

The evaluation framework consists of two main components:

1. **Perplexity evaluation system** (`eval/perplexity.py`): Calculates perplexity metrics for models on various datasets, with the ability to measure performance at different context lengths
2. **Benchmark evaluation system** (`eval-harness.sh`): Leverages the [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) to run standardized benchmark tests

These components work together to provide a complete picture of model performance across both long-context specific metrics and general capability metrics.

```mermaid
flowchart LR
    A["YaRN-extended<br>Models"] --> B["eval.sh"]
    A --> C["eval-harness.sh"]
    
    D["Tokenized<br>Datasets"] --> B
    
    B --> E["eval/perplexity.py"]
    
    E --> F["Perplexity<br>Evaluation"]
    C --> G["Benchmark<br>Evaluation"]
    
    F --> H["data/*.csv"]
    G --> I["Benchmark<br>Results"]
```

Sources: [eval.sh:1-55](), [README.md:70-75]()

## Evaluation Metrics

### Perplexity Evaluation

The framework's primary metric for evaluating long-context performance is perplexity. Perplexity measures how well a language model predicts a sample of text - lower values indicate better performance. The evaluation system:

- Calculates perplexity at varying context lengths (from 2K to 128K tokens)
- Uses a sliding window approach to evaluate performance across the entire context
- Compares different models on the same datasets to provide relative performance metrics

```mermaid
flowchart TD
    A["Input: Model & Dataset"] --> B["Tokenize Text<br>(if not pre-tokenized)"]
    B --> C["Calculate Perplexity"]
    C --> D["Context Length Evaluation"]
    
    D --> D1["Evaluate at 2048 tokens"]
    D --> D2["Evaluate at 4096 tokens"]
    D --> D3["..."]
    D --> D4["Evaluate at max context length"]
    
    D1 --> E["Perplexity Scores"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["Output: CSV with perplexity<br>values per context length"]
```

Sources: [eval.sh:18-29](), [data/proofpile-long-small-8k.csv:1-5]()

### Benchmark Evaluations

While perplexity provides insights into long-context handling, benchmark evaluations assess whether the model maintains or improves general capabilities. The framework utilizes the lm-evaluation-harness to evaluate models on:

- MMLU (Massive Multitask Language Understanding)
- ARC (AI2 Reasoning Challenge)
- Hellaswag
- TruthfulQA

For detailed information about these benchmark evaluations, see [Benchmark Evaluations](#4.2).

Sources: [README.md:70-75]()

## Datasets

The evaluation framework uses several datasets to assess long-context performance:

| Dataset | Description | Usage in Evaluation |
|---------|-------------|---------------------|
| ProofPile | Collection of mathematical proofs and technical content | Used for evaluating comprehension of technical content across long contexts (up to 131K tokens) |
| GovReport | Collection of government reports | Used for evaluating comprehension of formal documents (32K tokens) |
| PG19 | Project Gutenberg dataset of books | Used for general language modeling evaluation |

The datasets are pre-tokenized to improve evaluation efficiency, with tokenized versions available on Hugging Face:
- ProofPile: `emozilla/proofpile-test-tokenized`
- GovReport: `emozilla/govreport-test-tokenized`
- PG19: `emozilla/pg19-test-tokenized`

Sources: [eval.sh:3-14]()

## Running Evaluations

The evaluation framework provides two main scripts for running evaluations:

### 1. Perplexity Evaluation

The `eval.sh` script orchestrates perplexity evaluation across different models and datasets:

```bash
# Run perplexity evaluation on ProofPile dataset with context up to 131K tokens
python eval/perplexity.py \
    --tokenized emozilla/proofpile-test-tokenized \
    --dataset-min-tokens 131072 \
    --samples 10 \
    --truncate \
    --output-file data/proofpile-long-small.csv \
    --min-tokens 2048 \
    --max-tokens 131072 \
    --tokens-step 2048 \
    --aggressive-memory \
    -m MODEL_NAME_1 \
    -m MODEL_NAME_2
```

Key parameters include:
- `--tokenized`: Pre-tokenized dataset
- `--dataset-min-tokens`: Minimum token length for dataset examples
- `--min-tokens`, `--max-tokens`, `--tokens-step`: Control the context lengths to evaluate
- `-m`: Model name(s) to evaluate (can specify multiple)

Sources: [eval.sh:18-29]()

### 2. Benchmark Evaluation

The `eval-harness.sh` script runs standardized benchmark evaluations:

```bash
# Install lm-evaluation-harness if not already installed
pip install git+https://github.com/EleutherAI/lm-evaluation-harness

# Run benchmark evaluations
./eval-harness.sh
```

Sources: [README.md:70-75]()

## Results Format and Interpretation

### Perplexity Results

Perplexity results are stored in CSV files in the `data` directory, with the following format:

```
,2048,4096,6144,8192,10240,12288,14336,16384
model1,3.92,3.51,3.51,3.36,6.05,18.12,41.19,77.23
model2,4.20,3.75,3.74,3.59,6.24,18.26,41.89,74.44
model3,3.92,3.51,3.51,3.34,8.07,23.53,54.99,102.74
```

- The first row contains context lengths
- Each subsequent row contains a model name and its perplexity scores at each context length
- Lower scores indicate better performance
- The critical region to examine is where perplexity begins to degrade (typically beyond the base model's context window)

The example above demonstrates how YaRN models maintain lower perplexity at longer context lengths compared to alternatives.

Sources: [data/proofpile-long-small-8k.csv:1-5]()

### Benchmark Results

Benchmark results from lm-evaluation-harness are provided in JSON format, containing scores for each benchmark. These results help verify that the context extension does not degrade the model's general capabilities.

## Model Comparison Methodology

The evaluation framework enables systematic comparison between:

1. Base models (without context extension)
2. YaRN-extended models
3. Models using alternative context extension techniques (NTK, linear scaling)

This comparison methodology allows for:
- Measuring the effectiveness of YaRN against other techniques
- Identifying the optimal configuration parameters for YaRN
- Testing across different model sizes and architectures (LLaMA, Mistral, SOLAR)

```mermaid
flowchart LR
    A["Model Selection"] --> B["Base Models"]
    A --> C["YaRN-Extended Models"]
    A --> D["Alternative Methods<br>(NTK, Linear)"]
    
    B --> E["Evaluation Framework"]
    C --> E
    D --> E
    
    E --> F["Perplexity<br>Comparison"]
    E --> G["Benchmark<br>Comparison"]
    
    F --> H["Context Length<br>vs Perplexity<br>Analysis"]
    G --> I["Capability<br>Retention<br>Analysis"]
```

Sources: [eval.sh:18-48](), [data/proofpile-long-small-8k.csv:1-5]()

## Integration with Training Pipeline

The evaluation framework complements the [Training Pipeline](#3), enabling an iterative development cycle:

1. Train models with YaRN context extension
2. Evaluate performance across context lengths
3. Fine-tune YaRN parameters based on evaluation results
4. Re-train and re-evaluate

This iterative approach was instrumental in developing the optimal configuration for the YaRN-extended models now available.

Sources: [README.md:57-67]()

---

