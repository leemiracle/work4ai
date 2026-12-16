<!-- source: DeepWiki mcp.deepwiki.com · repo jzhang38/TinyLlama · page 4 Evaluation · fetched 2026-11-26 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EVAL.md](EVAL.md)
- [README.md](README.md)

</details>



This document provides a comprehensive guide to the evaluation process and performance benchmarks for TinyLlama models. It covers the evaluation methodologies, specific benchmarks, and performance results across different model checkpoints and training stages. For information about training the models, see [Training Pipeline](#3).

## 1. Evaluation Overview

TinyLlama models are evaluated using two primary benchmark suites to assess their capabilities across different domains:

1. **GPT4All Benchmark Suite** - Focuses on commonsense reasoning abilities
2. **Instruct-Eval Benchmark Suite** - Measures problem-solving and instruction-following capabilities

The evaluation process tracks performance progression throughout the training journey, from 100B tokens to 3T tokens, for both base models and their fine-tuned chat variants.

```mermaid
flowchart TD
    subgraph "TinyLlama Models"
        BM["Base Models (Pretraining checkpoints)"]
        CM["Chat Models (Fine-tuned)"]
    end
    
    subgraph "Evaluation Frameworks"
        G4A["GPT4All Suite"]
        InstEval["Instruct-Eval Suite"]
    end
    
    subgraph "Result Analysis"
        Results["Performance Metrics"]
        Trends["Training Progression Analysis"]
    end
    
    BM --> G4A
    BM --> InstEval
    CM --> G4A
    
    G4A --> Results
    InstEval --> Results
    Results --> Trends
```

Sources: [EVAL.md:1-5](). [README.md:25-26]().

## 2. GPT4All Benchmark Suite

The GPT4All benchmark suite evaluates the model's commonsense reasoning capabilities across diverse tasks. This suite is widely used in the language model community, making it valuable for comparing TinyLlama's performance against other models.

### 2.1 Tasks and Metrics

The GPT4All evaluation for TinyLlama includes the following tasks:

| Task | Description | What it Measures |
|------|-------------|------------------|
| HellaSwag | Multiple-choice completion of scenarios | Common sense reasoning about everyday events |
| OpenBookQA (OBQA) | Multiple-choice elementary science questions | Science knowledge and reasoning |
| WinoGrande | Coreference resolution | Understanding of pronouns and entity relationships |
| ARC Challenge (ARC_c) | Multiple-choice questions from grade-school science exams (difficult subset) | Advanced scientific reasoning |
| ARC Easy (ARC_e) | Multiple-choice questions from grade-school science exams (easier subset) | Basic scientific reasoning |
| BoolQ | Yes/no questions | Reading comprehension and factual knowledge |
| PIQA | Physical commonsense reasoning | Understanding of physical interactions |

Each task produces an accuracy score, and the average across all tasks provides an overall performance metric.

```mermaid
flowchart TD
    subgraph "GPT4All Evaluation Flow"
        TLM["TinyLlama Model"]
        LMH["lm-eval-harness Tool"]
        
        subgraph "Tasks"
            HS["HellaSwag"]
            OBQA["OpenBookQA"]
            WG["WinoGrande"]
            ARC_C["ARC Challenge"]
            ARC_E["ARC Easy"]
            BQ["BoolQ"]
            PIQA["PIQA"]
        end
        
        AVG["Average Score"]
    end
    
    TLM --> LMH
    LMH --> HS & OBQA & WG & ARC_C & ARC_E & BQ & PIQA
    HS & OBQA & WG & ARC_C & ARC_E & BQ & PIQA --> AVG
```

Sources: [EVAL.md:3-8](). [EVAL.md:32-39]().

### 2.2 Running GPT4All Evaluations

TinyLlama models are evaluated using the lm-eval-harness tool from EleutherAI. The evaluation can be run with the following command:

```bash
python main.py \
    --model hf-causal \
    --model_args pretrained=MODEL_PATH,dtype="float" \
    --tasks hellaswag,openbookqa,winogrande,arc_easy,arc_challenge,boolq,piqa \
    --device cuda:0 --batch_size 32
```

Where `MODEL_PATH` should be replaced with the path to the HuggingFace model checkpoint (e.g., `PY007/TinyLlama-1.1B-Chat-v0.1`).

Sources: [EVAL.md:32-39]().

## 3. Instruct-Eval Benchmark Suite

The Instruct-Eval benchmark suite focuses on the model's ability to follow instructions and solve complex problems, complementing the commonsense reasoning evaluation from GPT4All.

### 3.1 Tasks and Metrics

The Instruct-Eval evaluation includes the following tasks:

| Task | Description | What it Measures |
|------|-------------|------------------|
| MMLU | Multi-task language understanding | Knowledge across 57 subjects (humanities, STEM, etc.) |
| BBH | Big-Bench Hard tasks | Complex reasoning capabilities |
| HumanEval | Python programming problems | Code generation ability |
| DROP | Reading comprehension with numerical reasoning | Arithmetic and logical reasoning |

```mermaid
flowchart TD
    subgraph "Instruct-Eval Flow"
        TLM["TinyLlama Model"]
        IE["instruct-eval Tool"]
        
        subgraph "Tasks"
            MMLU["MMLU (57 Subjects)"]
            BBH["Big-Bench Hard"]
            HE["HumanEval"]
            DROP["DROP"]
        end
    end
    
    TLM --> IE
    IE --> MMLU & BBH & HE & DROP
```

Sources: [EVAL.md:43-46]().

### 3.2 Running Instruct-Eval Evaluations

The Instruct-Eval benchmarks can be run using the instruct-eval tool with the following commands:

```bash
# For MMLU benchmark
CUDA_VISIBLE_DEVICES=0 python main.py mmlu --model_name llama --model_path MODEL_PATH

# For BBH benchmark
CUDA_VISIBLE_DEVICES=1 python main.py bbh --model_name llama --model_path MODEL_PATH

# For DROP benchmark
CUDA_VISIBLE_DEVICES=2 python main.py drop --model_name llama --model_path MODEL_PATH

# For HumanEval benchmark
CUDA_VISIBLE_DEVICES=3 python main.py humaneval --model_name llama --n_sample 1 --model_path MODEL_PATH
```

Replace `MODEL_PATH` with the path to the specific TinyLlama model checkpoint to evaluate.

Sources: [EVAL.md:57-63]().

## 4. Performance Results

This section presents the performance results of TinyLlama models across different training stages and benchmark suites.

### 4.1 GPT4All Results

#### 4.1.1 Base Models Performance

The following table shows the performance progression of TinyLlama base models as training advanced from 100B to 3T tokens:

| Model | Tokens | HellaSwag | OBQA | WinoGrande | ARC_c | ARC_e | BoolQ | PIQA | Average |
|-------|--------|-----------|------|------------|-------|-------|-------|------|---------|
| Pythia-1.0B (baseline) | 300B | 47.16 | 31.40 | 53.43 | 27.05 | 48.99 | 60.83 | 69.21 | 48.30 |
| TinyLlama-1.1B (50K) | 103B | 43.50 | 29.80 | 53.28 | 24.32 | 44.91 | 59.66 | 67.30 | 46.11 |
| TinyLlama-1.1B (240K) | 503B | 49.56 | 31.40 | 55.80 | 26.54 | 48.32 | 56.91 | 69.42 | 48.28 |
| TinyLlama-1.1B (480K) | 1T | 52.54 | 33.40 | 55.96 | 27.82 | 52.36 | 59.54 | 69.91 | 50.22 |
| TinyLlama-1.1B (715K) | 1.5T | 53.68 | 35.20 | 58.33 | 29.18 | 51.89 | 59.08 | 71.65 | 51.29 |
| TinyLlama-1.1B (955K) | 2T | 54.63 | 33.40 | 56.83 | 28.07 | 54.67 | 63.21 | 70.67 | 51.64 |
| TinyLlama-1.1B (1195K) | 2.5T | 58.96 | 34.40 | 58.72 | 31.91 | 56.78 | 63.21 | 73.07 | 53.86 |
| TinyLlama-1.1B (1431K) | 3T | 59.20 | 36.00 | 59.12 | 30.12 | 55.25 | 57.83 | 73.29 | 52.99 |

Sources: [EVAL.md:8-18](). [README.md:32-42]().

#### 4.1.2 Chat Models Performance

The following table displays the performance of TinyLlama chat models, which are fine-tuned versions of base models:

| Model | Base Tokens | HellaSwag | OBQA | WinoGrande | ARC_c | ARC_e | BoolQ | PIQA | Average |
|-------|-------------|-----------|------|------------|-------|-------|-------|------|---------|
| TinyLlama-1.1B-Chat-v0.1 | 503B | 53.81 | 32.20 | 55.01 | 28.67 | 49.62 | 58.04 | 69.64 | 49.57 |
| TinyLlama-1.1B-Chat-v0.2 | 503B | 53.63 | 32.80 | 54.85 | 28.75 | 49.16 | 55.72 | 69.48 | 49.20 |
| TinyLlama-1.1B-Chat-v0.3 | 1T | 56.81 | 34.20 | 55.80 | 30.03 | 53.20 | 59.57 | 69.91 | 51.36 |
| TinyLlama-1.1B-Chat-v0.4 | 1.5T | 58.59 | 35.40 | 58.80 | 30.80 | 54.04 | 57.31 | 71.16 | 52.30 |

Sources: [EVAL.md:21-27](). [README.md:47-52]().

### 4.2 Instruct-Eval Results

The following table presents the performance of TinyLlama base models on the Instruct-Eval benchmarks:

| Model | MMLU | BBH | HumanEval | DROP |
|-------|------|-----|-----------|------|
| Pythia-1.0B | 25.70 | 28.19 | 1.83 | 4.25 |
| TinyLlama-1.1B (50K) | 26.45 | 28.82 | 5.49 | 11.42 |
| TinyLlama-1.1B (240K) | 26.16 | 28.83 | 4.88 | 12.43 |
| TinyLlama-1.1B (480K) | 24.65 | 29.21 | 6.1 | 13.03 |
| TinyLlama-1.1B (715K) | 24.85 | 28.2 | 7.93 | 14.43 |
| TinyLlama-1.1B (955K) | 25.97 | 29.07 | 6.71 | 13.14 |
| TinyLlama-1.1B (1195K) | 25.92 | 29.32 | 9.15 | 15.45 |

Sources: [EVAL.md:46-56]().

## 5. Performance Analysis and Visualization

### 5.1 Training Progression Analysis

The performance of TinyLlama models consistently improves with more training tokens across most benchmarks, demonstrating the value of extended training beyond traditional Chinchilla-optimal scaling.

```mermaid
graph TD
    subgraph "GPT4All Average Score Progression"
        direction LR
        T1["103B tokens"] --> T2["503B tokens"]
        T2 --> T3["1T tokens"]
        T3 --> T4["1.5T tokens"]
        T4 --> T5["2T tokens"]
        T5 --> T6["2.5T tokens"]
        T6 --> T7["3T tokens"]
        
        style T1 fontsize:12px
        style T2 fontsize:12px
        style T3 fontsize:12px
        style T4 fontsize:12px
        style T5 fontsize:12px
        style T6 fontsize:12px
        style T7 fontsize:12px
    end
    
    T1 --"46.11"--> T2
    T2 --"48.28"--> T3
    T3 --"50.22"--> T4
    T4 --"51.29"--> T5
    T5 --"51.64"--> T6
    T6 --"53.86"--> T7
    T7 --"52.99"-->|"Slight decrease"| End["Final"]
```

Sources: [EVAL.md:8-18](). [README.md:178-186]().

### 5.2 Base vs. Chat Model Comparison

Fine-tuning into chat models consistently improves performance across most GPT4All benchmarks. This improvement can be attributed to two factors:

1. The supervised fine-tuning (SFT) process helps "cool down" the learning rate that hasn't fully decreased during pretraining
2. The instruction-tuning format better elicits the model's internal knowledge

```mermaid
flowchart LR
    subgraph "Performance Improvement Path"
        B1["Base Model\n(503B tokens)"]
        C1["Chat Model v0.1\n(fine-tuned from 503B)"]
        B2["Base Model\n(1T tokens)"]
        C2["Chat Model v0.3\n(fine-tuned from 1T)"]
        B3["Base Model\n(1.5T tokens)"]
        C3["Chat Model v0.4\n(fine-tuned from 1.5T)"]
    end
    
    B1 --"48.28 → 49.57\n(+1.29)"--> C1
    B2 --"50.22 → 51.36\n(+1.14)"--> C2
    B3 --"51.29 → 52.30\n(+1.01)"--> C3
```

Sources: [EVAL.md:21-30]().

### 5.3 Performance Anomalies

A notable anomaly is observed between the 2.5T and 3T checkpoints, where there's a slight performance regression. This is potentially related to a known bug with the beginning-of-sequence token ID that was identified and documented in the project history.

Sources: [README.md:43-44]().

## 6. Conclusion

The evaluation results demonstrate that TinyLlama achieves strong performance for its parameter count (1.1B), with results improving substantially as training progresses from 100B to 3T tokens. The 2.5T checkpoint shows the best overall performance on GPT4All benchmarks, achieving an average score of 53.86, which is 5.56 points higher than the Pythia-1.0B baseline trained on 300B tokens.

Fine-tuning into chat models provides consistent improvements to performance, indicating that the supervised fine-tuning process effectively leverages the knowledge acquired during pretraining.

For detailed information on how to use these models, refer to [Usage and Applications](#5).

Sources: [EVAL.md:1-63](). [README.md:25-52]().

---

