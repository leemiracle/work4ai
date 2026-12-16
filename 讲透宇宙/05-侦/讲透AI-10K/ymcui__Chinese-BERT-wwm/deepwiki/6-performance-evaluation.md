<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-BERT-wwm · page 6 Performance Evaluation · fetched 2026-11-19 -->

# Performance Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the performance evaluation methodology and results for the Chinese BERT-wwm model family. It details the benchmarking process across multiple Chinese natural language processing tasks, comparison against baseline models, and analysis of performance characteristics. For information about the model architecture itself, see [Model Architecture](#2), and for details on how to integrate these models into your applications, see [Model Integration Guide](#5).

Sources: [README.md:226-257](), [README_EN.md:200-231]()

## Evaluation Methodology

### Experimental Setup

To ensure reliable and reproducible results, the following methodology was implemented:

- Each experiment was run 10 times with different random seeds
- Both maximum and average scores are reported (average scores in parentheses)
- Standard fine-tuning approach from the official BERT implementation was used
- Optimization was performed using AdamWeightDecayOptimizer for downstream tasks

For all models (except ERNIE), the same optimal learning rates were used across tasks to ensure fair comparison. ERNIE typically requires higher learning rates than other models in the comparison.

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        direction TB
        A["Load Pre-trained Model"] --> B["Fine-tune on Task Data"]
        B --> C["Run 10 Experiments\nwith Different Seeds"]
        C --> D["Report Max and\nAverage Performance"]
    end
```

Sources: [README.md:226-257](), [README_EN.md:200-231]()

### Optimal Learning Rates

The following table shows the optimal learning rates for each model across different tasks. These rates were determined through extensive experimentation and are recommended as starting points when using these models.

| Task | BERT | ERNIE | BERT-wwm* |
|:-----|:----:|:-----:|:---------:|
| CMRC 2018 | 3e-5 | 8e-5 | 3e-5 |
| DRCD | 3e-5 | 8e-5 | 3e-5 |
| CJRC | 4e-5 | 8e-5 | 4e-5 |
| XNLI | 3e-5 | 5e-5 | 3e-5 |
| ChnSentiCorp | 2e-5 | 5e-5 | 2e-5 |
| LCQMC | 2e-5 | 3e-5 | 2e-5 |
| BQ Corpus | 3e-5 | 5e-5 | 3e-5 |
| THUCNews | 2e-5 | 5e-5 | 2e-5 |

*BERT-wwm* represents all WWM-based models including BERT-wwm, BERT-wwm-ext, RoBERTa-wwm-ext, and RoBERTa-wwm-ext-large.

Sources: [README.md:230-243](), [README_EN.md:205-217]()

### Evaluation Tasks and Metrics

The models were evaluated across a diverse set of Chinese NLP tasks spanning different complexity levels and language processing requirements:

```mermaid
graph TD
    subgraph "Chinese NLP Evaluation Tasks"
        MRC["Machine Reading Comprehension<br>(EM/F1 Metrics)"]
        NLI["Natural Language Inference<br>(Accuracy)"]
        SA["Sentiment Analysis<br>(Accuracy)"]
        SM["Sentence Matching<br>(Accuracy)"]
        TC["Text Classification<br>(Accuracy)"]
    end
    
    subgraph "MRC Tasks"
        CMRC["CMRC 2018<br>(Simplified Chinese)"]
        DRCD["DRCD<br>(Traditional Chinese)"]
        CJRC["CJRC<br>(Legal Domain)"]
    end
    
    subgraph "Sentence Tasks"
        XNLI["XNLI"]
        CSC["ChnSentiCorp"]
        LCQMC["LCQMC"]
        BQ["BQ Corpus<br>(Banking Domain)"]
        THUC["THUCNews<br>(10-category)"]
    end
    
    MRC --> CMRC
    MRC --> DRCD
    MRC --> CJRC
    NLI --> XNLI
    SA --> CSC
    SM --> LCQMC
    SM --> BQ
    TC --> THUC
```

Sources: [README.md:248-256](), [README_EN.md:220-227]()

## Performance Results

### Machine Reading Comprehension Tasks

Machine reading comprehension evaluates a model's ability to understand text and answer questions based on the given context. We use three datasets of increasing difficulty and domain specialization.

#### CMRC 2018

CMRC 2018 is a span-extraction machine reading comprehension dataset in simplified Chinese, similar to SQuAD. The model must extract spans from a given passage to answer questions.

| Model | Development Set | Test Set | Challenge Set |
|:------|:---------------:|:--------:|:-------------:|
| BERT | 65.5 (64.4) / 84.5 (84.0) | 70.0 (68.7) / 87.0 (86.3) | 18.6 (17.0) / 43.3 (41.3) |
| ERNIE | 65.4 (64.3) / 84.7 (84.2) | 69.4 (68.2) / 86.6 (86.1) | 19.6 (17.0) / 44.3 (42.8) |
| **BERT-wwm** | 66.3 (65.0) / 85.6 (84.7) | 70.5 (69.1) / 87.4 (86.7) | 21.0 (19.3) / 47.0 (43.9) |
| **BERT-wwm-ext** | 67.1 (65.6) / 85.7 (85.0) | 71.4 (70.0) / 87.7 (87.0) | 24.0 (20.0) / 47.3 (44.6) |
| **RoBERTa-wwm-ext** | 67.4 (66.5) / 87.2 (86.5) | 72.6 (71.4) / 89.4 (88.8) | 26.2 (24.6) / 51.0 (49.1) |
| **RoBERTa-wwm-ext-large** | **68.5 (67.6) / 88.4 (87.9)** | **74.2 (72.4) / 90.6 (90.0)** | **31.5 (30.1) / 60.1 (57.5)** |

*Metrics: EM / F1. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:262-275](), [README_EN.md:233-246]()

#### DRCD

DRCD is a span-extraction machine reading comprehension dataset in traditional Chinese. This helps evaluate model performance on traditional Chinese text.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 83.1 (82.7) / 89.9 (89.6) | 82.2 (81.6) / 89.2 (88.8) |
| ERNIE | 73.2 (73.0) / 83.9 (83.8) | 71.9 (71.4) / 82.5 (82.3) |
| **BERT-wwm** | 84.3 (83.4) / 90.5 (90.2) | 82.8 (81.8) / 89.7 (89.0) |
| **BERT-wwm-ext** | 85.0 (84.5) / 91.2 (90.9) | 83.6 (83.0) / 90.4 (89.9) |
| **RoBERTa-wwm-ext** | 86.6 (85.9) / 92.5 (92.2) | 85.6 (85.2) / 92.0 (91.7) |
| **RoBERTa-wwm-ext-large** | **89.6 (89.1) / 94.8 (94.4)** | **89.6 (88.9) / 94.5 (94.1)** |

*Metrics: EM / F1. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:277-290](), [README_EN.md:248-260]()

#### CJRC

CJRC is a machine reading comprehension dataset focused on the Chinese legal domain, testing domain-specific understanding.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 54.6 (54.0) / 75.4 (74.5) | 55.1 (54.1) / 75.2 (74.3) |
| ERNIE | 54.3 (53.9) / 75.3 (74.6) | 55.0 (53.9) / 75.0 (73.9) |
| **BERT-wwm** | 54.7 (54.0) / 75.2 (74.8) | 55.1 (54.1) / 75.4 (74.4) |
| **BERT-wwm-ext** | 55.6 (54.8) / 76.0 (75.3) | 55.6 (54.9) / 75.8 (75.0) |
| **RoBERTa-wwm-ext** | 58.7 (57.6) / 79.1 (78.3) | 59.0 (57.8) / 79.0 (78.0) |
| **RoBERTa-wwm-ext-large** | **62.1 (61.1) / 82.4 (81.6)** | **62.4 (61.4) / 82.2 (81.0)** |

*Metrics: EM / F1. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:292-304](), [README_EN.md:262-274]()

### Natural Language Inference

#### XNLI

The XNLI dataset is used to evaluate cross-lingual natural language inference ability. The task requires determining whether a premise entails a hypothesis, contradicts it, or neither (neutral).

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 77.8 (77.4) | 77.8 (77.5) |
| ERNIE | 79.7 (79.4) | 78.6 (78.2) |
| **BERT-wwm** | 79.0 (78.4) | 78.2 (78.0) |
| **BERT-wwm-ext** | 79.4 (78.6) | 78.7 (78.3) |
| **RoBERTa-wwm-ext** | 80.0 (79.2) | 78.8 (78.3) |
| **RoBERTa-wwm-ext-large** | **82.1 (81.3)** | **81.2 (80.6)** |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:307-319](), [README_EN.md:276-288]()

### Sentiment Analysis

#### ChnSentiCorp

ChnSentiCorp is a binary sentiment classification dataset for evaluating sentiment analysis capabilities.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 94.7 (94.3) | 95.0 (94.7) |
| ERNIE | 95.4 (94.8) | 95.4 **(95.3)** |
| **BERT-wwm** | 95.1 (94.5) | 95.4 (95.0) |
| **BERT-wwm-ext** | 95.4 (94.6) | 95.3 (94.7) |
| **RoBERTa-wwm-ext** | 95.0 (94.6) | 95.6 (94.8) |
| **RoBERTa-wwm-ext-large** | **95.8 (94.9)** | **95.8** (94.9) |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:321-333](), [README_EN.md:289-301]()

### Sentence Matching Tasks

These tasks evaluate the model's ability to determine semantic equivalence between sentence pairs.

#### LCQMC

LCQMC evaluates whether two questions have the same intent, focused on general domain text.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 89.4 (88.4) | 86.9 (86.4) |
| ERNIE | 89.8 (89.6) | **87.2 (87.0)** |
| **BERT-wwm** | 89.4 (89.2) | 87.0 (86.8) |
| **BERT-wwm-ext** | 89.6 (89.2) | 87.1 (86.6) |
| **RoBERTa-wwm-ext** | 89.0 (88.7) | 86.4 (86.1) |
| **RoBERTa-wwm-ext-large** | **90.4 (90.0)** | 87.0 (86.8) |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:339-350](), [README_EN.md:306-316]()

#### BQ Corpus

BQ Corpus is a sentence pair matching dataset focused on the banking domain.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 86.0 (85.5) | 84.8 (84.6) |
| ERNIE | 86.3 (85.5) | 85.0 (84.6) |
| **BERT-wwm** | 86.1 (85.6) | 85.2 **(84.9)** |
| **BERT-wwm-ext** | **86.4** (85.5) | 85.3 (84.8) |
| **RoBERTa-wwm-ext** | 86.0 (85.4) | 85.0 (84.6) |
| **RoBERTa-wwm-ext-large** | 86.3 **(85.7)** | **85.8 (84.9)** |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:352-364](), [README_EN.md:317-328]()

### Text Classification

#### THUCNews

THUCNews is a document-level text classification dataset with 10 categories of news articles.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 97.7 (97.4) | 97.8 (97.6) |
| ERNIE | 97.6 (97.3) | 97.5 (97.3) |
| **BERT-wwm** | 98.0 (97.6) | 97.8 (97.6) |
| **BERT-wwm-ext** | 97.7 (97.5) | 97.7 (97.5) |
| **RoBERTa-wwm-ext** | 98.3 (97.9) | 97.7 (97.5) |
| **RoBERTa-wwm-ext-large** | 98.3 (97.7) | 97.8 (97.6) |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:366-379](), [README_EN.md:330-342]()

## Small Parameter Models Performance

The project also evaluated smaller parameter models (RBT3 and RBTL3) which have only 3 Transformer layers instead of the standard 12 or 24 layers. These models are designed for scenarios where computational resources are limited.

```mermaid
graph TD
    subgraph "Model Size Comparison"
        direction LR
        RL["RoBERTa-wwm-ext-large<br>24-layer, 1024-hidden<br>325M parameters"]
        R["RoBERTa-wwm-ext<br>12-layer, 768-hidden<br>102M parameters"]
        RBTL["RBTL3<br>3-layer, 1024-hidden<br>61M parameters (59.8%)"]
        RBT["RBT3<br>3-layer, 768-hidden<br>38M parameters (37.3%)"]
        
        RL --- R
        R --- RBTL
        RBTL --- RBT
    end
```

Performance comparison of small models across tasks (test set only):

| Model | CMRC 2018 | DRCD | XNLI | ChnSentiCorp | LCQMC | BQ Corpus | Average | Parameters |
|:------|:---------:|:----:|:----:|:------------:|:-----:|:---------:|:-------:|:----------:|
| RoBERTa-wwm-ext-large | 74.2 / 90.6 | 89.6 / 94.5 | 81.2 | 95.8 | 87.0 | 85.8 | 87.335 | 325M |
| RoBERTa-wwm-ext | 72.6 / 89.4 | 85.6 / 92.0 | 78.8 | 95.6 | 86.4 | 85.0 | 85.675 | 102M |
| RBTL3 | 63.3 / 83.4 | 77.2 / 85.6 | 74.0 | 94.2 | 85.1 | 83.6 | 80.800 | 61M (59.8%) |
| RBT3 | 62.2 / 81.8 | 75.0 / 83.9 | 72.3 | 92.8 | 85.1 | 83.3 | 79.550 | 38M (37.3%) |

Relative performance compared to RoBERTa-wwm-ext:

| Model | CMRC 2018 | DRCD | XNLI | ChnSentiCorp | LCQMC | BQ Corpus | Average | Classification Average |
|:------|:---------:|:----:|:----:|:------------:|:-----:|:---------:|:-------:|:----------------------:|
| RoBERTa-wwm-ext-large | 102.2% / 101.3% | 104.7% / 102.7% | 103.0% | 100.2% | 100.7% | 100.9% | 101.9% | 101.2% |
| RoBERTa-wwm-ext | 100% / 100% | 100% / 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| RBTL3 | 87.2% / 93.3% | 90.2% / 93.0% | 93.9% | 98.5% | 98.5% | 98.4% | 94.3% | 97.35% |
| RBT3 | 85.7% / 91.5% | 87.6% / 91.2% | 91.8% | 97.1% | 98.5% | 98.0% | 92.9% | 96.35% |

Key observations:
- Small models (RBT3, RBTL3) retain a surprisingly high percentage of performance despite having far fewer parameters
- Classification tasks see less performance degradation than more complex MRC tasks
- RBTL3 (based on large architecture with 3 layers) outperforms RBT3 (based on base architecture with 3 layers)

Sources: [README.md:381-407](), [README_EN.md:343-370]()

## Performance Trends and Analysis

```mermaid
graph TD
    subgraph "Performance Patterns by Task Type"
        direction TB
        MRC["Machine Reading Comprehension<br>(Complex, Context-Heavy)"]
        NLI["Natural Language Inference<br>(Medium Complexity)"]
        CLAS["Classification/Matching<br>(Lower Complexity)"]
        
        MRC --> MH["High Gain from:<br>- Larger Models<br>- Whole Word Masking<br>- Extended Data"]
        NLI --> MM["Medium Gain from:<br>- Larger Models<br>- Whole Word Masking"]
        CLAS --> ML["Lower Gain from:<br>- Model Variations<br>- More Similar Performance"]
    end
```

Based on the evaluation results, several performance patterns emerge:

1. **Task Complexity Impact**: 
   - Complex tasks like machine reading comprehension show much larger performance gaps between different model variants
   - Simpler classification tasks show smaller performance differences between models

2. **Model Size Effects**:
   - RoBERTa-wwm-ext-large consistently outperforms other models across all tasks
   - Performance gains from larger models are more pronounced in complex tasks

3. **Whole Word Masking Benefits**:
   - WWM variants consistently outperform their non-WWM counterparts
   - The benefit is most noticeable in reading comprehension tasks

4. **Training Data Impact**:
   - Models trained on extended data (ext suffix) perform better than those trained only on Wikipedia
   - The performance gap is more evident in domain-specific tasks

5. **Small Model Efficiency**:
   - 3-layer models (RBT3, RBTL3) retain 92-97% of base model performance on classification tasks
   - Even on complex MRC tasks, they maintain 85-93% performance with only 37-60% of the parameters

Sources: [README.md:248-407](), [README_EN.md:219-370]()

## Practical Recommendations

Based on the performance evaluation results, here are some practical recommendations for model selection:

1. **For resource-constrained environments**:
   - RBT3 provides a good balance of performance and efficiency for classification tasks
   - RBTL3 is recommended when additional performance is needed and resources permit

2. **For machine reading comprehension**:
   - RoBERTa-wwm-ext-large offers the best performance, especially on difficult examples
   - If compute resources are limited, RoBERTa-wwm-ext provides strong performance

3. **For sentiment analysis and text classification**:
   - The performance differences between models are smaller
   - BERT-wwm or BERT-wwm-ext offer a good balance of performance and efficiency

4. **For traditional Chinese text**:
   - BERT-wwm and BERT-wwm-ext perform well on traditional Chinese (DRCD dataset)
   - ERNIE is not recommended for traditional Chinese tasks (significant performance drop)

5. **For domain-specific tasks**:
   - Models with extended training data (ext suffix) generally perform better on domain-specific tasks
   - For legal domain (CJRC), RoBERTa-wwm-ext or its large variant is strongly recommended

Remember to always tune the learning rate according to the recommended values for each task, as this significantly impacts performance.

Sources: [README.md:409-416](), [README_EN.md:372-380]()

---

