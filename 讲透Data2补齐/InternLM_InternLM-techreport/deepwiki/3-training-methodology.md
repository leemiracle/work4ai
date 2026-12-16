<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-techreport · page 3 Training Methodology · fetched 2026-11-22 -->

# Training Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM.pdf](InternLM.pdf)
- [README.md](README.md)

</details>



This document outlines the comprehensive training process used to develop the InternLM model. It covers the pre-training methodology, alignment fine-tuning approach, and the Uniscale-LLM training system that enables efficient large language model training. For details about the model architecture itself, see [Model Architecture](#2).

## Overview of Training Process

InternLM was trained using a sophisticated multi-phase approach that combines large-scale pre-training with careful alignment fine-tuning. The entire training process involves processing 1.6 trillion tokens through the custom-built Uniscale-LLM training system, resulting in a 104B parameter multilingual language model with state-of-the-art capabilities.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        direction LR
        data["Data Collection & Processing"] --> pretraining["Pre-training Phase"]
        pretraining --> alignment["Alignment Fine-tuning"]
        alignment --> evaluation["Model Evaluation"]
    end
    
    subgraph "Uniscale-LLM System"
        direction TB
        distributed["Distributed Training Infrastructure"] --- optimizer["Optimized Parameter Management"]
        optimizer --- scheduling["Efficient Scheduling"]
    end
    
    Uniscale-LLM --- pretraining
    Uniscale-LLM --- alignment
```

Sources: [README.md:12-13](/)

## Pre-training Corpus

InternLM was pre-trained on a diverse multilingual corpus comprising 1.6 trillion tokens. The corpus was carefully curated to ensure high-quality training data across multiple domains and languages, with a particular emphasis on both English and Chinese content to support the model's multilingual capabilities.

### Data Composition

The training corpus was designed to include a wide range of knowledge domains:

- Academic and scientific literature
- General knowledge resources
- Mathematical and reasoning content
- Programming and code samples
- Multilingual text with strong Chinese representation

Sources: [README.md:13](/)

## Multi-phase Progressive Training

InternLM employs a multi-phase progressive training process that gradually builds the model's capabilities. This approach allows for more efficient and effective training compared to single-phase training methods.

```mermaid
flowchart TB
    subgraph "Progressive Training Process"
        direction TB
        init["Initial Training Phase"] --> intermediate["Intermediate Training Phase"]
        intermediate --> advanced["Advanced Training Phase"]
    end
    
    subgraph "Per-Phase Optimizations"
        direction LR
        batch["Batch Size Adjustments"] --- lr["Learning Rate Schedules"]
        lr --- tokenization["Tokenization Strategies"]
    end
    
    init --- batch
    intermediate --- lr
    advanced --- tokenization
```

Each phase of the training process focuses on different aspects of model capability development, with carefully tuned hyperparameters optimized for that particular stage.

Sources: [README.md:13](/)

## Uniscale-LLM Training System

To efficiently train a 104B parameter model, the InternLM team developed a specialized training system called Uniscale-LLM. This system addresses the computational challenges inherent in training large language models at scale.

### System Architecture

```mermaid
flowchart TB
    subgraph "Uniscale-LLM System"
        direction TB
        data["Data Pipeline"] --> training["Training Controller"]
        training --> distributed["Distributed Execution"]
        distributed --> checkpoint["Checkpoint Management"]
        
        subgraph "Optimization Components"
            direction LR
            memory["Memory Optimization"] --- parallel["Parallelism Strategies"]
            parallel --- communication["Communication Optimizations"]
        end
    end
    
    distributed --- memory
```

The Uniscale-LLM system is designed to scale efficiently across large computational clusters, with specialized components for handling distributed training, memory optimization, and communication between nodes.

Sources: [README.md:13](/)

## Human Preference Alignment

After pre-training, InternLM underwent a fine-tuning process to align its outputs with human preferences. This process is crucial for ensuring the model produces helpful, harmless, and honest responses.

### Alignment Methodology

The alignment process involves:

1. **Supervised Fine-Tuning (SFT)**: Training the model on demonstrations of desired behavior
2. **Preference Optimization**: Further refining the model based on human preference data
3. **Safety Alignment**: Special emphasis on ensuring responsible outputs

```mermaid
flowchart LR
    subgraph "Alignment Pipeline"
        direction LR
        pretrained["Pre-trained Model"] --> sft["Supervised Fine-Tuning"]
        sft --> preference["Preference Optimization"]
        preference --> safety["Safety Alignment"]
        safety --> final["Aligned Model"]
    end
    
    subgraph "Feedback Mechanisms"
        direction TB
        human["Human Feedback"] --- automated["Automated Evaluations"]
        automated --- criteria["Alignment Criteria"]
    end
    
    human --- sft
    human --- preference
    criteria --- safety
```

The alignment process transforms the raw capabilities of the pre-trained model into a system that can effectively interact with users while maintaining appropriate boundaries and helpfulness.

Sources: [README.md:13](/)

## Training Infrastructure

Training InternLM required substantial computational resources and infrastructure optimization. The 104B parameter model leveraged a large-scale distributed training environment with specially configured hardware.

### Hardware Configuration

The training infrastructure likely included:

- Multiple GPU/TPU clusters
- High-bandwidth interconnects for efficient parameter synchronization
- Optimized storage systems for handling the massive training corpus
- Checkpoint management systems for training resilience

Sources: [README.md:13](/)

## Training Performance Characteristics

The training methodology for InternLM resulted in strong performance across a wide range of benchmarks, demonstrating the effectiveness of the training approach:

| Capability Area | Performance Highlights |
|-----------------|------------------------|
| Knowledge Understanding | Strong results on TriviaQA and NaturalQuestions |
| Reading Comprehension | High performance on RACE benchmark |
| Mathematics | Effective reasoning on GSM8k and MATH |
| Coding | Strong capabilities on HumanEval and MBP |
| Chinese Understanding | Excellent results on C-Eval, CLUE, and FewCLUE |
| Comprehensive Exams | Outstanding performance on MMLU, AGIEval, C-Eval, and GAOKAO-Bench |

The multi-phase progressive training approach, combined with careful human alignment, produced a model that demonstrates well-rounded capabilities across diverse knowledge domains and tasks, with particular strength in Chinese language understanding.

Sources: [README.md:12-13](/) [README.md:46-67](/), [README.md:70-78](/)

## Conclusion

The training methodology for InternLM represents a significant advancement in large language model development. The combination of:

1. A large, diverse 1.6T token corpus
2. Multi-phase progressive training approach
3. Custom Uniscale-LLM training system
4. Careful human preference alignment

resulted in a 104B parameter model with state-of-the-art performance across multiple benchmarks and strong multilingual capabilities, particularly for Chinese language understanding and generation.

Sources: [README.md:11-13](/)

---

