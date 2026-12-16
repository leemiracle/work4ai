<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/understand-r1-zero · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [understand-r1-zero.pdf](understand-r1-zero.pdf)

</details>



This document provides an introduction to the Understand-R1-Zero project, a technical implementation and analysis of R1-Zero-like training for large language models (LLMs). The repository focuses on critically examining the core components of R1-Zero training: base models and reinforcement learning algorithms, with the goal of understanding what makes this training method effective.

For specific details about terminology such as R1-Zero, GRPO, Dr. GRPO, and the "Aha moment", see [Key Concepts and Terminology](#1.1).

## Project Purpose and Scope

The Understand-R1-Zero project implements a research framework for training and evaluating mathematical reasoning capabilities in language models using reinforcement learning techniques. The framework is built on the [Oat](https://github.com/sail-sg/oat) LLM alignment platform and extends it with specific components for mathematical reasoning.

The project addresses several key research questions:
- What role do base models play in the success of R1-Zero training?
- How does the reinforcement learning algorithm affect the training dynamics?
- Is there an "Aha moment" during training where models suddenly improve?
- What is the most efficient recipe for implementing R1-Zero-like training?

Sources: [README.md:1-98]()

## System Architecture

The Understand-R1-Zero system consists of four primary subsystems that work together to train, evaluate, analyze, and deploy mathematical reasoning models.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Core Systems"
        Training["Training System (train_zero_math.py)"]
        Evaluation["Evaluation System (evaluate_model.py)"]
        Analysis["Analysis System (sr_detection.py, answering_ability.py)"]
        Deployment["Deployment System (deploy_dpsk/serving.sh)"]
    end
    
    subgraph "Models"
        QwenMath["Qwen Math Models"]
        Llama["Llama Models"]
        DeepSeek["DeepSeek Models"]
    end
    
    subgraph "Key Components"
        DRGRPO["Dr. GRPO Algorithm"]
        MathOracle["MATHOracle"]
        PromptTemplates["Prompt Templates (r1, qwen_math)"]
    end
    
    Training --> QwenMath
    Training --> Llama
    Training --> DeepSeek
    
    Training --> DRGRPO
    Training --> MathOracle
    Training --> PromptTemplates
    
    Evaluation --> QwenMath
    Evaluation --> Llama
    Evaluation --> DeepSeek
    
    Analysis --> Evaluation
    
    Deployment --> DeepSeek
```

Sources: [train_zero_math.py](), [evaluate_model.py](), [sr_detection.py](), [answering_ability.py](), [deploy_dpsk/serving.sh]()

### Training System Architecture

The Training System is the core component of the repository, responsible for implementing R1-Zero-like training using reinforcement learning.

```mermaid
flowchart LR
    subgraph "Dataset"
        PDL["./datasets/train/math_*"]
    end
    
    subgraph "Templates"
        R1["R1 Template"]
        QMath["Qwen Math Template"]
    end
    
    subgraph "train_zero_math.py"
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        MATHO["MATHOracle"]
    end
    
    subgraph "RL Algorithms"
        DRGRPO["Dr. GRPO (unbiased)"]
        GRPO["GRPO (standard)"]
    end
    
    subgraph "Target Models"
        QM15["Qwen2.5-Math-1.5B"]
        QM7["Qwen2.5-Math-7B"]
        L32["Llama-3.2-3B"]
        DSK["DeepSeek-V3-Base"]
    end
    
    PDL --> ZML
    Templates --> ZML
    
    ZML --> DRGRPO
    ZML --> GRPO
    
    ZMA --> MATHO
    
    DRGRPO --> QM15
    DRGRPO --> QM7
    DRGRPO --> L32
    DRGRPO --> DSK
    
    GRPO --> QM15
    GRPO --> QM7
    GRPO --> L32
    GRPO --> DSK
```

Sources: [train_zero_math.py]()

## Core Components

### ZeroMathLearner and ZeroMathActor

The `ZeroMathLearner` and `ZeroMathActor` classes form the backbone of the training system. These components extend the Oat framework to implement reinforcement learning for mathematical reasoning.

```mermaid
graph TD
    subgraph "train_zero_math.py"
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        PPO["PPO Training Loop"]
        TEMP["Template Factory"]
    end
    
    subgraph "Oracle System"
        MO["MATHOracle"]
        RWF["Reward Functions"]
    end
    
    subgraph "Reward Functions"
        BRF["boxed_reward_fn"]
        ARF["answer_tag_reward_fn"]
    end
    
    subgraph "Math Verification"
        MG["math_grader.py"]
        GRADE["grade function"]
        NORM["normalization functions"]
        COMP["comparison functions"]
    end
    
    ZMA -->|"step() calls"| MO
    MO -->|"uses"| RWF
    RWF -->|"implements"| BRF
    RWF -->|"implements"| ARF
    MO -->|"calls"| MG
    MG -->|"contains"| GRADE
    GRADE -->|"uses"| NORM
    GRADE -->|"uses"| COMP
    
    ZML -->|"updates"| ZMA
    ZML -->|"runs"| PPO
    ZMA -->|"uses"| TEMP
```

Sources: [train_zero_math.py]()

### MATHOracle and Reward Functions

The `MATHOracle` component evaluates mathematical solutions and provides rewards for the reinforcement learning loop. It uses specialized comparison techniques to determine if a model's answer is correct.

When presented with a model-generated solution, the MATHOracle:
1. Extracts the final answer
2. Normalizes and compares it to the reference solution
3. Calculates a reward based on correctness

Sources: [train_zero_math.py]()

### GRPO vs. Dr. GRPO Algorithm

The repository implements two key reinforcement learning algorithms:

1. **GRPO (Guided Reinforcement via Policy Optimization)**: The standard algorithm used in R1-Zero-like training
2. **Dr. GRPO (GRPO Done Right)**: An improved version that removes length and difficulty bias from the standard GRPO

The key innovation in Dr. GRPO is its approach to handling token efficiency while maintaining reasoning performance.

| Algorithm | Characteristics | Bias Handling |
|-----------|----------------|---------------|
| GRPO | Standard implementation | May have length and difficulty bias |
| Dr. GRPO | Improved implementation | Removes length and difficulty bias |

Sources: [README.md:65-70]()

### Prompt Templates

The system supports different prompt templates that guide the model's reasoning process:

1. **R1 Template**: Mimics the original R1-Zero template
2. **Qwen Math Template**: Optimized for Qwen2.5-Math models

The choice of template significantly impacts training dynamics and model performance.

Sources: [train_zero_math.py](), [README.md:72-77]()

## Evaluation and Analysis

### Evaluation System

The evaluation system measures model performance on various mathematical reasoning benchmarks.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        EM["evaluate_model.py"]
        ED["./datasets/evaluation_suite"]
        ES["Evaluation Splits"]
    end
    
    subgraph "Evaluation Datasets"
        AIME["AIME"]
        AMC["AMC"]
        MATH["MATH"]
        MINERVA["Minerva"]
        OLYMPIAD["Olympiad Bench"]
    end
    
    ED --> ES
    ES --> EM
    
    AIME --> ES
    AMC --> ES
    MATH --> ES
    MINERVA --> ES
    OLYMPIAD --> ES
    
    EM -->|"Performance Metrics"| Results["Benchmark Results"]
```

Sources: [evaluate_model.py](), [README.md:91-92]()

### Analysis Tools

The repository includes specialized tools for analyzing model outputs:

1. **Self-reflection detection** (`sr_detection.py`): Detects when models perform self-reflection
2. **Answering ability analysis** (`answering_ability.py`): Analyzes models' attempts to answer questions
3. **Keyword counting** (`keyword_count.py`): Analyzes the frequency of specific keywords in model responses

Sources: [sr_detection.py](), [answering_ability.py](), [keyword_count.py]()

## Key Findings

The Understand-R1-Zero project has yielded several important findings about R1-Zero-like training:

### On Base Models

1. Some base models like DeepSeek-V3-Base already exhibit the "Aha moment" without special training
2. Qwen2.5 base models demonstrate strong reasoning capabilities even without prompt templates, with average benchmark scores improving by ~60% compared to traditional 4-shot prompting

Sources: [README.md:49-62]()

### On Reinforcement Learning

1. The standard GRPO algorithm leads to biased optimization
2. Dr. GRPO (GRPO Done Right) improves token efficiency while maintaining reasoning performance
3. The template and question set jointly affect the RL dynamics:
   - For Qwen2.5-Math-1.5B, a mismatched template (e.g., R1 template) destroys reasoning capabilities before RL reconstructs it
   - A small, out-of-distribution question set can induce reasoning ability by reinforcing correct reasoning behaviors
4. Domain-specific pretraining improves the RL ceiling

Sources: [README.md:64-83]()

## Usage and Deployment

### Training Process

The repository provides a comprehensive training script (`train_zero_math.py`) that can be customized with various parameters:

```bash
python train_zero_math.py \
    --critic_type drgrpo \
    --gpus 8 \
    --pretrain Qwen/Qwen2.5-Math-1.5B \
    --prompt_template r1 \
    --prompt_data ./datasets/train/math_12k
```

Sources: [README.md:111-169]()

### Evaluation Process

Models can be evaluated using the evaluation script:

```bash
python evaluate_model.py --model_name sail/Qwen2.5-Math-7B-Oat-Zero
```

Sources: [README.md:173-184]()

### Deployment System

The repository includes scripts for deploying DeepSeek models on a Kubernetes cluster:

```mermaid
flowchart LR
    subgraph "Deployment Process"
        SS["serving.sh"]
        KUB["Kubernetes Cluster"]
        SGL["SGLang Docker Image"]
    end
    
    subgraph "Configuration"
        TP["Tensor Parallelism"]
        DIST["Distributed Initialization"]
    end
    
    SS -->|"Launches"| KUB
    KUB -->|"Runs"| SGL
    
    SS -->|"Configures"| TP
    SS -->|"Configures"| DIST
    
    SGL -->|"Serves"| API["OpenAI-compatible API"]
```

Sources: [deploy_dpsk/serving.sh](), [README.md:188-219]()

## Conclusion

The Understand-R1-Zero project provides a comprehensive framework for implementing and analyzing R1-Zero-like training. Through critical examination of base models and reinforcement learning algorithms, the project offers insights into what makes this training approach effective and how it can be optimized.

The project's minimalist recipe for R1-Zero-like training — using Qwen2.5-Math-7B with Dr. GRPO on MATH level 3-5 questions and the Qwen-Math template — achieves state-of-the-art performance with only 27 hours of compute on 8 A100 GPUs.

For detailed information on specific components, please refer to the dedicated wiki pages.

Sources: [README.md:86-92]()

---

