<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-techreport · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to InternLM, a multilingual large language model with 104B parameters. It explains what InternLM is, its key features, technical architecture, and intended applications. For detailed information about the model architecture, see [Model Architecture](#2), and for training methodology details, see [Training Methodology](#3).

## What is InternLM?

InternLM is a state-of-the-art multilingual large language model (LLM) jointly developed by Shanghai AI Lab and SenseTime (with equal contribution), in collaboration with the Chinese University of Hong Kong, Fudan University, and Shanghai Jiao Tong University. The model contains 104 billion parameters and has been pre-trained on a massive corpus of 1.6 trillion tokens using a multi-phase progressive process, followed by fine-tuning to align with human preferences.

**Key Organizational Structure**

```mermaid
graph TB
    subgraph "Primary Development"
        ShAI["Shanghai AI Lab"]
        ST["SenseTime"]
    end
    
    subgraph "Collaborative Partners"
        CUHK["Chinese University of Hong Kong"]
        FU["Fudan University"]
        SJTU["Shanghai Jiao Tong University"]
    end
    
    ShAI --- InternLM
    ST --- InternLM
    CUHK --> InternLM
    FU --> InternLM
    SJTU --> InternLM
    
    InternLM["InternLM 104B"]
```

Sources: [README.md:3-3]()

## System Architecture Overview

InternLM consists of several interconnected components that work together to deliver a powerful language model. The system is built around a transformer-based architecture, enhanced with specialized training and evaluation capabilities.

**InternLM System Components**

```mermaid
graph TD
    subgraph "InternLM System"
        ModelArch["Model Architecture<br>(104B Parameters)"] --> Training
        Training["Training Pipeline<br>(Uniscale-LLM)"] --> Evaluation
        Evaluation["Evaluation Framework"]
    end
    
    subgraph "Data Processing"
        Corpus["1.6T Token Corpus"] --> Preprocess["Preprocessing"]
        Preprocess --> Training
    end
    
    subgraph "Benchmarking"
        Evaluation --> CompBench["Comprehensive Benchmarks<br>(MMLU, AGIEval, C-Eval, GAOKAO)"]
        Evaluation --> SpecBench["Specific Benchmarks<br>(Knowledge, Math, Coding, etc.)"]
    end
```

Sources: [README.md:12-13]()

## Key Features and Capabilities

InternLM demonstrates exceptional performance across a wide range of tasks and benchmarks:

| Feature Area | Capabilities | Benchmarks |
|--------------|--------------|------------|
| Knowledge Understanding | Comprehensive knowledge across domains | TriviaQA, NaturalQuestions |
| Reading Comprehension | Processing and understanding text | RACE |
| Mathematics | Solving complex mathematical problems | GSM8k, MATH |
| Coding | Code generation and understanding | HumanEval, MBP |
| Chinese Language | Strong Chinese language and cultural understanding | C-Eval, GAOKAO-Bench, CLUE, FewCLUE |
| Comprehensive Abilities | Performance on human-level exams | MMLU, AGIEval |

The model particularly excels at comprehensive exams designed for humans, outperforming many existing models including open-source alternatives and achieving competitive results compared to ChatGPT.

Sources: [README.md:13-13](), [README.md:71-77]()

## Training Methodology

InternLM was developed using a sophisticated training pipeline powered by the Uniscale-LLM training system, specifically designed for efficient large language model training.

**Training Pipeline**

```mermaid
flowchart LR
    data["1.6T Tokens<br>Corpus"] --> pretraining["Pre-training<br>Multi-phase Progressive"]
    pretraining --> model["InternLM Base Model"]
    model --> finetuning["Fine-tuning<br>Human Alignment"]
    finetuning --> finalmodel["InternLM 104B<br>Final Model"]
    
    UniscaleLLM["Uniscale-LLM<br>Training System"] -.-> pretraining
    UniscaleLLM -.-> finetuning
```

Sources: [README.md:13-13]()

## Evaluation Framework

InternLM undergoes rigorous evaluation across multiple benchmarks to assess its capabilities comprehensively. The evaluation framework is structured to test both general language understanding and specific capabilities.

**Evaluation Structure**

```mermaid
graph TD
    InternLM["InternLM 104B Model"] --> Eval["Evaluation Process"]
    
    subgraph "Comprehensive Benchmarks"
        Eval --> MMLU["MMLU<br>Multi-task Language Understanding"]
        Eval --> AGIEval["AGIEval<br>Human-oriented Exams"]
        Eval --> CEval["C-Eval<br>Chinese Evaluation Suite"]
        Eval --> Gaokao["GAOKAO-Bench<br>Chinese College Entrance Exams"]
    end
    
    subgraph "Specific Capability Benchmarks"
        Eval --> Knowledge["Knowledge QA<br>TriviaQA, NaturalQuestions"]
        Eval --> Reading["Reading Comprehension<br>RACE"]
        Eval --> ChineseUnd["Chinese Understanding<br>CLUE, FewCLUE"]
        Eval --> Mathematics["Mathematics<br>GSM8k, MATH"]
        Eval --> CodingSkills["Coding<br>HumanEval, MBP"]
    end
```

Sources: [README.md:23-77]()

### Comprehensive Exams Performance

InternLM has been extensively tested on four major comprehensive exam benchmarks:

1. **MMLU**: A multi-task benchmark based on US exams, covering mathematics, science, humanities, and social sciences
2. **AGIEval**: A benchmark of human-oriented exams from both China and the US, including professional qualification exams
3. **C-Eval**: A comprehensive Chinese language benchmark with 14,000 questions across 52 subjects
4. **GAOKAO-Bench**: A benchmark based on Chinese college entrance exams with various question types

These benchmarks serve as important indicators of the model's general capabilities and human-level reasoning abilities. For detailed results on these benchmarks, see [Evaluation Framework](#4).

Sources: [README.md:26-44]()

## Intended Applications

Based on its capabilities, InternLM is well-suited for a variety of applications:

1. **Multilingual Natural Language Processing**: Particularly strong in both English and Chinese language tasks
2. **Educational Assistance**: Given its performance on academic benchmarks
3. **Knowledge-intensive Applications**: Leveraging its strong performance on knowledge understanding
4. **Code Generation and Programming Support**: Demonstrated by its coding benchmark results
5. **Mathematical Problem Solving**: Shown by performance on math-specific benchmarks
6. **Chinese-oriented Language Applications**: Particularly suitable given its strong Chinese language understanding

InternLM represents a significant advancement in multilingual language models, offering a powerful foundation for various natural language processing applications across multiple domains and languages.

Sources: [README.md:13-13]()

## Technical Resources

A detailed technical report is available that provides comprehensive information about InternLM's architecture, training process, and evaluation results. For more in-depth technical details, see [Technical Resources](#6).

Sources: [README.md:5-5](), [README.md:79-81]()

---

