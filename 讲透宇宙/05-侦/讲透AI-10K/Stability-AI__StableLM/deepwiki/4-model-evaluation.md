<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/StableLM · page 4 Model Evaluation · fetched 2026-11-19 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/external/EleutherAI-pythia-2.8b-deduped.json](evals/external/EleutherAI-pythia-2.8b-deduped.json)
- [evals/external/EleutherAI_gpt-j-6B.json](evals/external/EleutherAI_gpt-j-6B.json)
- [evals/external/EleutherAI_gpt-neox-20B.json](evals/external/EleutherAI_gpt-neox-20B.json)

</details>



## Purpose and Overview

This document describes the evaluation framework and methodology used to assess the performance of StableLM models across a range of natural language understanding and generation tasks. It covers the benchmarks used, evaluation metrics, and comparative performance of StableLM models against other prominent language models. For information about model architecture details, see [Model Architecture](#2), and for training specifics, see [Training Process](#3).

The evaluation process plays a critical role in measuring model capabilities and guiding further development of the StableLM model family. This document focuses primarily on zero-shot performance across standardized benchmarks.

## Evaluation Framework

StableLM models are evaluated using the `lm-evaluation-harness` tool, specifically using the "lm-bench" branch of Stability AI's fork. This framework enables consistent measurement of model performance across a standardized set of benchmarks.

```mermaid
flowchart TD
    subgraph "Evaluation Infrastructure"
        Models["StableLM Models"]
        EvalHarness["lm-evaluation-harness"]
        EvalResults["Evaluation Results"]
        JSONOutput["JSON Output Files"]
    end
    
    subgraph "Model Variants"
        SLM3B4E1T["StableLM-3B-4E1T"]
        SLMAlphaV2["StableLM-Alpha-v2"]
        SLMAlpha["StableLM-Alpha"]
        SLMVicuna["StableVicuna-13B"]
    end
    
    subgraph "Benchmark Tasks"
        ARC["ARC Challenge/Easy"]
        BoolQ["BoolQ"]
        HellaSwag["HellaSwag"]
        LAMBADA["LAMBADA OpenAI"]
        OpenBookQA["OpenBookQA"]
        PIQA["PIQA"]
        SciQ["SciQ"]
        SIQA["SIQA"]
        TruthfulQA["TruthfulQA"]
        Winogrande["Winogrande"]
    end
    
    Models --> SLM3B4E1T
    Models --> SLMAlphaV2
    Models --> SLMAlpha
    Models --> SLMVicuna
    
    Models --> EvalHarness
    EvalHarness --> EvalResults
    EvalResults --> JSONOutput
    
    BenchmarkTasks -.-> EvalHarness
    
    ARC --> BenchmarkTasks
    BoolQ --> BenchmarkTasks
    HellaSwag --> BenchmarkTasks
    LAMBADA --> BenchmarkTasks
    OpenBookQA --> BenchmarkTasks
    PIQA --> BenchmarkTasks
    SciQ --> BenchmarkTasks
    SIQA --> BenchmarkTasks
    TruthfulQA --> BenchmarkTasks
    Winogrande --> BenchmarkTasks
```

**Diagram: StableLM Evaluation Framework Overview**

Sources: [README.md:64-64](), [README.md:118-119]()

### Benchmarks and Tasks

The evaluation suite contains a diverse set of benchmarks covering different aspects of language understanding:

| Benchmark | Category | Description | Measurement |
|-----------|----------|-------------|-------------|
| ARC Challenge/Easy | Reasoning | AI2 Reasoning Challenge: multiple-choice questions from grade-school science exams | Question-answering ability |
| BoolQ | Reading Comprehension | Yes/no questions with paragraph context | Factual understanding |
| HellaSwag | Commonsense Reasoning | Multi-choice completion with commonsense scenarios | Common sense abilities |
| LAMBADA OpenAI | Language Modeling | Predict the last word of paragraphs | Next-token prediction |
| OpenBookQA | Knowledge | Open-book exam with elementary science facts | Knowledge application |
| PIQA | Physical Reasoning | Physical commonsense reasoning | Physical world understanding |
| SciQ | Scientific Knowledge | Multiple-choice science exam questions | Scientific knowledge |
| SIQA | Social Intelligence | Social interaction question answering | Social reasoning |
| TruthfulQA | Truthfulness | Measures truthfulness in model responses | Factual accuracy |
| Winogrande | Commonsense Reasoning | Schema-enhanced version of Winograd Schema Challenge | Commonsense reasoning |

Sources: [README.md:66-67](), [README.md:119-120]()

### Evaluation Methodology

The evaluation process for StableLM models follows these principles:

1. **Zero-shot evaluation**: Models are evaluated without any examples or fine-tuning for the specific tasks.
2. **Standardized metrics**: Performance is measured using metrics appropriate to each task:
   - **Accuracy (acc)**: Percentage of correct responses
   - **Normalized accuracy (acc_norm)**: For multiple-choice tasks, accounts for varying answer choices
   - **Perplexity (ppl)**: For language modeling tasks, measures prediction quality
3. **Statistical rigor**: Standard errors are reported for all metrics
4. **Reproducible results**: Evaluations are stored as JSON files for transparency and reproducibility

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        direction LR
        Input["Benchmark Input"] --> ModelInference["Model Inference"]
        ModelInference --> MetricsCalculation["Metrics Calculation"]
        MetricsCalculation --> ResultStorage["JSON Results Storage"]
    end
    
    subgraph "Metrics Types"
        direction TB
        Accuracy["Accuracy (acc)"]
        NormalizedAccuracy["Normalized Accuracy (acc_norm)"]
        Perplexity["Perplexity (ppl)"]
        StdError["Standard Error"]
    end
    
    MetricsCalculation --> Metrics
    Metrics --> Accuracy
    Metrics --> NormalizedAccuracy
    Metrics --> Perplexity
    Metrics --> StdError
    
    ResultStorage --> EvalFiles["Evaluation Files in /evals"]
```

**Diagram: Evaluation Process and Metrics**

Sources: [README.md:64-65](), [evals/external/EleutherAI-pythia-2.8b-deduped.json:1-90](), [evals/external/EleutherAI_gpt-j-6B.json:1-84]()

## Performance Results

### StableLM-3B-4E1T Performance

StableLM-3B-4E1T shows strong performance across benchmarks, especially notable given its parameter count. According to the documentation, it "achieves state-of-the-art performance (September 2023) at the 3B parameter scale for open-source models" and competes with many 7B models.

The model shows the following highlighted results:

| Benchmark | Performance | Notes |
|-----------|-------------|-------|
| ARC Challenge | 37.80% | Knowledge-based reasoning |
| BoolQ | 75.63% | Strong reading comprehension |
| LAMBADA OpenAI | 70.64% | Solid language modeling |
| SciQ | 94.80% | Excellent scientific knowledge |
| Average | 66.93% | Across standard benchmarks |

This performance places it ahead of larger models like BTLM-3B-8K and makes it competitive with many 7B parameter models including some variants of Baichuan, Falcon, and even StableLM's own 7B models.

Sources: [README.md:66-91]()

### StableLM-Alpha v2 Performance

The StableLM-Alpha v2 models build upon the original Alpha series with architectural improvements and better data sources. Evaluation results demonstrate the improvements:

| Model | Average | ARC Challenge | BoolQ | HellaSwag | TruthfulQA | Winogrande |
|-------|---------|---------------|-------|-----------|------------|------------|
| StableLM-Alpha-7B-v2 | 58.50% | 40.53% | 70.31% | 74.27% | 36.46% | 68.82% |
| StableLM-Alpha-3B-v2 | 54.46% | 35.07% | 64.56% | 68.58% | 35.87% | 62.12% |
| StableLM-Alpha-7B | 44.60% | 27.05% | 60.06% | 41.22% | 39.96% | 50.12% |
| StableLM-Alpha-3B | 41.51% | 25.77% | 57.65% | 38.31% | 40.53% | 52.64% |

The v2 variants show substantial improvements over the original Alpha models, particularly in reasoning tasks like HellaSwag and Winogrande.

Sources: [README.md:121-133]()

## Comparison with Other Models

StableLM models are benchmarked against a range of other language models to provide context for their performance. The following diagram illustrates the relative positioning of StableLM models in the broader language model ecosystem:

```mermaid
flowchart TD
    subgraph "Performance Tiers"
        direction TB
        Tier1["Tier 1: 70%+ Average"]
        Tier2["Tier 2: 65-70% Average"]
        Tier3["Tier 3: 60-65% Average"]
        Tier4["Tier 4: <60% Average"]
    end
    
    subgraph "Models by Parameter Size"
        direction LR
        subgraph "13B+ Models"
            Llama2_13b["LLaMA-2-13B (71.77%)"]
        end
        
        subgraph "7B Models"
            Llama_7b["Llama-7B (68.84%)"]
            Llama2_7b["LLaMA-2-7B (68.75%)"]
            Qwen_7b["Qwen-7B (67.91%)"]
            Falcon_7b["Falcon-7B (67.83%)"]
            MPT_7b["MPT-7B (67.36%)"]
            SLMAlphaV2_7b["StableLM-Alpha-7B-v2 (66.89%)"]
        end
        
        subgraph "3B Models"
            SLM3B4E1T["StableLM-3B-4E1T (66.93%)"]
            BTLM_3b["BTLM-3B-8K (63.59%)"]
            SLMAlphaV2_3b["StableLM-Alpha-3B-v2 (62.19%)"]
        end
    end
    
    Tier1 --> Llama2_13b
    
    Tier2 --> Llama_7b
    Tier2 --> Llama2_7b
    Tier2 --> Qwen_7b
    Tier2 --> Falcon_7b
    Tier2 --> MPT_7b
    Tier2 --> SLM3B4E1T
    Tier2 --> SLMAlphaV2_7b
    
    Tier3 --> BTLM_3b
    Tier3 --> SLMAlphaV2_3b
    
    SLM3B4E1T -.-> SLM3B4E1T_note["Notable: 3B model performing at 7B tier"]
```

**Diagram: StableLM Models in the LLM Performance Landscape**

Sources: [README.md:66-91](), [README.md:121-133]()

The comparison reveals several interesting patterns:

1. **Parameter efficiency**: StableLM-3B-4E1T achieves remarkable performance given its size, outperforming many 7B models
2. **Architectural improvements**: The v2 Alpha models show significant gains over their predecessors
3. **Task-specific strengths**: Different models excel in different categories of tasks

The full performance comparison tables are available in the README file, with comprehensive benchmark results across all evaluated models.

## Using the Evaluation Framework

The evaluation results are stored as JSON files in the `/evals` directory. These files contain detailed performance metrics and configuration information:

```json
{
  "results": {
    "arc_challenge": {
      "acc": 0.30119453924914674,
      "acc_stderr": 0.013406741767847626,
      "acc_norm": 0.3293515358361775,
      "acc_norm_stderr": 0.013734057652635474
    },
    // Other benchmark results...
  },
  "versions": {
    "arc_challenge": 0,
    // Version information...
  },
  "config": {
    "model": "gpt2",
    "model_args": "use_fast=True,pretrained=...",
    // Configuration details...
  }
}
```

To run evaluations on a StableLM model using the evaluation harness, follow the process outlined in the repository's evaluation code. The framework supports evaluation across all the benchmarks described above, using the [lm-bench branch](https://github.com/Stability-AI/lm-evaluation-harness/tree/lm-bench) of Stability AI's fork of the lm-evaluation-harness.

Sources: [README.md:64-65](), [evals/external/EleutherAI-pythia-2.8b-deduped.json:1-90]()

## Future Evaluation Directions

The evaluation framework and benchmark set are expected to evolve as StableLM models continue to develop. Future evaluations may include:

1. Fine-tuned performance in addition to zero-shot results
2. Expanded benchmark sets for specialized capabilities
3. Human evaluation alongside automated metrics
4. Performance in multi-turn conversation settings (especially relevant for tuned models)

These ongoing evaluations will help guide the development of more capable and useful StableLM models.

---

