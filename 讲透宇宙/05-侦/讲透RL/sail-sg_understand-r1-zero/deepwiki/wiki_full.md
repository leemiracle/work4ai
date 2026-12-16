# Page: Overview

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

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/deepseek-base-aha.png](assets/deepseek-base-aha.png)
- [assets/drgrpo.png](assets/drgrpo.png)
- [understand-r1-zero.pdf](understand-r1-zero.pdf)

</details>



This page explains the fundamental concepts and terminology used throughout the Understand-R1-Zero project. It provides definitions for key terms such as R1-Zero, GRPO, Dr. GRPO, and the "Aha moment" concept, which are essential for understanding the research approach and implementation. For information about the training system architecture, see [Training System Architecture](#2).

## Core Concepts

### R1-Zero Training

R1-Zero training refers to a reinforcement learning approach for language models that focuses on improving mathematical reasoning capabilities without relying on human demonstrations or explicit supervision. The approach uses a reward function based on the correctness of mathematical solutions to guide the model's learning process.

Key characteristics of R1-Zero training:
- Uses reinforcement learning with a mathematical oracle for evaluation
- Employs specific prompt templates to guide reasoning
- Aims to induce reasoning capabilities in base language models
- Often claimed to produce an "Aha moment" during training

```mermaid
flowchart LR
    subgraph "R1-Zero Training Process"
        BaseModel["Base Model"] --> RLHF["RL Training Phase"]
        RLHF --> EnhancedModel["Enhanced Reasoning Model"]
        MathOracle["MATHOracle"] --> |"Provides rewards"| RLHF
        Templates["Prompt Templates"] --> |"Structures reasoning"| RLHF
    end
    
    subgraph "Implemented Components"
        ZML["ZeroMathLearner"] 
        ZMA["ZeroMathActor"]
        MO["MATHOracle class"]
        DRGRPO["Dr. GRPO Algorithm"]
    end
    
    RLHF -.-> ZML
    MathOracle -.-> MO
    Templates -.-> |"TemplateFactory"| ZMA
```

Sources: [README.md:49-56](), [train_zero_math.py]()

### GRPO and Dr. GRPO

**GRPO (Generalized Reinforcement from Policy Optimization)** is a reinforcement learning algorithm used in R1-Zero-like training. However, research in this project found that GRPO leads to biased optimization, specifically length and difficulty bias that can affect the quality of mathematical reasoning.

**Dr. GRPO (GRPO Done Right)** is an improved version of GRPO that removes these biases while maintaining reasoning performance. It specifically improves token efficiency and produces more reliable results.

Key differences between GRPO and Dr. GRPO:

| Feature | GRPO | Dr. GRPO |
|---------|------|----------|
| Length bias | Present | Removed |
| Difficulty bias | Present | Removed |
| Token efficiency | Lower | Higher |
| Implementation | Uses standard policy gradients | Uses modified gradients |

```mermaid
flowchart TD
    subgraph "Algorithm Comparison"
        direction LR
        GRPO["GRPO Algorithm"]
        DRGRPO["Dr. GRPO Algorithm"]
    end
    
    subgraph "Biases Present in GRPO"
        LengthBias["Length Bias"]
        DifficultyBias["Difficulty Bias"]
    end
    
    subgraph "Implementation Components"
        CriticType["--critic_type parameter"]
        CriticType --> |"grpo"| GRPO
        CriticType --> |"drgrpo"| DRGRPO
    end
    
    GRPO --> LengthBias
    GRPO --> DifficultyBias
    DRGRPO --> |"removes"| LengthBias
    DRGRPO --> |"removes"| DifficultyBias
```

Sources: [README.md:64-70](), [train_zero_math.py:120-123]()

### The "Aha Moment"

The "Aha moment" refers to a hypothesized phenomenon where language models suddenly demonstrate significantly improved reasoning capabilities during R1-Zero-like training. It's characterized by a sharp increase in performance metrics after a certain point in training.

However, a key finding of this research is that the "Aha moment" may not actually exist as commonly described. The research suggests that:

1. Some base models like DeepSeek-V3-Base already exhibit "Aha moment"-like capabilities
2. What appears as an "Aha moment" may actually be the reconstruction of reasoning capabilities after they're initially disrupted by mismatched templates
3. The apparent sudden improvement might be an artifact of the evaluation metrics rather than a fundamental shift in model capabilities

```mermaid
flowchart LR
    subgraph "Traditional Aha Moment Theory"
        T1["Initial Training"] --> |"gradual improvement"| T2["Aha Moment"] 
        T2 --> |"sudden performance jump"| T3["High Performance"]
    end
    
    subgraph "Research Findings"
        R1["Base Model\n(e.g., DeepSeek-V3-Base)"] --> |"already has capabilities"| R2["No Sudden Emergence Required"]
        
        M1["Mismatched Template\n(e.g., R1 for Qwen)"] --> |"disrupts"| M2["Initial Capabilities"]
        M2 --> |"reconstructs"| M3["Recovered Capabilities"]
    end
```

Sources: [README.md:52-56](), [README.md:71-77]()

## Key Components and Systems

### Math Oracle and Reward Functions

The Math Oracle is a core component that evaluates mathematical solutions and provides rewards during training. It uses various comparison functions to determine the correctness of answers.

```mermaid
flowchart TD
    subgraph "Math Oracle System"
        MO["MATHOracle"] --> |"uses"| RFs["Reward Functions"]
        RFs --> BRF["boxed_reward_fn"]
        RFs --> ARF["answer_tag_reward_fn"]
        MO --> |"calls"| MG["math_grader.py"]
        MG --> |"contains"| GRADE["grade function"]
        GRADE --> |"uses"| NORM["normalization functions"]
        GRADE --> |"uses"| COMP["comparison functions"]
    end
    
    subgraph "Integration in Training"
        ZMA["ZeroMathActor"] -->|"step() calls"| MO
        MO -->|"returns reward"| ZMA
    end
```

Sources: [train_zero_math.py:136-137]()

### Prompt Templates

Prompt templates structure the way problems are presented to the model during training and inference. The project investigates how different templates affect performance:

- **R1 template**: Used in the original R1-Zero approach
- **Qwen Math template**: A template better suited for Qwen models

The research found that template choice significantly impacts training dynamics:
- Mismatched templates (e.g., R1 template with Qwen models) can initially degrade performance before RL reconstructs reasoning capabilities
- Templates that align with a model's pretraining distribution lead to more efficient learning

```mermaid
flowchart LR
    subgraph "Template System"
        TF["TemplateFactory"] --> R1T["R1 Template"]
        TF --> QMT["Qwen Math Template"]
    end
    
    subgraph "Integration in Pipeline"
        CMD["--prompt_template parameter"] --> |"r1"| R1T
        CMD --> |"qwen_math"| QMT
        TF --> |"used by"| ZMA["ZeroMathActor"]
        ZMA --> |"formats prompts"| Model["Model Input"]
    end
```

Sources: [README.md:72-77](), [train_zero_math.py:138-139]()

## Training Dynamics and Performance Metrics

### Base Model Capabilities

An important finding is that base models already possess significant reasoning capabilities:

- DeepSeek-V3-Base exhibits "Aha moment"-like characteristics without special training
- Qwen2.5 base models demonstrate strong reasoning even without prompt templates
- Domain-specific pretraining (like mathematical knowledge) improves the ceiling of what can be achieved with RL

```mermaid
flowchart TD
    subgraph "Base Model Capabilities"
        DPK["DeepSeek-V3-Base"] --> |"already exhibits"| AHA["Aha-like Capabilities"]
        QWN["Qwen2.5 Base"] --> |"shows"| RCB["Strong Reasoning\nWithout Templates"]
        LLA["Llama with Math\nKnowledge"] --> |"enables"| RLP["Higher RL Ceiling"]
    end
    
    subgraph "Performance Effects"
        PRETRN["Domain-Specific\nPretraining"] --> |"improves"| CEILING["RL Performance\nCeiling"]
        TEMPLATE["Template Choice"] --> |"affects"| DYNAMICS["Training Dynamics"]
    end
```

Sources: [README.md:52-62](), [README.md:79-83]()

### Minimalist R1-Zero Recipe

Based on the research findings, the project proposes a minimalist recipe for effective R1-Zero-like training:

1. Start with a capable base model (e.g., Qwen2.5-Math-7B)
2. Use Dr. GRPO algorithm to avoid biases
3. Train on appropriate difficulty level (MATH level 3-5)
4. Use a template that matches the model's pretraining distribution

This approach achieved state-of-the-art performance with relatively modest compute requirements (27 hours on 8× A100 GPUs).

```mermaid
flowchart LR
    subgraph "Optimal R1-Zero Recipe"
        BASE["Qwen2.5-Math-7B\nBase Model"] --> ALGO["Dr. GRPO Algorithm"]
        ALGO --> DATA["MATH Level 3-5\nQuestions"]
        DATA --> TEMP["Qwen-Math Template"]
        TEMP --> OUTPUT["State-of-the-art\nPerformance"]
    end
    
    subgraph "Implementation"
        CMD1["--pretrain Qwen/Qwen2.5-Math-7B"] -.-> BASE
        CMD2["--critic_type drgrpo"] -.-> ALGO
        CMD3["--prompt_data ./datasets/train/math_*"] -.-> DATA
        CMD4["--prompt_template qwen_math"] -.-> TEMP
    end
```

Sources: [README.md:86-92](), [train_zero_math.py:118-168]()

## Implementation Details

### Key Classes and Functions

The implementation of these concepts in code revolves around several key classes:

| Class/Component | Purpose | Location |
|-----------------|---------|----------|
| `ZeroMathLearner` | Core class that implements the RL training loop | train_zero_math.py |
| `ZeroMathActor` | Handles interaction with the model during training | train_zero_math.py |
| `MATHOracle` | Evaluates mathematical answers and provides rewards | train_zero_math.py |
| `TemplateFactory` | Creates and manages prompt templates | train_zero_math.py |
| `Dr. GRPO` | Implementation of the improved GRPO algorithm | Specified via --critic_type parameter |

Sources: [train_zero_math.py]()

### Training Configuration

The training process can be configured with various parameters to control aspects like:

- Algorithm selection (GRPO vs Dr. GRPO)
- Base model selection
- Template choice
- Dataset selection
- Training hyperparameters

Example command for training with Dr. GRPO:

```
python train_zero_math.py --critic_type drgrpo --pretrain Qwen/Qwen2.5-Math-7B --prompt_template qwen_math
```

Sources: [README.md:115-168](), [train_zero_math.py]()

## Conclusion

The Understand-R1-Zero project provides critical insights into R1-Zero-like training approaches, challenging some commonly held assumptions about how these models improve. Key findings show that base model selection, template choice, and algorithm improvements like Dr. GRPO can significantly impact performance, often without the need for a dramatic "Aha moment" during training.

For more detailed information about the training system architecture, see [Training System Architecture](#2). To understand how to evaluate models, see [Evaluation System](#4).

---

# Page: Training System Architecture

# Training System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_zero_math.py](train_zero_math.py)
- [understand-r1-zero.pdf](understand-r1-zero.pdf)

</details>



This document provides a comprehensive overview of the R1-Zero training system architecture, focusing on the core components, their interactions, and how they work together to train mathematical reasoning capabilities in language models. For information about specific training examples and configurations, see [Training Examples and Configurations](#3).

## Overview

The training system implements a reinforcement learning approach based on the Oat (Online Alignment Toolkit) framework, customized for mathematical reasoning tasks. The system uses rule-based rewards to guide language models toward correct mathematical problem-solving patterns.

```mermaid
flowchart TB
    subgraph "Training System"
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        MO["MATHOracle"]
        PPO["PPO Training Loop"]
        TEMP["Template Factory"]
    end
    
    subgraph "Data Flow"
        MATH_DATA["Math Datasets"]
        PROMPTS["Templated Prompts"]
        RESPONSES["Model Responses"]
        REWARDS["Rewards"]
    end
    
    subgraph "Algorithms"
        DRGRPO["Dr. GRPO"]
        GRPO["GRPO"]
    end
    
    MATH_DATA --> PROMPTS
    PROMPTS --> ZMA
    ZMA --> RESPONSES
    RESPONSES --> MO
    MO --> REWARDS
    REWARDS --> ZML
    
    ZML --> PPO
    PPO --> ZMA
    
    ZMA --> TEMP
    
    ZML --> DRGRPO
    ZML --> GRPO
    
    class ZML,ZMA,MO primary;
```

Sources: [train_zero_math.py:276-387](), [train_zero_math.py:153-269](), [train_zero_math.py:79-131]()

## Core Components

### ZeroMathLearner

The `ZeroMathLearner` class extends the `PPOLearner` from Oat and serves as the central component of the training system. It's responsible for:

1. Loading and preparing datasets with templated questions
2. Managing the PPO training loop
3. Computing advantages for policy optimization (with modifications for Dr. GRPO)
4. Evaluating model performance across multiple benchmarks

```mermaid
classDiagram
    class PPOLearner {
        +_init()
        +prepare_data()
        +evaluate()
    }
    
    class ZeroMathLearner {
        +eval_dataset_dict
        +masked_aggregator
        +_init()
        +compute_monte_carlo_advantages()
        +_apply_template()
        +prepare_data()
        +eval_dataloader_collate_fn()
        +evaluate()
    }
    
    PPOLearner <|-- ZeroMathLearner
```

Sources: [train_zero_math.py:276-387]()

### ZeroMathActor

The `ZeroMathActor` class extends `PPOActor` and manages the interaction with the language model. It:

1. Controls the generation process using customized sampling parameters
2. Manages the "step" function that produces reasoning traces (trajectories)
3. Interfaces with the MATHOracle to get rewards for generated responses
4. Handles prompt templates and stopping conditions

```mermaid
classDiagram
    class PPOActor {
        +generate()
        +step()
    }
    
    class ZeroMathActor {
        +oracle: MATHOracle
        +sampling_params
        +eval_sampling_params
        +__init__()
        +step()
    }
    
    PPOActor <|-- ZeroMathActor
    ZeroMathActor --> MATHOracle
```

Sources: [train_zero_math.py:153-269]()

### MATHOracle

The `MATHOracle` class provides rule-based verification of mathematical answers and generates rewards for the reinforcement learning process. Key features:

1. Uses different reward functions based on the template type:
   - `answer_tag_reward_fn` for the R1 template
   - `boxed_reward_fn` for other templates
2. Implements reward calculation with timeouts using a multiprocessing pool
3. Provides methods for both reward generation and comparison for evaluation

```mermaid
flowchart TB
    MO["MATHOracle"]
    BRF["boxed_reward_fn"]
    ARF["answer_tag_reward_fn"]
    MP["Multiprocessing Pool"]
    
    subgraph "Input/Output"
        RESPS["Model Responses"]
        REFS["Reference Answers"]
        RWD["Rewards"]
        INFO["Verification Info"]
    end
    
    MO --> BRF
    MO --> ARF
    MO --> MP
    
    RESPS --> MO
    REFS --> MO
    MO --> RWD
    MO --> INFO
```

Sources: [train_zero_math.py:79-131](), [understand-r1-zero/math_grader.py]()

## Template Factory and Prompting

The system uses different prompt templates to structure the input for the model:

| Template | Description | Function |
|----------|-------------|----------|
| `qwen_math` | Instructs model to reason step-by-step and put the final answer in \boxed{} | `apply_qwen_math_template` |
| `r1` | Conversation format with `<think>` and `<answer>` tags | `apply_r1_template` |
| `no` | No special formatting | `apply_no_template` |

```mermaid
flowchart TB
    TF["Template Factory"]
    QMT["apply_qwen_math_template"]
    R1T["apply_r1_template"]
    NOT["apply_no_template"]
    
    subgraph "Templates"
        QWEN["Qwen Math Template"]
        R1["R1 Template"]
        NO["No Template"]
    end
    
    TF --> QMT
    TF --> R1T
    TF --> NOT
    
    QMT --> QWEN
    R1T --> R1
    NOT --> NO
```

Sources: [train_zero_math.py:45-70]()

## Dr. GRPO Algorithm

The system implements "Dr. GRPO" (GRPO Done Right), a modified version of GRPO that removes length and difficulty bias. Key modifications:

1. **Length Bias Removal**: Uses masked_sum with a constant normalizer instead of masked_mean
   ```python
   self.masked_aggregator = (
      functools.partial(masked_sum, constant_normalizer=args.generate_max_length)
      if args.critic_type == "drgrpo"
      else masked_mean
   )
   ```

2. **Difficulty Bias Removal**: Computes Monte Carlo advantages without dividing by standard deviation
   ```python
   if self.args.critic_type == "grpo":
      # Additionally normalize by std.
      std_grouped_rewards = rewards.view(-1, self.args.num_samples).std(dim=1)
      std_grouped_rewards = std_grouped_rewards.repeat_interleave(
          self.args.num_samples, dim=0
      )
      advantages = advantages / (std_grouped_rewards + 1e-8)
   ```

```mermaid
flowchart TB
    subgraph "Advantage Calculation"
        MC["Monte Carlo Rewards"]
        ADV["Advantages"]
        MEAN["Mean Value Subtraction"]
        STD["Standard Deviation Normalization"]
    end
    
    subgraph "GRPO"
        GRPO_MC["compute_monte_carlo_advantages"]
        GRPO_MEAN["masked_mean"]
    end
    
    subgraph "Dr. GRPO"
        DR_MC["compute_monte_carlo_advantages (Modified)"]
        DR_SUM["masked_sum with constant_normalizer"]
    end
    
    MC --> MEAN
    MEAN --> ADV
    ADV --> STD
    
    GRPO_MC --> GRPO_MEAN
    GRPO_MC --> STD
    
    DR_MC --> DR_SUM
    DR_MC x--> STD
```

Sources: [train_zero_math.py:285-306]()

## Full Training Pipeline

The complete training pipeline integrates all components in a distributed system that leverages the Oat framework:

```mermaid
flowchart TB
    subgraph "Dataset Preparation"
        DS["Math Datasets"]
        TEMP_F["Template Factory"]
        DS_PREP["Templated Questions"]
    end
    
    subgraph "Training Components"
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        ORACLE["MATHOracle"]
        PPO["PPO Loop"]
    end
    
    subgraph "Optimization"
        DR["Dr. GRPO / GRPO"]
        OPT["Optimizer"]
        MODEL["Language Model"]
    end
    
    subgraph "Evaluation"
        EVAL["Multi-Benchmark Evaluation"]
        METRICS["Performance Metrics"]
    end
    
    DS --> TEMP_F
    TEMP_F --> DS_PREP
    DS_PREP --> ZML
    
    ZML --> PPO
    PPO --> ZMA
    ZMA --> ORACLE
    ORACLE --> ZML
    
    ZML --> DR
    DR --> OPT
    OPT --> MODEL
    MODEL --> ZMA
    
    ZML --> EVAL
    EVAL --> METRICS
    METRICS --> ZML
```

Sources: [train_zero_math.py:390-401](), [README.md:115-169]()

## Execution Flow

The training process follows these steps:

1. **Program Initialization**:
   - The system first sets up a distributed program with `ZeroMathLearner` and `ZeroMathActor`
   - Arguments are processed and validated

2. **Dataset Preparation**:
   - Math datasets are loaded and processed
   - Prompts are formatted using the selected template

3. **Training Loop**:
   - The actor generates responses (reasoning traces) for math problems
   - The oracle evaluates the responses and assigns rewards
   - The learner computes advantages using either GRPO or Dr. GRPO
   - The model is updated based on the calculated advantages

4. **Evaluation**:
   - The model is periodically evaluated on multiple math benchmarks
   - Metrics are computed and logged for different datasets
   - Average performance is tracked across benchmarks

Sources: [train_zero_math.py:390-411](), [README.md:96-169]()

## System Configuration Options

The system accepts various configuration options through the `ZeroMathArgs` class, which extends `PPOArgs`:

| Configuration | Description | Default |
|---------------|-------------|---------|
| `prompt_template` | Template for formatting prompts (`qwen_math`, `r1`, `no`) | `qwen_math` |
| `test_split` | Benchmarks to use for evaluation | `all` |
| `verifier_version` | Version of the verifier to use (`fast`, `math_verify`) | `fast` |
| `critic_type` | Type of critic to use (`grpo`, `drgrpo`) | N/A |
| Other PPO args | Learning rate, batch size, etc. | Various |

Sources: [train_zero_math.py:138-146](), [README.md:121-168]()

## Integration with Oat Framework

The training system is built on top of the Oat (Online Alignment Toolkit) framework, with custom components for mathematical reasoning:

```mermaid
flowchart TB
    subgraph "Oat Framework"
        OPL["PPOLearner"]
        OPA["PPOActor"]
        OO["OracleBase"]
        OPP["Program"]
    end
    
    subgraph "R1-Zero Components"
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        MO["MATHOracle"]
        TF["TemplateFactory"]
    end
    
    OPL --> ZML
    OPA --> ZMA
    OO --> MO
    
    ZML --> ZMA
    ZMA --> MO
    ZMA --> TF
    
    OPP --> ZML
    OPP --> ZMA
```

Sources: [train_zero_math.py:26-34](), [README.md:142-147]()

The training system architecture provides a flexible framework for applying different RL algorithms (GRPO or Dr. GRPO) to various language models, enabling efficient training of mathematical reasoning capabilities with different template formats.

---

# Page: ZeroMathActor and ZeroMathLearner

# ZeroMathActor and ZeroMathLearner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_zero_math.py](train_zero_math.py)

</details>



## Purpose and Scope

This document details the core components of the R1-Zero training system: `ZeroMathActor` and `ZeroMathLearner`. These components implement the reinforcement learning loop for training mathematical reasoning in language models. They work together to generate solution trajectories, calculate rewards based on correctness, and update model weights accordingly. For information about the reward functions and verification logic, see [Math Oracle and Reward Functions](#2.2).

## Architecture Overview

The `ZeroMathActor` and `ZeroMathLearner` classes extend the base PPO (Proximal Policy Optimization) implementation from the OpenAI Training (OAT) framework, customizing it specifically for mathematical reasoning tasks.

```mermaid
graph TD
    subgraph "Training Pipeline"
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        MO["MATHOracle"]
        Templates["Prompt Templates"]
        
        ZML -->|"updates model\nvia PPO"| ZMA
        ZMA -->|"generates solutions\nand gets rewards"| MO
        ZMA -->|"formats problems"| Templates
    end
    
    subgraph "Dr. GRPO Modifications"
        RM1["Remove Length Bias"]
        RM2["Remove Difficulty Bias"]
        
        RM1 -->|"implemented in"| ZML
        RM2 -->|"implemented in"| ZML
    end
    
    subgraph "Data Flow"
        MathProblems["Math Problem Dataset"]
        ModelGeneration["Model-generated Solutions"]
        Evaluations["Evaluation Results"]
        
        MathProblems -->|"fed to"| ZML
        ZML -->|"batched to"| ZMA
        ZMA -->|"produces"| ModelGeneration
        ModelGeneration -->|"verified by"| MO
        MO -->|"rewards to"| ZML
        ZML -->|"produces"| Evaluations
    end
```

Sources: [train_zero_math.py:153-387]()

## ZeroMathActor Implementation

`ZeroMathActor` manages the generation of solution trajectories and reward calculation for mathematical problems. It inherits from `PPOActor` and customizes it for math reasoning tasks.

### Initialization and Configuration

The actor is initialized with:
- A MATHOracle instance for reward calculation
- Sampling parameters for controlling text generation
- Template-specific stop conditions

```python
# Key constructor logic
self.oracle = MATHOracle(template=args.prompt_template, verifier_version=args.verifier_version)

# Template-specific configurations
if args.prompt_template in ["qwen_math", "no"]:
    # No explicit stopping for models that can self-terminate
    self.sampling_params.stop = None
elif args.prompt_template == "r1":
    # Stop at answer tag completion
    self.sampling_params.stop = ["</answer>"]
```

Sources: [train_zero_math.py:153-172]()

### Trajectory Generation

The core functionality is implemented in the `step` method, which:
1. Generates responses to math problems
2. Calculates rewards using the MATHOracle
3. Constructs trajectory data for PPO training

```mermaid
sequenceDiagram
    participant RL as "Training Loop"
    participant Actor as "ZeroMathActor"
    participant LLM as "Language Model"
    participant Oracle as "MATHOracle"
    
    RL->>Actor: step(prompts, formatted_prompts, references)
    Actor->>LLM: generate(formatted_prompts)
    LLM-->>Actor: outputs (text, token_ids, logprobs)
    Actor->>Oracle: get_reward(prompts, responses, references)
    Oracle-->>Actor: rewards, oracle_infos
    
    Note over Actor: Process responses and rewards
    Note over Actor: Handle truncated outputs (set zero reward)
    Note over Actor: Create TrajectoryData
    
    Actor-->>RL: trajectory_data
```

Sources: [train_zero_math.py:174-268]()

The `step` method handles several important aspects:
- Tracks generation and verification time
- Sets zero rewards for truncated outputs (exceeding max length)
- Collects metrics about rewards, formatting, and response length
- Creates structured trajectory data with dense rewards, where the final token gets the full reward

Sources: [train_zero_math.py:174-268]()

## ZeroMathLearner Implementation

`ZeroMathLearner` manages the training loop, data preparation, and evaluation process. It implements key modifications for the Dr. GRPO algorithm.

### Initialization and Data Preparation

The learner:
- Loads and processes evaluation datasets
- Applies prompt templates to input problems
- Sets up data loaders for training and evaluation

```python
# Template application
def _apply_template(self, example):
    problem = example[self.args.input_key]
    example[self.args.input_key] = TEMPLATE_FACTORY[args.prompt_template](problem)
    return example
```

Sources: [train_zero_math.py:276-351]()

### Dr. GRPO Modifications

Dr. GRPO (GRPO Done Right) contains two major modifications that remove biases:

1. **Remove length bias** - Using masked sum with a constant normalizer instead of masked mean:

```python
# Dr. GRPO Modification 1: Remove length bias
self.masked_aggregator = (
    functools.partial(masked_sum, constant_normalizer=args.generate_max_length)
    if args.critic_type == "drgrpo"
    else masked_mean
)
```

2. **Remove difficulty bias** - Computing Monte Carlo advantages without dividing by standard deviation:

```python
# In standard GRPO, advantages are normalized by std
if self.args.critic_type == "grpo":
    std_grouped_rewards = rewards.view(-1, self.args.num_samples).std(dim=1)
    std_grouped_rewards = std_grouped_rewards.repeat_interleave(
        self.args.num_samples, dim=0
    )
    advantages = advantages / (std_grouped_rewards + 1e-8)
# In Dr. GRPO, this normalization is omitted
```

Sources: [train_zero_math.py:286-306]()

### Multi-Benchmark Evaluation

The learner implements a custom `evaluate` method that:
- Runs evaluation on multiple mathematical benchmarks
- Computes and aggregates metrics for each benchmark
- Reports accuracy, score, and response length across different datasets

Sources: [train_zero_math.py:353-387]()

## Training Flow and Components Relationship

The diagram below shows the class hierarchy and relationships between the components:

```mermaid
classDiagram
    class ActorBase {
        +step()
        +generate()
    }
    
    class PPOActor {
        +step()
        +evaluate()
        +generate()
    }
    
    class ZeroMathActor {
        -oracle: MATHOracle
        -sampling_params
        +step(prompts, formatted_prompts, references)
    }
    
    class PPOLearner {
        +prepare_data()
        +train()
        +evaluate()
        +compute_monte_carlo_advantages()
    }
    
    class ZeroMathLearner {
        -eval_dataset_dict
        -masked_aggregator
        +prepare_data()
        +evaluate()
        +compute_monte_carlo_advantages()
        +_apply_template()
    }
    
    class RewardOracleBase {
        +get_reward()
    }
    
    class PreferenceOracleBase {
        +compare()
    }
    
    class MATHOracle {
        -math_reward_fn
        -mp_pool
        +get_reward()
        +compare()
    }
    
    ActorBase <|-- PPOActor
    PPOActor <|-- ZeroMathActor
    PPOLearner --|> ZeroMathLearner
    RewardOracleBase <|-- MATHOracle
    PreferenceOracleBase <|-- MATHOracle
    ZeroMathActor --> MATHOracle: uses
```

Sources: [train_zero_math.py:79-387]()

## Execution Flow

The training process is executed through the `run_zero_math_rl` function, which:
1. Defines a distributed program using the ZeroMathLearner and ZeroMathActor
2. Launches the program using OAT's launch protocol (lp)

```mermaid
flowchart TD
    Start["run_zero_math_rl()"]
    Program["get_program(learner_cls=ZeroMathLearner, actor_cls=ZeroMathActor)"]
    Launch["lp.launch(program)"]
    Training["Distributed Training"]
    
    Start --> Program
    Program --> Launch
    Launch --> Training
    
    subgraph "Training Process"
        ZML["ZeroMathLearner.train()"]
        ZMA["ZeroMathActor.step()"]
        Grad["Gradient Update"]
        Eval["ZeroMathLearner.evaluate()"]
        
        ZML -->|"Batch problems"| ZMA
        ZMA -->|"Return trajectories"| ZML
        ZML -->|"PPO loss calculation"| Grad
        Grad -->|"Model update"| ZML
        ZML -->|"Periodic evaluation"| Eval
        Eval -->|"Continue training"| ZML
    end
    
    Training --> ZML
```

Sources: [train_zero_math.py:390-411]()

## Configuration Options

Key configuration options for ZeroMathActor and ZeroMathLearner are defined in the `ZeroMathArgs` dataclass:

| Option | Description | Default |
|--------|-------------|---------|
| `prompt_template` | Template format ("qwen_math", "no", "r1") | "qwen_math" |
| `test_split` | Evaluation benchmarks to use | "all" |
| `verifier_version` | Verification method | "fast" |
| `critic_type` | PPO critic algorithm ("ppo", "grpo", "drgrpo") | - |

Additional configuration options are inherited from `PPOArgs`, including standard PPO hyperparameters.

Sources: [train_zero_math.py:138-145]()

## Template System Integration

The Actor and Learner work with different prompt templates through the `TEMPLATE_FACTORY`:

| Template | Description | Usage |
|----------|-------------|-------|
| `qwen_math` | Qwen-style prompting with boxed answers | Preferred for Qwen models |
| `r1` | R1-style prompting with think/answer tags | Works well across model types |
| `no` | No special templating | For models with specific requirements |

Each template affects both the prompt formatting and the reward function used by MATHOracle.

Sources: [train_zero_math.py:45-70]()

---

# Page: Math Oracle and Reward Functions

# Math Oracle and Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_zero_math.py](train_zero_math.py)
- [understand_r1_zero/math_grader.py](understand_r1_zero/math_grader.py)

</details>



This document explains the Math Oracle and reward functions used in the understand-r1-zero training system. These components evaluate mathematical answers generated by language models and calculate rewards during reinforcement learning training, which are critical for teaching models to solve mathematical problems correctly.

## 1. System Overview

The Math Oracle system provides rule-based verification of mathematical answers and corresponding rewards. It is implemented primarily through the `MATHOracle` class and specialized reward functions that extract answers from model responses and verify their correctness against ground truth answers.

```mermaid
flowchart TD
    subgraph "train_zero_math.py"
        ZMA["ZeroMathActor.step()"]
        PPO["PPOLearner.update()"]
    end
    
    subgraph "MATHOracle System"
        MO["MATHOracle.get_reward()"]
        RWF_BOX["boxed_reward_fn()"]
        RWF_TAG["answer_tag_reward_fn()"]
        GRADE["grade()"]
    end
    
    ZMA -->|"responses, references"| MO
    MO -->|"template='r1'"| RWF_TAG
    MO -->|"template≠'r1'"| RWF_BOX
    RWF_BOX -->|"model_answer, gt_answer"| GRADE
    RWF_TAG -->|"model_answer, gt_answer"| GRADE
    MO -->|"rewards, oracle_infos"| ZMA
    ZMA -->|"trajectory_data"| PPO
```

Sources: [train_zero_math.py:79-130](), [understand_r1_zero/math_grader.py:1006-1051]()

## 2. MATHOracle Class

The `MATHOracle` class is the central component that evaluates model responses and calculates rewards.

### 2.1 Class Structure

```mermaid
classDiagram
    class RewardOracleBase {
        +get_reward()
    }
    class PreferenceOracleBase {
        +compare()
    }
    class MATHOracle {
        -math_reward_fn
        -mp_pool
        +__init__(template, verifier_version)
        +get_reward(inputs, responses, references, batch_size)
        +compare(inputs, candidates_A, candidates_B, batch_size, return_probs, disable_tqdm)
    }
    
    RewardOracleBase <|-- MATHOracle
    PreferenceOracleBase <|-- MATHOracle
```

Sources: [train_zero_math.py:79-131]()

### 2.2 Initialization

The `MATHOracle` is initialized with two key parameters:
- `template`: Determines which reward function to use
- `verifier_version`: Controls the answer verification method

The class selects a reward function based on the template parameter:
```python
if template == "r1":
    math_reward_fn = answer_tag_reward_fn
else:
    math_reward_fn = boxed_reward_fn
```

It also creates a multiprocessing pool for parallel processing of answer verification with timeout handling.

Sources: [train_zero_math.py:82-92]()

### 2.3 Reward Calculation

The `get_reward` method calculates rewards for a batch of model responses by:
1. Processing each response-reference pair through the selected reward function
2. Using the multiprocessing pool to apply a 1-second timeout for each verification
3. Returning a tensor of rewards and metadata for each response

This method handles potential timeouts or failures gracefully, returning zero rewards for any response that cannot be properly verified.

Sources: [train_zero_math.py:94-116]()

## 3. Reward Functions

The system implements two main reward functions that handle different answer formats:

| Template | Function | Description |
|----------|----------|-------------|
| "r1" | `answer_tag_reward_fn` | Extracts answers from `<answer>` tags |
| "qwen_math" | `boxed_reward_fn` | Extracts answers from `\boxed{}` notation |
| "no" | `boxed_reward_fn` | Extracts answers from `\boxed{}` notation |

### 3.1 boxed_reward_fn

This function processes answers enclosed in LaTeX `\boxed{}` notation:

```mermaid
flowchart LR
    subgraph "boxed_reward_fn"
        A["model_response"] --> B["extract_answer()"]
        B --> C{"model_answer != None?"}
        C -->|"No"| D["Return {'formatted': false}, 0.0"]
        C -->|"Yes"| E["grade(model_answer, gt_answer, fast)"]
        E -->|"True"| F["Return {'formatted': true}, 1.0"]
        E -->|"False"| G["Return {'formatted': true}, 0.0"]
    end
```

The function:
1. Extracts the answer from `\boxed{}` notation using `extract_answer`
2. Checks if extraction was successful
3. Grades the extracted answer against the ground truth
4. Returns a reward value (1.0 for correct answers, 0.0 otherwise) and formatting status

Sources: [understand_r1_zero/math_grader.py:1006-1024]()

### 3.2 answer_tag_reward_fn

This function processes answers enclosed in HTML-like `<answer>` tags:

```mermaid
flowchart LR
    subgraph "answer_tag_reward_fn"
        A["model_response"] --> B{"Contains '</think> <answer>' and '</answer>'?"}
        B -->|"No"| C["Return {'formatted': false}, 0.0"]
        B -->|"Yes"| D["Extract text between <answer> and </answer>"]
        D --> E{"Contains '\\boxed'?"}
        E -->|"Yes"| F["extract_answer()"]
        E -->|"No"| G["Use raw text"]
        F --> H["grade(model_answer, gt_answer, fast)"]
        G --> H
        H -->|"True"| I["Return {'formatted': true}, 1.0"]
        H -->|"False"| J["Return {'formatted': true}, 0.0"]
    end
```

The function:
1. Checks if the response contains properly formatted answer tags
2. Extracts the text between the tags
3. Handles nested boxed expressions if present
4. Grades the extracted answer against the ground truth
5. Returns a reward value and formatting status

Sources: [understand_r1_zero/math_grader.py:1026-1051]()

## 4. Answer Verification Process

The answer verification process is handled by the `grade` function, which combines multiple verification methods:

```mermaid
flowchart TD
    INPUT["grade(model_answer, gt_answer, fast)"] --> MATHD["grade_answer_mathd()"]
    MATHD -->|"True"| SUCCESS["Return True"]
    MATHD -->|"False"| SYMPY["grade_answer_sympy()"]
    SYMPY -->|"True"| SUCCESS
    SYMPY -->|"False"| FAST{"fast parameter?"}
    FAST -->|"True"| FAIL["Return False"]
    FAST -->|"False"| LATEX["is_latex_equal()"]
    LATEX -->|"True"| SUCCESS
    LATEX -->|"False"| FAIL
```

Sources: [understand_r1_zero/math_grader.py:990-1003]()

### 4.1 Normalization Techniques

The verification process employs several normalization techniques to handle varying mathematical expressions:

1. **MATH Dataset Normalization** (`mathd_normalize_answer`): Standardizes expressions according to the MATH dataset conventions, handling LaTeX formatting, fractions, units, and more.

2. **Final Answer Normalization** (`normalize_final_answer`): Applies substitutions and removes extraneous text to standardize mathematical answers.

3. **Symbolic Normalization** (`_normalize`): Prepares expressions for symbolic comparison, handling special cases like tuples and integers.

Sources: [understand_r1_zero/math_grader.py:37-830]()

### 4.2 Verification Methods

Three primary verification methods are used in sequence:

1. **MATH Dataset Grading** (`grade_answer_mathd`): Direct comparison after MATH dataset normalization.

2. **Symbolic Grading** (`grade_answer_sympy`): Uses SymPy for symbolic comparison of mathematical expressions.

3. **LaTeX Equality** (`is_latex_equal`): Advanced verification using the `math_verify` library (only if `fast=False`).

The system tries each method in order, stopping when a match is found or all methods fail.

Sources: [understand_r1_zero/math_grader.py:601-981]()

## 5. Integration with Training

The Math Oracle integrates with the training system through the `ZeroMathActor` class:

```mermaid
sequenceDiagram
    participant ZML as "ZeroMathLearner"
    participant ZMA as "ZeroMathActor"
    participant MO as "MATHOracle"
    participant RWF as "Reward Functions"
    
    ZML->>ZMA: step(prompts, formatted_prompts, references)
    ZMA->>ZMA: generate(formatted_prompts)
    ZMA->>MO: get_reward(prompts, candidates, references)
    loop for each response/reference pair
        MO->>RWF: math_reward_fn(resp, ref)
        RWF->>RWF: Extract and grade answer
        RWF-->>MO: info, reward
    end
    MO-->>ZMA: rewards, oracle_infos
    ZMA->>ZMA: Create TrajectoryData with rewards
    ZMA-->>ZML: trajectory_data
    ZML->>ZML: Update model with PPO
```

Sources: [train_zero_math.py:153-269](), [train_zero_math.py:276-340]()

### 5.1 ZeroMathActor Initialization

In the `ZeroMathActor.__init__` method:
1. The Oracle is initialized with the template and verifier version
2. Generation parameters are configured based on the template type:
   - For "r1": Stops at "</answer>" tag
   - For "qwen_math"/"no": No explicit stopping (model decides when to stop)

Sources: [train_zero_math.py:153-172]()

### 5.2 Step Execution Flow

In the `ZeroMathActor.step` method:
1. The actor generates responses for given prompts
2. Responses and ground truth references are sent to the Oracle for evaluation
3. The Oracle returns rewards for each response
4. Zero rewards are assigned to incomplete outputs (where generation hit the token limit)
5. Reward information is packaged into `TrajectoryData` objects for the learner
6. Performance metrics are tracked (mean reward, formatting rate, etc.)

Sources: [train_zero_math.py:174-268]()

## 6. Conclusion

The Math Oracle and Reward Functions form a sophisticated system for evaluating mathematical responses in the understand-r1-zero project. By employing multiple normalization and verification techniques, this system can handle a wide variety of mathematical expressions and provide appropriate rewards for correct answers, which is essential for training models to perform mathematical reasoning tasks.

The ability to handle different prompt templates and answer formats makes the system flexible for training different model architectures, while the careful grading ensures that only genuinely correct answers receive rewards during training.

---

# Page: Prompt Templates

# Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train_zero_math.py](train_zero_math.py)
- [understand-r1-zero.pdf](understand-r1-zero.pdf)

</details>



This page documents the different prompt templates used in the Understand-R1-Zero codebase, their structure, implementation, and impact on model training and performance. Prompt templates are a critical component that format input questions in specific ways, influencing how models generate responses and how those responses are evaluated. For information about the reward functions used to evaluate these responses, see [Math Oracle and Reward Functions](#2.2).

## Template Types

The codebase implements three primary template types that transform raw mathematical problems into formatted prompts:

```mermaid
flowchart TD
    RawQuestion["Raw Math Question"]
    
    subgraph "Template_Factory"
        QwenMath["apply_qwen_math_template()"]
        R1["apply_r1_template()"]
        No["apply_no_template()"]
    end
    
    FormattedQwen["Qwen Math Format\n- System instruction\n- User question\n- Assistant prefix"]
    
    FormattedR1["R1 Format\n- Conversation framing\n-  and answer is enclosed within <answer> </answer> tags, respectively, i.e.,  <answer> answer here </answer>.
User: [QUESTION]
Assistant: <think>
```

This template explicitly separates the thinking process from the final answer using XML-like tags, which makes it easier to evaluate answers independently from the reasoning.

Sources: [train_zero_math.py:53-59]()

### No Template

The "No Template" option simply passes the raw question without any additional formatting:

```
[QUESTION]
```

This minimal approach can be useful for evaluating a model's inherent reasoning capabilities without any guidance from the template.

Sources: [train_zero_math.py:62-63]()

## Template Selection and Application

Templates are selected via the command-line argument `prompt_template` and applied throughout the training and evaluation pipeline:

```mermaid
graph TD
    subgraph "Template_Selection"
        Args["ZeroMathArgs.prompt_template"]
        TFactory["TEMPLATE_FACTORY Dictionary"]
    end
    
    subgraph "Application_Points"
        PData["ZeroMathLearner.prepare_data()"]
        EvalFn["ZeroMathLearner.eval_dataloader_collate_fn()"]
    end
    
    subgraph "Impact_Areas"
        Oracle["MATHOracle\nTemplate-specific reward functions"]
        
        Actor["ZeroMathActor\nTemplate-specific stopping conditions"]
    end
    
    Args --> TFactory
    TFactory --> PData
    TFactory --> EvalFn
    Args --> Oracle
    Args --> Actor
```

Sources: [train_zero_math.py:137-145](), [train_zero_math.py:310-320](), [train_zero_math.py:347-349]()

### Template Factory Implementation

Templates are registered in the `TEMPLATE_FACTORY` dictionary, which maps template names to their corresponding template functions:

| Template Name | Function |
|---------------|----------|
| "qwen_math" | `apply_qwen_math_template` |
| "r1" | `apply_r1_template` |
| "no" | `apply_no_template` |

During data preparation and evaluation, the appropriate template function is retrieved from this dictionary based on the specified template name.

Sources: [train_zero_math.py:66-70]()

## Relationship with Reward Functions

Templates are directly tied to specific reward functions that evaluate the correctness of model responses:

```mermaid
flowchart TD
    Template["Template Selection"]
    
    subgraph "MATHOracle"
        RFSelect["Reward Function Selection"]
        R1Reward["answer_tag_reward_fn\nEvaluates <answer> tags"]
        BoxedReward["boxed_reward_fn\nEvaluates \\boxed{} notation"]
    end
    
    Template -->|"if r1"| R1Reward
    Template -->|"if qwen_math/no"| BoxedReward
    RFSelect --> R1Reward
    RFSelect --> BoxedReward
```

The `MATHOracle` class selects the appropriate reward function based on the template:
- R1 template uses `answer_tag_reward_fn`, which extracts and evaluates answers from the `<answer>` tags
- Other templates use `boxed_reward_fn`, which evaluates answers in the `\boxed{}` notation

This coupling ensures that responses are evaluated correctly according to the format they were generated in.

Sources: [train_zero_math.py:79-92]()

## Impact on Generation and Stopping

Different templates require different generation stopping strategies:

| Template | Stopping Behavior | Rationale |
|----------|-------------------|-----------|
| qwen_math | No external stop conditions | Qwen models naturally stop generation |
| no | No external stop conditions | Let model decide when to stop |
| r1 | Stop at "</answer>" | Ensures complete answer with specific tag |

The `ZeroMathActor` configures these stopping conditions based on the template selected, which affects how model responses are generated and truncated.

Sources: [train_zero_math.py:161-172]()

## Template Impact on Model Performance

The choice of template significantly affects model performance and training dynamics:

```mermaid
graph TD
    subgraph "Template_Impact_On_Performance"
        MismatchedTemplate["Mismatched Template\ne.g., R1 for Qwen models"]
        MatchedTemplate["Matched Template\ne.g., Qwen_Math for Qwen models"]
        
        DestroyedCapabilities["Initially Destroys\nReasoning Capabilities"]
        
        PreservedCapabilities["Preserves Existing\nReasoning Capabilities"]
        
        RLReconstruction["RL Training\nReconstructs Capabilities"]
        
        OptimalPerformance["Optimal Performance\nEfficient Training"]
    end
    
    MismatchedTemplate --> DestroyedCapabilities
    DestroyedCapabilities --> RLReconstruction
    RLReconstruction --> OptimalPerformance
    
    MatchedTemplate --> PreservedCapabilities
    PreservedCapabilities --> OptimalPerformance
```

Key insights from experimental findings:
1. For Qwen2.5-Math-1.5B, using a mismatched template (e.g., R1) initially disrupts reasoning capabilities before RL training reconstructs them
2. A well-matched template (e.g., Qwen Math for Qwen models) preserves and enhances existing reasoning capabilities
3. The template and training question set interact in complex ways to affect learning dynamics

This suggests that template selection should consider the model's pretraining distribution and inherent capabilities.

Sources: [README.md:73-77]()

## Template Usage Example

To use a specific template during training, specify it in the command line:

```bash
python train_zero_math.py --prompt_template r1 ...
```

For different models, the recommended templates are:
- Qwen models: "qwen_math"
- Llama models: "r1"
- DeepSeek models: Model-specific templates

Sources: [README.md:121-140]()

## Conclusion

Prompt templates are a crucial design choice in R1-Zero-like training that significantly impact:
1. How models generate responses
2. How those responses are evaluated
3. The initial and final reasoning performance of the model
4. The efficiency of the training process

Selecting an appropriate template that aligns with the model's pretraining distribution is essential for optimal performance.

---

# Page: Training Examples and Configurations

# Training Examples and Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/llama3.2-3b-numinaqa.sh](examples/llama3.2-3b-numinaqa.sh)
- [examples/qwen2.5-math-1.5b.sh](examples/qwen2.5-math-1.5b.sh)
- [examples/qwen2.5-math-7b.sh](examples/qwen2.5-math-7b.sh)

</details>



This page provides detailed examples and explanations of training configurations used for fine-tuning various language models using the R1-Zero methodology. It focuses on the practical aspects of training, including command-line parameters, configuration differences between model types, and optimization settings. For information about the core training system architecture, see [Training System Architecture](#2).

## Configuration Overview

The repository includes example configuration scripts for training different models using the Dr. GRPO (GRPO Done Right) algorithm. These configurations are designed to optimize mathematical reasoning capabilities in large language models through reinforcement learning with the MATHOracle reward system.

```mermaid
flowchart TD
    subgraph "Training Configuration Components"
        direction LR
        M["Model Selection<br>--pretrain parameter"]
        T["Template Selection<br>--prompt_template parameter"]
        D["Dataset Configuration<br>--prompt_data parameter"]
        A["Algorithm Parameters<br>--critic_type, etc."]
        H["Hardware Optimization<br>--gpus, --flash-attn, etc."]
        G["Generation Parameters<br>--temperature, --top_p, etc."]
        E["Evaluation Settings<br>--eval_data, --eval_steps, etc."]
    end

    subgraph "Training Pipeline"
        direction TB
        TC["train_zero_math.py"]
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        MO["MATHOracle"]
    end

    M --> TC
    T --> TC
    D --> TC
    A --> TC
    H --> TC
    G --> TC
    E --> TC
    
    TC --> ZML
    ZML --> ZMA
    ZMA --> MO
```

Sources: [examples/qwen2.5-math-7b.sh:15-64](), [examples/qwen2.5-math-1.5b.sh:15-63](), [examples/llama3.2-3b-numinaqa.sh:15-69]()

## Common Configuration Parameters

All training configurations share a set of core parameters that define the training process:

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| Algorithm | `--critic_type drgrpo` | Uses Dr. GRPO algorithm for training |
| Hardware | `--gpus 8`, `--flash-attn`, `--bf16` | Hardware configuration and optimizations |
| Learning | `--learning_rate 0.000001`, `--num_ppo_epochs 1` | Learning parameters |
| Oracle | `--oracle_type reward`, `--oracle math` | Math oracle for reward calculation |
| Data Processing | `--input_key problem`, `--output_key answer` | Data field mappings |
| Generation | `--num_samples 8`, `--temperature 1`, `--top_p 1` | Controls response generation diversity |
| Batching | `--train_batch_size 128`, `--rollout_batch_size 128` | Batch size configurations |
| Evaluation | `--eval_data ./datasets/evaluation_suite`, `--eval_steps 16` | Evaluation settings |

These parameters control the core behavior of the training system, specifying everything from the hardware configuration to the learning algorithm details.

Sources: [examples/qwen2.5-math-7b.sh:15-64](), [examples/qwen2.5-math-1.5b.sh:15-63](), [examples/llama3.2-3b-numinaqa.sh:15-69]()

## Code Structure to Configuration Mapping

The following diagram shows how configuration parameters map to specific code components in the system:

```mermaid
graph TD
    subgraph "Command Line Parameters"
        PT["--pretrain"]
        CR["--critic_type"]
        OR["--oracle"]
        TPL["--prompt_template"]
        DATA["--prompt_data"]
        BS["--train_batch_size"]
        LR["--learning_rate"]
        SAMP["--num_samples"]
        TEMP["--temperature"]
        KL["--kl_penalty_coef"]
    end

    subgraph "Code Components"
        TZM["train_zero_math.py"]
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        DRGRPO["DrGRPO Class"]
        MATH["MATHOracle"]
        TEMP_FAC["Template Factory"]
        DATA_LOAD["Dataset Loader"]
        GEN["Generation Parameters"]
    end

    PT --> TZM
    PT --> ZML
    
    CR --> TZM
    CR --> DRGRPO
    
    OR --> TZM
    OR --> MATH
    
    TPL --> TZM
    TPL --> TEMP_FAC
    
    DATA --> TZM
    DATA --> DATA_LOAD
    
    BS --> ZML
    LR --> ZML
    
    SAMP --> ZMA
    TEMP --> ZMA
    TEMP --> GEN
    
    KL --> DRGRPO
```

Sources: [examples/qwen2.5-math-7b.sh:15-64](), [examples/llama3.2-3b-numinaqa.sh:15-69]()

## Qwen Math Models Training Configurations

The repository provides examples for training two different sizes of Qwen Math models:

### Qwen2.5-Math-7B Configuration

The Qwen2.5-Math-7B model has configurations for training with both the R1 template and the Qwen-Math template. Key parameters include:

- Model: `--pretrain Qwen/Qwen2.5-Math-7B`
- Dataset: `--prompt_data ./datasets/train/math_lvl3to5_8k`
- Memory optimization: `--zero-stage 2`, `--ref_offload`
- Template variations:
  - R1 template: `--prompt_template r1`
  - Qwen Math template: `--prompt_template qwen_math`

This model is trained on a more challenging dataset (math_lvl3to5_8k) containing higher difficulty math problems.

Sources: [examples/qwen2.5-math-7b.sh:15-64](), [examples/qwen2.5-math-7b.sh:66-115]()

### Qwen2.5-Math-1.5B Configuration

The smaller 1.5B parameter Qwen Math model follows a similar configuration pattern with both R1 and Qwen-Math templates available. Key differences include:

- Model: `--pretrain Qwen/Qwen2.5-Math-1.5B`
- Dataset: `--prompt_data ./datasets/train/math_12k`

The smaller model is trained on a larger dataset (math_12k) that may contain a wider variety of problems to help the smaller model generalize better.

Sources: [examples/qwen2.5-math-1.5b.sh:15-63](), [examples/qwen2.5-math-1.5b.sh:65-113]()

## Template Differences and Impact

The repository supports two primary prompt templates for training mathematical reasoning:

```mermaid
graph LR
    subgraph "Prompt Templates"
        direction TB
        R1["R1 Template<br>--prompt_template r1"]
        QM["Qwen-Math Template<br>--prompt_template qwen_math"]
    end

    subgraph "Template Features"
        direction TB
        R1F["- Generic step-by-step reasoning<br>- Follows R1-Zero paper format<br>- Consistent across model types"]
        QMF["- Specialized for Qwen models<br>- Optimized math formatting<br>- Model-specific instructions"]
    end

    R1 --> R1F
    QM --> QMF
```

The templates significantly impact how models approach mathematical reasoning:

- **R1 Template**: Implements the reasoning format from the original R1-Zero paper, featuring generic step-by-step reasoning. This template is used across all model types.
- **Qwen-Math Template**: A specialized template optimized for Qwen models with math-specific formatting and instructions.

Each template affects the model's output format and potentially its reasoning approach, with identical training configurations otherwise maintained to isolate the effect of the template choice.

Sources: [examples/qwen2.5-math-7b.sh:34](), [examples/qwen2.5-math-7b.sh:85](), [examples/qwen2.5-math-1.5b.sh:34](), [examples/qwen2.5-math-1.5b.sh:84]()

## Llama Models Configuration

The Llama-3.2-3B-NuminaQA model uses a configuration similar to the Qwen models but with some specific differences:

- Model: `--pretrain lkevinzc/Llama-3.2-3B-NuminaQA`
- Memory optimization: `--zero-stage 3` (more aggressive memory optimization)
- Additional parameters:
  - `--kl_penalty_coef 0` (explicitly set to zero)
  - `--non_stop_fixed_reward 0`
  - `--max_step_adjustment 8`
  - Additional saving parameters: `--save_from 50`, `--max_save_num 999999`, `--max_save_mem 99999999`

The Llama model uses only the R1 template (`--prompt_template r1`) and the same training dataset as the smaller Qwen model (`./datasets/train/math_12k`).

Sources: [examples/llama3.2-3b-numinaqa.sh:15-69]()

## Hardware and Optimization Parameters

All training examples utilize hardware optimization flags to maximize training efficiency:

| Parameter | Purpose |
|-----------|---------|
| `--gpus 8` | Utilize 8 GPUs for training |
| `--enable_prefix_caching` | Cache prefixes to avoid recomputation |
| `--collocate` | Optimize data placement |
| `--vllm_sleep`, `--vllm_gpu_ratio 0.35` | VLLM inference optimization |
| `--gradient-checkpointing` | Save memory by recomputing gradients |
| `--flash-attn` | Use flash attention for faster computation |
| `--bf16` | Use bfloat16 precision for faster training |
| `--zero-stage 2/3` | DeepSpeed ZeRO optimization level |
| `--ref_offload` | Offload reference model to save GPU memory |

These parameters are crucial for training large language models efficiently on limited hardware resources. They represent a balance between training speed, memory usage, and computational efficiency.

Sources: [examples/qwen2.5-math-7b.sh:16-25](), [examples/qwen2.5-math-1.5b.sh:16-25](), [examples/llama3.2-3b-numinaqa.sh:16-25]()

## Evaluation Configuration

All training configurations include evaluation settings to monitor model performance during training:

```mermaid
flowchart LR
    subgraph "Training Configuration"
        TS["train_zero_math.py"]
    end

    subgraph "Evaluation Parameters"
        ES["--eval_steps 16"]
        EBS["--eval_batch_size 200"]
        ET["--eval_temperature 0"]
        EGML["--eval_generate_max_length 3000"]
        ED["--eval_data ./datasets/evaluation_suite"]
        EIK["--eval_input_key input"]
    end

    subgraph "Evaluation Results"
        WB["Weights & Biases<br>--use-wb<br>--wb_project oat-zero"]
        RP["Run-specific naming<br>--wb-run-name [model]-[algorithm]-[template]"]
    end

    TS --> ES
    TS --> EBS
    TS --> ET
    TS --> EGML
    TS --> ED
    TS --> EIK
    
    ES --> WB
    EBS --> WB
    WB --> RP
```

Key evaluation parameters include:
- Evaluation dataset: `--eval_data ./datasets/evaluation_suite`
- Evaluation frequency: `--eval_steps 16` (evaluate every 16 training steps)
- Generation parameters: `--eval_temperature 0` (deterministic generation for evaluation)
- Tracking with Weights & Biases: `--use-wb --wb_project oat-zero`

The results are tracked in Weights & Biases with specific run names that include the model type, algorithm, and template for easy comparison.

Sources: [examples/qwen2.5-math-7b.sh:55-64](), [examples/qwen2.5-math-1.5b.sh:55-63](), [examples/llama3.2-3b-numinaqa.sh:60-69]()

## Generation and Sampling Parameters

The generation and sampling parameters control how model responses are generated during training:

| Parameter | Description |
|-----------|-------------|
| `--num_samples 8` | Generate 8 responses per prompt |
| `--temperature 1` | Temperature for training generations (higher = more diverse) |
| `--top_p 1` | Nucleus sampling parameter (1 = no filtering) |
| `--generate_max_length 3000` | Maximum token length for generated responses |

During evaluation, more conservative generation parameters are used:
- `--eval_temperature 0` (deterministic responses)
- `--eval_generate_max_length 3000` (same maximum length)

These parameters balance exploration (during training) and exploitation (during evaluation) in the reinforcement learning process.

Sources: [examples/qwen2.5-math-7b.sh:44-48](), [examples/qwen2.5-math-1.5b.sh:44-48](), [examples/llama3.2-3b-numinaqa.sh:46-50]()

## Configuration for Different Scenarios

The provided configuration examples can be adapted for different scenarios:

1. **Resource-constrained environments**: Increase `--zero-stage`, adjust batch sizes, or use a smaller model
2. **Different model types**: Change the `--pretrain` parameter and potentially adjust the template
3. **Different training datasets**: Modify the `--prompt_data` parameter
4. **Experimentation with different reward schemes**: Adjust `--oracle` and `--oracle_type` parameters

These flexible configurations allow researchers to experiment with different aspects of the R1-Zero methodology across various models and datasets.

Sources: [examples/qwen2.5-math-7b.sh:15-64](), [examples/qwen2.5-math-1.5b.sh:15-63](), [examples/llama3.2-3b-numinaqa.sh:15-69]()

---

# Page: Qwen Models Training

# Qwen Models Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/qwen-math-base-scores.png](assets/qwen-math-base-scores.png)
- [examples/qwen2.5-math-1.5b.sh](examples/qwen2.5-math-1.5b.sh)
- [examples/qwen2.5-math-7b.sh](examples/qwen2.5-math-7b.sh)

</details>



This document describes the training process for Qwen2.5-Math models within the R1-Zero framework. It focuses on the specific configurations, parameters, and techniques used to train Qwen Math models of different sizes (1.5B and 7B parameters) with the Dr. GRPO algorithm. For information about training Llama and DeepSeek models, see [Llama and DeepSeek Models Training](#3.2).

## Overview

The Qwen Math models are trained using a reinforcement learning approach with the Dr. GRPO (GRPO Done Right) algorithm applied to mathematical reasoning tasks. The training process leverages the ZeroMathLearner and ZeroMathActor components along with the MATHOracle for reward calculation.

```mermaid
flowchart TD
    subgraph "Qwen Models Training Pipeline"
        QC["QwenConfiguration<br>(qwen*.sh files)"] --> TZM["train_zero_math.py"]
        TZM --> ZML["ZeroMathLearner"]
        TZM --> ZMA["ZeroMathActor"]
        
        ZML -->|"Updates"| QM["Qwen Math Models<br>(1.5B or 7B)"]
        ZMA -->|"Generates<br>samples"| QM
        
        ZMA -->|"Requests<br>rewards"| MO["MATHOracle"]
        MO -->|"Calculates<br>rewards"| ZMA
        
        PT["Prompt Templates<br>(r1 or qwen_math)"] --> ZMA
    end
    
    subgraph "Training Data"
        M12K["math_12k<br>(for 1.5B)"] -->|"Used by"| TZM
        M8K["math_lvl3to5_8k<br>(for 7B)"] -->|"Used by"| TZM
    end
    
    subgraph "Evaluation"
        ES["Evaluation Suite"] --> EV["Evaluation Process"]
        QM -->|"Performance<br>metrics"| EV
    end
```

Sources: [examples/qwen2.5-math-7b.sh](), [examples/qwen2.5-math-1.5b.sh]()

## Model Variants and Training Configurations

Two Qwen Math model sizes are supported in the framework:

1. **Qwen2.5-Math-1.5B**: Smaller model with 1.5 billion parameters
2. **Qwen2.5-Math-7B**: Larger model with 7 billion parameters

Each model can be trained using two different prompt templates:
- **R1 template**: The standard template used in R1-Zero
- **Qwen-Math template**: A template specifically designed for Qwen Math models

### Training Configuration Comparison

| Parameter | Qwen2.5-Math-1.5B | Qwen2.5-Math-7B |
|-----------|-------------------|-----------------|
| Base model | `Qwen/Qwen2.5-Math-1.5B` | `Qwen/Qwen2.5-Math-7B` |
| Training dataset | `./datasets/train/math_12k` | `./datasets/train/math_lvl3to5_8k` |
| Critic type | `drgrpo` | `drgrpo` |
| Learning rate | `0.000001` | `0.000001` |
| Number of GPUs | 8 | 8 |
| Batch size | 128 | 128 |
| Rollout batch size | 128 | 128 |
| Temperature | 1 | 1 |
| Top-p | 1 | 1 |
| Number of samples | 8 | 8 |
| Oracle type | `math` | `math` |

Sources: [examples/qwen2.5-math-7b.sh](), [examples/qwen2.5-math-1.5b.sh]()

## Training Process and Components

```mermaid
flowchart LR
    subgraph "Training Process"
        direction TB
        Train["train_zero_math.py"] --> Actor["ZeroMathActor"]
        Train --> Learner["ZeroMathLearner"]
        Actor -->|"Generate samples"| Buffer["Experience buffer"]
        Buffer -->|"Training data"| Learner
        Learner -->|"Policy updates"| Actor
    end

    subgraph "Model Components"
        Actor -.->|"Uses"| QwenModel["Qwen2.5-Math-1.5B/7B"]
        Templates["Prompt Templates<br>(r1/qwen_math)"] -->|"Format input"| Actor
        DRGRPO["Dr. GRPO Algorithm"] -->|"Applied to"| Learner
    end

    subgraph "Reward Calculation"
        Actor -->|"Answer submissions"| Oracle["MATHOracle"]
        Oracle -->|"Reward scores"| Actor
        MathVerify["math_verify"] -->|"Verification logic"| Oracle
    end
```

Sources: [examples/qwen2.5-math-7b.sh:15-64](), [examples/qwen2.5-math-1.5b.sh:15-63]()

## Detailed Training Configuration Parameters

The training scripts define comprehensive configurations for training Qwen Math models. Below are the key parameters organized by category:

### Hardware and Performance Optimization

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--gpus` | 8 | Number of GPUs used for training |
| `--enable_prefix_caching` | (flag) | Enable caching of prefixes to speed up training |
| `--collocate` | (flag) | Collocate tensors for faster computation |
| `--vllm_sleep` | (flag) | Use VLLM sleep mode to optimize GPU memory usage |
| `--vllm_gpu_ratio` | 0.35 | Portion of GPU memory allocated to VLLM |
| `--gradient-checkpointing` | (flag) | Use gradient checkpointing to save memory |
| `--flash-attn` | (flag) | Use flash attention for faster training |
| `--bf16` | (flag) | Use bfloat16 precision |
| `--zero-stage` | 2 | DeepSpeed ZeRO stage for optimization |
| `--ref_offload` | (flag) | Offload reference model to CPU to save GPU memory |

### Algorithm and Learning Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--critic_type` | drgrpo | Use Dr. GRPO algorithm for training |
| `--learning_rate` | 0.000001 | Learning rate for optimizer |
| `--lr_scheduler` | constant | Type of learning rate scheduler |
| `--num_ppo_epochs` | 1 | Number of PPO epochs per batch |
| `--beta` | 0 | KL penalty coefficient |
| `--oracle_type` | reward | Type of oracle to use |
| `--oracle` | math | Specific oracle for math problems |
| `--verifier_version` | math_verify | Version of math verifier (7B model only) |

### Data and Prompt Configuration

| Parameter | Value by Model | Description |
|-----------|---------------|-------------|
| `--prompt_data` | math_12k (1.5B) / math_lvl3to5_8k (7B) | Training dataset path |
| `--train_split` | train | Dataset split to use |
| `--input_key` | problem | Key for input data in dataset |
| `--output_key` | answer | Key for output data in dataset |
| `--prompt_template` | r1 or qwen_math | Template for formatting prompts |
| `--prompt_max_length` | 1024 | Maximum length for prompts |

### Generation and Training Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--num_samples` | 8 | Number of samples to generate per prompt |
| `--temperature` | 1 | Sampling temperature during training |
| `--top_p` | 1 | Top-p sampling parameter |
| `--generate_max_length` | 3000 | Maximum length for generated responses |
| `--train_batch_size` | 128 | Total batch size for training |
| `--train_batch_size_per_device` | 1 | Batch size per device |
| `--mini_train_batch_size_per_device` | 1 | Mini-batch size per device |
| `--rollout_batch_size` | 128 | Batch size for rollouts |
| `--rollout_batch_size_per_device` | 16 | Rollout batch size per device |
| `--pi_buffer_maxlen_per_device` | 128 | Maximum buffer length per device |

### Evaluation Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--eval_batch_size` | 200 | Batch size for evaluation |
| `--eval_steps` | 16 | Number of evaluation steps |
| `--eval_temperature` | 0 | Temperature for evaluation (deterministic) |
| `--eval_generate_max_length` | 3000 | Maximum length for evaluation generations |
| `--eval_data` | ./datasets/evaluation_suite | Evaluation dataset |
| `--eval_input_key` | input | Input key in evaluation dataset |

Sources: [examples/qwen2.5-math-7b.sh:16-64](), [examples/qwen2.5-math-1.5b.sh:16-63](), [examples/qwen2.5-math-7b.sh:67-115](), [examples/qwen2.5-math-1.5b.sh:66-113]()

## Template Comparison

The codebase supports two different prompt templates for training Qwen Math models:

```mermaid
flowchart LR
    subgraph "Prompt Templates"
        R1["R1 Template"] -->|"train_zero_math.py<br>--prompt_template r1"| QM["Qwen Math Models"]
        QM_T["Qwen_Math Template"] -->|"train_zero_math.py<br>--prompt_template qwen_math"| QM
    end
    
    subgraph "Configuration Files"
        R1_Conf["R1 Config<br>Lines 15-64/63"] --> R1
        QM_Conf["Qwen_Math Config<br>Lines 66/65-115/113"] --> QM_T
    end
```

The key differences in the configurations for the two templates are minimal, with the main distinction being the `--prompt_template` parameter:
- R1 template: `--prompt_template r1`
- Qwen-Math template: `--prompt_template qwen_math`

The different templates affect how the problems are formatted and presented to the model during training, which can impact the model's learning process and ultimately its performance on mathematical reasoning tasks.

Sources: [examples/qwen2.5-math-7b.sh:15-64](), [examples/qwen2.5-math-7b.sh:66-115](), [examples/qwen2.5-math-1.5b.sh:15-63](), [examples/qwen2.5-math-1.5b.sh:65-113]()

## Logging and Experiment Tracking

Both model configurations use Weights & Biases for experiment tracking and logging:

| Parameter | Value by Configuration | Description |
|-----------|------------------------|-------------|
| `--use-wb` | (flag) | Enable Weights & Biases logging |
| `--wb_project` | oat-zero | W&B project name |
| `--wb-run-name` | qwen2.5-Math-[size]-drgrpo-[template]template | W&B run name |

The run names follow a convention that includes the model size (1.5b or 7b), the algorithm (drgrpo), and the template used (r1template or qwenmathtemplate).

Sources: [examples/qwen2.5-math-7b.sh:62-64](), [examples/qwen2.5-math-7b.sh:113-115](), [examples/qwen2.5-math-1.5b.sh:61-63](), [examples/qwen2.5-math-1.5b.sh:111-113]()

---

# Page: Llama and DeepSeek Models Training

# Llama and DeepSeek Models Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/llama-r1-zero.png](assets/llama-r1-zero.png)
- [examples/llama3.2-3b-numinaqa.sh](examples/llama3.2-3b-numinaqa.sh)

</details>



This document details the training process for Llama and DeepSeek foundation models using the R1-Zero methodology. It covers configuration parameters, training scripts, and model-specific optimizations. For information about Qwen models training, see [Qwen Models Training](#3.1).

## 1. Training Configuration Overview

The training of Llama and DeepSeek models is managed through shell scripts that invoke `train_zero_math.py` with model-specific configurations. These configurations balance computational efficiency with training effectiveness.

```mermaid
flowchart TD
    subgraph "Training Configuration Flow"
        A["Training Script (.sh)"] --> |"invokes"| B["train_zero_math.py"]
        B --> |"initializes"| C["ZeroMathLearner"]
        C --> |"creates"| D["ZeroMathActor"]
        D --> |"uses"| E["MATHOracle"]
        
        subgraph "Configuration Parameters"
            F["Model Parameters (--pretrain)"]
            G["Training Parameters"]
            H["Evaluation Parameters"]
        end
        
        F --> B
        G --> B
        H --> B
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
```

Sources: [examples/llama3.2-3b-numinaqa.sh:15-69]()

## 2. Llama Models Training

The repository supports training of Llama models, with specific configurations for the Llama 3.2 3B model. The training leverages Dr. GRPO (GRPO Done Right) methodology for improved token efficiency.

### 2.1 Llama 3.2 Configuration

The Llama 3.2 3B model configuration demonstrates the key parameters required for training:

| Parameter Category | Key Parameters | Values |
|-------------------|----------------|--------|
| Model Selection | `--pretrain` | `lkevinzc/Llama-3.2-3B-NuminaQA` |
| Training Algorithm | `--critic_type` | `drgrpo` |
| Learning Setup | `--learning_rate` | `0.000001` |
| Batch Size | `--train_batch_size` | `128` |
| Prompt Template | `--prompt_template` | `r1` |
| Dataset | `--prompt_data` | `./datasets/train/math_12k` |
| Inference | `--temperature`, `--top_p` | `1`, `1` |
| Hardware Utilization | `--gpus`, `--vllm_gpu_ratio` | `8`, `0.35` |

Sources: [examples/llama3.2-3b-numinaqa.sh:15-69]()

### 2.2 Hardware Optimizations for Llama

Llama models training incorporates several optimizations to maximize hardware efficiency:

```mermaid
flowchart LR
    subgraph "Hardware Optimization Parameters"
        A["--gpus 8"] --> |"Multi-GPU Training"|B["Distributed Training"]
        C["--zero-stage 3"] --> |"Memory Optimization"|B
        D["--flash-attn"] --> |"Computation Speedup"|E["Training Speedup"]
        F["--bf16"] --> |"Reduced Precision"|E
        G["--gradient-checkpointing"] --> |"Memory Efficiency"|H["Larger Batch Sizes"]
        I["--enable_prefix_caching"] --> |"Reduces Redundant Computation"|E
        J["--vllm_gpu_ratio 0.35"] --> |"GPU Memory Allocation"|K["Balanced Resource Use"]
        L["--collocate"] --> |"Optimized Placement"|K
    end
```

Sources: [examples/llama3.2-3b-numinaqa.sh:16-22]()

## 3. DeepSeek Models Training

While specific DeepSeek model configurations aren't provided in the file examples, the system architecture indicates that DeepSeek models follow a similar training approach to Llama models.

```mermaid
flowchart TD
    subgraph "DeepSeek Training Pipeline"
        A["train_zero_math.py"] --> |"initializes with DeepSeek model"| B["ZeroMathLearner"]
        B --> |"creates"| C["ZeroMathActor"]
        C --> |"evaluates with"| D["MATHOracle"]
        
        E["Dataset"] --> A
        F["Template Selection"] --> A
    end
    
    subgraph "Dr. GRPO Algorithm"
        G["Reward Calculation"]
        H["Policy Update"]
        I["KL Penalty Control"]
    end
    
    C --> G
    G --> H
    I --> H
    H --> B
```

## 4. Training Process Flow

The training of both Llama and DeepSeek models follows this general workflow:

```mermaid
sequenceDiagram
    participant S as "Training Script"
    participant T as "train_zero_math.py"
    participant L as "ZeroMathLearner"
    participant A as "ZeroMathActor"
    participant O as "MATHOracle"
    participant M as "Model (Llama/DeepSeek)"
    
    S->>T: Run with configuration
    T->>L: Initialize learner
    L->>A: Create actor
    L->>M: Load pretrained model
    
    loop For each training iteration
        L->>A: Request samples
        A->>M: Generate responses
        A->>O: Evaluate responses
        O->>A: Return rewards
        A->>L: Provide experiences
        L->>M: Update model parameters
    end
    
    L->>T: Save checkpoints
```

Sources: [examples/llama3.2-3b-numinaqa.sh:15-69]()

## 5. PPO Training Configuration

Both model types use Proximal Policy Optimization (PPO) with specific configurations:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--num_ppo_epochs` | `1` | Number of optimization epochs |
| `--kl_penalty_coef` | `0` | KL divergence penalty coefficient |
| `--beta` | `0` | Entropy coefficient |
| `--learning_rate` | `0.000001` | Learning rate for optimizer |
| `--lr_scheduler` | `constant` | Learning rate schedule |

Sources: [examples/llama3.2-3b-numinaqa.sh:26-31]()

## 6. Dr. GRPO Algorithm Integration

The Dr. GRPO algorithm (GRPO Done Right) is a key component in training these models, specified with the `--critic_type drgrpo` parameter. This modified GRPO algorithm improves token efficiency while maintaining reasoning performance.

```mermaid
flowchart LR
    subgraph "Dr. GRPO Implementation"
        A["--critic_type drgrpo"] --> B["train_zero_math.py"]
        B --> C["Zero Math Learner"]
        
        C --> D["Policy Network\n(Llama/DeepSeek)"]
        C --> E["Training Loop"]
        
        E --> F["Reward Calculation"]
        F --> G["Policy Update"]
        G --> D
    end
```

Sources: [examples/llama3.2-3b-numinaqa.sh:16]()

## 7. Oracle and Prompt Templates

The training uses the MATHOracle for reward calculation with the R1 prompt template:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--oracle_type` | `reward` | Type of oracle to use |
| `--oracle` | `math` | Specific oracle implementation |
| `--prompt_template` | `r1` | Prompt template format |
| `--input_key` | `problem` | Dataset input field |
| `--output_key` | `answer` | Dataset output field |

Sources: [examples/llama3.2-3b-numinaqa.sh:32-41]()

## 8. Evaluation Configuration

During training, models are periodically evaluated with these parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--eval_steps` | `16` | Frequency of evaluation |
| `--eval_batch_size` | `200` | Batch size for evaluation |
| `--eval_temperature` | `0` | Temperature for generation during evaluation |
| `--eval_generate_max_length` | `3000` | Maximum token length for evaluation generations |
| `--eval_data` | `./datasets/evaluation_suite` | Evaluation dataset path |

Sources: [examples/llama3.2-3b-numinaqa.sh:61-65]()

## 9. Running Training Jobs

To start training a Llama model, run the provided script:

```bash
bash examples/llama3.2-3b-numinaqa.sh
```

The script configures all necessary parameters and launches the training process. For DeepSeek models, a similar script structure would be used but with the appropriate model path specified.

Sources: [examples/llama3.2-3b-numinaqa.sh:15-69]()

## 10. Weights & Biases Integration

Training progress is tracked using Weights & Biases with configuration parameters:

| Parameter | Value |
|-----------|-------|
| `--use-wb` | Flag to enable W&B logging |
| `--wb_project` | `oat-zero` |
| `--wb-run-name` | `llama3.2-3b-drgrpo-r1template` |

This allows for monitoring of training metrics, model performance, and comparison between different runs.

Sources: [examples/llama3.2-3b-numinaqa.sh:67-69]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/benchmark.png](assets/benchmark.png)
- [datasets/evaluation_suite/dataset_dict.json](datasets/evaluation_suite/dataset_dict.json)
- [understand-r1-zero.pdf](understand-r1-zero.pdf)

</details>



The Evaluation System is a comprehensive framework for assessing the mathematical reasoning capabilities of language models trained with R1-Zero-like techniques. It provides standardized benchmarking across multiple mathematical datasets of varying difficulty levels and enables comparative analysis of model performance.

For information about analyzing the evaluation results, see [Analysis Tools](#5).

## 1. System Overview

The Evaluation System takes trained language models (Qwen, Llama, DeepSeek) as input and evaluates their performance on standardized mathematical benchmark datasets. The system handles the entire process from loading models and datasets to processing outputs and calculating accuracy metrics.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EM["evaluate_model.py"]
        ED["datasets/evaluation_suite"]
        ES["Evaluation Splits"]
    end
    
    subgraph "Models"
        QM["Qwen Models"]
        LLAMA["Llama Models"]
        DSK["DeepSeek Models"]
    end
    
    subgraph "Analysis System"
        AA["answering_ability.py"]
        SR["sr_detection.py"] 
        KC["keyword_count.py"]
    end
    
    QM --> EM
    LLAMA --> EM
    DSK --> EM
    
    ED --> ES
    ES --> EM
    
    EM --> AA
    EM --> SR
    SR --> KC
```

Diagram: Evaluation System Integration

Sources: [README.md:172-186]()

## 2. Core Components

### 2.1 Evaluation Script

The primary component of the evaluation system is the `evaluate_model.py` script, which serves as the entry point for model assessment. This script:

1. Loads the specified model(s)
2. Prepares evaluation datasets
3. Generates responses to mathematical problems
4. Calculates accuracy metrics
5. Produces evaluation reports

The script supports various command-line arguments for configuring the evaluation process, including model selection, template choice, and output formatting.

```mermaid
flowchart LR
    subgraph "evaluate_model.py"
        LA["Load Arguments"]
        LM["Load Model"]
        LD["Load Datasets"]
        GR["Generate Responses"]
        CA["Calculate Accuracy"]
        SR["Save Results"]
    end
    
    LA --> LM --> LD --> GR --> CA --> SR
```

Diagram: Evaluation Script Workflow

Sources: [README.md:172-186]()

### 2.2 Evaluation Datasets

The evaluation datasets are organized in the `datasets/evaluation_suite` directory and include several mathematical benchmark collections of varying difficulty:

| Dataset | Description | Difficulty |
|---------|-------------|------------|
| AIME | American Invitational Mathematics Examination | High |
| AMC | American Mathematics Competition | Medium |
| MATH | Mathematics dataset with various categories | Mixed |
| Minerva | Mathematics problems dataset | Medium |
| Olympiad Bench | Mathematical Olympiad problems | Very High |

Each dataset is structured with a consistent format that includes problem statements and reference answers, allowing for automated assessment of model responses.

Sources: [datasets/evaluation_suite/dataset_dict.json:1]()

## 3. Evaluation Process

### 3.1 Model Loading and Configuration

The evaluation system supports multiple model types and configurations. When evaluating a model, the system can be configured with:

- Model name or path
- Template type (e.g., r1, qwen_math)
- Temperature and sampling parameters
- Maximum sequence length
- Batch size

For example, evaluating the Qwen2.5-Math-7B model can be done with:

```
python evaluate_model.py --model_name sail/Qwen2.5-Math-7B-Oat-Zero
```

Sources: [README.md:173-175]()

### 3.2 Dataset Processing

The evaluation system processes datasets from the `datasets/evaluation_suite` directory. The datasets are loaded according to the specified splits and prepared for model evaluation.

```mermaid
flowchart TD
    subgraph "Dataset Processing"
        DSL["Dataset Loader"]
        DP["Dataset Processor"]
        BS["Batch Sampler"]
    end
    
    subgraph "Evaluation Splits"
        AIME["AIME"]
        AMC["AMC"]
        MATH["MATH"]
        MINERVA["Minerva"]
        OLYMPIAD["Olympiad Bench"]
    end
    
    AIME --> DSL
    AMC --> DSL
    MATH --> DSL
    MINERVA --> DSL
    OLYMPIAD --> DSL
    
    DSL --> DP --> BS
```

Diagram: Dataset Processing Flow

Sources: [README.md:172-186]()

### 3.3 Response Generation

The evaluation system generates responses by:

1. Formatting each problem with the appropriate template
2. Sending batched inputs to the model
3. Collecting and post-processing model outputs

The response generation supports various configurations:

- Temperature settings for controlling randomness
- Maximum generation length
- Batch size optimization for hardware efficiency
- Template formatting specific to model types

Sources: [README.md:172-186]()

### 3.4 Accuracy Calculation

Accuracy calculation involves:

1. Extracting final answers from model responses
2. Comparing them against reference answers
3. Computing accuracy metrics for each dataset and category

The system handles various answer formats and employs normalization techniques to ensure fair comparison between model-generated answers and reference solutions.

```mermaid
flowchart LR
    subgraph "Accuracy Calculation"
        EA["Extract Answers"]
        NA["Normalize Answers"]
        CA["Compare Answers"]
        CM["Calculate Metrics"]
    end
    
    subgraph "Math Grader"
        BF["Boxed Answers"]
        AR["Answer Recognition"]
        NF["Normalization Functions"]
    end
    
    EA --> NA --> CA --> CM
    BF --> CA
    AR --> CA
    NF --> NA
```

Diagram: Accuracy Calculation Process

Sources: [README.md:172-186]()

## 4. Evaluation Output

The evaluation system produces detailed reports on model performance, including:

| Metric | Description |
|--------|-------------|
| Overall Accuracy | Aggregate score across all datasets |
| Dataset-specific Accuracy | Performance on individual datasets (AIME, AMC, MATH, etc.) |
| Category Breakdown | Performance by mathematical category (algebra, geometry, etc.) |
| Difficulty Analysis | Performance across different difficulty levels |

These outputs serve as the foundation for further analysis using the analysis tools described in the [Analysis Tools](#5) section.

Sources: [README.md:91-92]()

## 5. Integration with Analysis Tools

The evaluation system integrates with several analysis tools that provide deeper insights into model behavior and performance:

### 5.1 Answering Ability Analysis

The `answering_ability.py` tool analyzes whether models attempt to answer questions or exhibit avoidance behaviors. This helps understand if models are genuinely engaging with the problem-solving task.

### 5.2 Self-Reflection Detection

The `sr_detection.py` tool detects and analyzes self-reflection behaviors in model responses, which is particularly relevant for understanding R1-Zero-like training dynamics.

### 5.3 Keyword Count Analysis

The `keyword_count.py` tool performs lexical analysis on model outputs, tracking the frequency of relevant mathematical terms and reasoning indicators.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EM["evaluate_model.py"]
        ER["Evaluation Results"]
    end
    
    subgraph "Analysis System"
        AA["answering_ability.py"]
        SR["sr_detection.py"]
        KC["keyword_count.py"]
    end
    
    EM --> ER
    ER --> AA
    ER --> SR
    SR --> KC
```

Diagram: Evaluation-Analysis Integration

Sources: [README.md:172-186]()

## 6. Usage Examples

The evaluation system can be used to evaluate both models provided in the repository and external models for comparison:

### 6.1 Evaluating Repository Models

```
python evaluate_model.py --model_name sail/Qwen2.5-Math-7B-Oat-Zero
python evaluate_model.py --model_name sail/Qwen2.5-Math-1.5B-Oat-Zero
python evaluate_model.py --model_name sail/Llama-3.2-3B-Oat-Zero --template r1
```

### 6.2 Evaluating Baseline Models

```
python evaluate_model.py --model_name Qwen/Qwen2.5-Math-1.5B
python evaluate_model.py --model_name Qwen/Qwen2.5-Math-7B
python evaluate_model.py --model_name hkust-nlp/Qwen-2.5-Math-7B-SimpleRL-Zero
python evaluate_model.py --model_name PRIME-RL/Eurus-2-7B-PRIME-Zero
python evaluate_model.py --model_name Open-Reasoner-Zero/Open-Reasoner-Zero-7B
```

Sources: [README.md:173-185]()

## 7. Performance Benchmarks

The evaluation system has been used to benchmark various models, with the repository's R1-Zero implementation achieving state-of-the-art performance on mathematical reasoning tasks. This benchmark data is shown in the README.md and provides a reference point for comparing model performance.

For more detailed information about specific datasets used in evaluation, see [Evaluation Datasets](#4.1).

Sources: [README.md:91-92]()

---

# Page: Evaluation Datasets

# Evaluation Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/evaluation_suite/aime/data-00000-of-00001.arrow](datasets/evaluation_suite/aime/data-00000-of-00001.arrow)
- [datasets/evaluation_suite/aime/dataset_info.json](datasets/evaluation_suite/aime/dataset_info.json)
- [datasets/evaluation_suite/aime/state.json](datasets/evaluation_suite/aime/state.json)
- [datasets/evaluation_suite/amc/data-00000-of-00001.arrow](datasets/evaluation_suite/amc/data-00000-of-00001.arrow)
- [datasets/evaluation_suite/amc/dataset_info.json](datasets/evaluation_suite/amc/dataset_info.json)
- [datasets/evaluation_suite/amc/state.json](datasets/evaluation_suite/amc/state.json)

</details>



This document describes the mathematical reasoning datasets used to evaluate model performance within the R1-Zero framework. These datasets serve as benchmarks for assessing models' mathematical problem-solving capabilities. For information about the overall evaluation system architecture and processes, see [Evaluation System](#4).

## Overview

The evaluation suite consists of multiple mathematics competition datasets of varying difficulty levels, allowing for comprehensive assessment of models across different types of mathematical reasoning problems. These datasets include competition problems from sources like AIME, AMC, MATH, Minerva, and Olympiad benchmarks.

```mermaid
flowchart LR
    subgraph "evaluation_datasets[./datasets/evaluation_suite]"
        AIME["AIME Dataset
        (Advanced math problems)"]
        AMC["AMC Dataset
        (Intermediate math problems)"]
        MATH["MATH Dataset
        (Diverse math problems)"]
        MINERVA["Minerva Dataset"]
        OLYMPIAD["Olympiad Bench
        (Competition problems)"]
    end
    
    subgraph "evaluation_system"
        EM["evaluate_model.py"]
    end
    
    evaluation_datasets --> EM
    
    EM -->|"Results"| ANALYSIS["Analysis System"]
```

Sources: datasets/evaluation_suite/*

## Dataset Structure

Each dataset in the evaluation suite follows a similar structure with slight variations. The datasets are stored in Arrow format with accompanying metadata.

### Common Features

```mermaid
classDiagram
    class "Dataset" {
        problem: string
        answer: string/float
        difficulty: float
    }
    
    class "AIME" {
        problem: string
        answer: string
        difficulty: float
    }
    
    class "AMC" {
        problem: string
        answer: float
        difficulty: float
    }
    
    Dataset <|-- AIME
    Dataset <|-- AMC
```

Sources: datasets/evaluation_suite/aime/dataset_info.json, datasets/evaluation_suite/amc/dataset_info.json

All datasets contain the following key fields:
- `problem`: A text description of the mathematical problem
- `answer`: Either a string or float representing the correct answer
- `difficulty`: A float indicating the problem's difficulty level

## Dataset Details

### AIME (American Invitational Mathematics Examination)

The AIME dataset contains advanced mathematics problems targeted at high school students who have performed well on the AMC 12. Problems typically require more sophisticated techniques and deeper analysis.

| Feature | Type | Description |
|---------|------|-------------|
| problem | string | The mathematical problem text |
| answer | string | The correct answer in string format |
| difficulty | float | Difficulty rating of the problem |

Sources: datasets/evaluation_suite/aime/dataset_info.json, datasets/evaluation_suite/aime/data-00000-of-00001.arrow

### AMC (American Mathematics Competition)

The AMC dataset contains mathematics problems typically aimed at high school students. They cover a wide range of topics including algebra, geometry, number theory, and combinatorics.

| Feature | Type | Description |
|---------|------|-------------|
| problem | string | The mathematical problem text |
| answer | float | The correct answer as a numerical value |
| difficulty | float | Difficulty rating of the problem |

Sources: datasets/evaluation_suite/amc/dataset_info.json, datasets/evaluation_suite/amc/data-00000-of-00001.arrow

### Other Datasets

The evaluation suite includes several other datasets not detailed in the provided files:

1. MATH: A diverse collection of mathematical problems across various domains
2. Minerva: A dataset likely related to the Minerva AI system's mathematical capabilities
3. Olympiad Bench: Problems from mathematical olympiads, representing very challenging problems

## Dataset Loading and Evaluation Flow

The evaluation datasets are loaded and used in the model evaluation process as follows:

```mermaid
sequenceDiagram
    participant ED as "Evaluation Datasets"
    participant EM as "evaluate_model.py"
    participant M as "Model (e.g., DeepSeek)"
    participant A as "Analysis Tools"
    
    ED->>EM: Load dataset splits
    EM->>M: Feed problems
    M->>EM: Generate solutions
    EM->>A: Pass model outputs
    A->>EM: Analysis results
```

Sources: datasets/evaluation_suite/aime/state.json, datasets/evaluation_suite/amc/state.json

## Integration with Evaluation System

The evaluation datasets are integrated into the broader evaluation system to assess model performance:

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EM["evaluate_model.py"]
        ED["./datasets/evaluation_suite"]
        ES["Evaluation Splits"]
    end
    
    subgraph "Datasets"
        AIME[("AIME")]
        AMC[("AMC")]
        MATH[("MATH")]
        MINERVA[("Minerva")]
        OLYMPIAD[("Olympiad")]
    end
    
    subgraph "Analysis System"
        AA["answering_ability.py"]
        SR["sr_detection.py"]
    end
    
    ED --> AIME
    ED --> AMC
    ED --> MATH
    ED --> MINERVA
    ED --> OLYMPIAD
    
    AIME --> ES
    AMC --> ES
    MATH --> ES
    MINERVA --> ES
    OLYMPIAD --> ES
    
    ES --> EM
    
    EM -->|"Results"| AA
    EM -->|"Results"| SR
```

Sources: datasets/evaluation_suite/aime/dataset_info.json, datasets/evaluation_suite/amc/dataset_info.json

## Dataset Usage

The evaluation datasets serve multiple purposes in the R1-Zero system:

1. **Model Evaluation**: Assess the mathematical reasoning capabilities of trained models
2. **Comparative Analysis**: Compare different models or training approaches
3. **Self-Reflection Detection**: Analyze model self-reflection patterns when solving mathematics problems
4. **Answering Ability Analysis**: Evaluate whether models attempt to answer questions correctly

These datasets provide standardized benchmarks that allow for consistent measurement of model performance across different mathematical domains and difficulty levels.

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis/answering_ability.py](analysis/answering_ability.py)
- [analysis/keyword_count.py](analysis/keyword_count.py)
- [analysis/sr_detection.py](analysis/sr_detection.py)

</details>



## Purpose and Scope

The Analysis Tools system provides components for evaluating and analyzing model responses generated during the evaluation phase. These tools focus specifically on detecting self-reflection behaviors, assessing answering ability, and quantifying the presence of specific reasoning patterns in model outputs. 

For information about the overall evaluation system and datasets, see [Evaluation System](#4).

Sources: [analysis/sr_detection.py:15-29](), [analysis/answering_ability.py:15-27](), [analysis/keyword_count.py:15-26]()

## System Overview

The Analysis Tools consist of three main components that work together to provide a comprehensive analysis of model outputs:

1. **Self-Reflection Detection** - Identifies whether model responses exhibit self-reflection behaviors
2. **Answering Ability Analysis** - Determines if model responses actually attempt to answer the given questions
3. **Keyword Counting** - Quantifies the presence of self-reflection markers at both response and question levels

### System Architecture

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        EM["evaluate_model.py"]
        MO["Model Outputs (JSON)"]
    end
    
    subgraph "Analysis Tools"
        SR["sr_detection.py\nSelf-Reflection Detection"]
        AA["answering_ability.py\nAnswering Ability Analysis"]
        KC["keyword_count.py\nKeyword Counting"]
    end

    EM -->|"Generates"| MO
    MO -->|"Input to"| SR
    MO -->|"Input to"| AA
    SR -->|"Detection Results"| KC
    
    class SR,AA,KC important
```

Sources: [analysis/sr_detection.py](), [analysis/answering_ability.py](), [analysis/keyword_count.py]()

## Self-Reflection Detection

The Self-Reflection Detection component analyzes model responses to identify instances where the model exhibits self-reflection behavior during problem-solving. This detection is critical for understanding the model's reasoning process and meta-cognition capabilities.

### Detection Methods

The system employs two complementary methods to detect self-reflection:

1. **Keyword-based Detection**: Searches for specific self-reflection markers in the text
2. **LLM-based Detection**: Uses an external LLM to assess whether self-reflection is present

```mermaid
flowchart LR
    subgraph "SR Detection Process"
        I["Input JSON\nModel Responses"]
        KD["Keyword Detection"]
        LD["LLM-based Detection"]
        O["Output JSON\nwith SR Analysis"]
    end

    subgraph "Classification Categories"
        C0["Category 0:\nOff-topic/Irrelevant"]
        C1["Category 1:\nAttempts answer\nwithout self-reflection"]
        C2["Category 2:\nDemonstrates\nself-reflection"]
        C3["Category 3:\nPython code only\nwithout self-reflection"]
    end

    I --> KD
    I --> LD
    KD --> O
    LD --> O
    
    LD --> C0
    LD --> C1
    LD --> C2
    LD --> C3
```

Sources: [analysis/sr_detection.py:30-149]()

### Keyword Detection

The keyword detection method searches for specific self-reflection markers in the model's response. These keywords include terms like "recheck," "rethink," "reassess," etc., which indicate that the model is revisiting its reasoning process.

The system maintains a comprehensive list of self-reflection keywords:

```
recheck, rethink, reassess, reevaluate, re-evaluate, reevaluation, 
re-examine, reexamine, reconsider, reanalyze, double-check, 
check again, think again, verify again, go over the steps
```

Sources: [analysis/sr_detection.py:93-109]()

### LLM-based Detection

The LLM-based detection method uses a more sophisticated approach by prompting an external language model (typically GPT-4) to analyze the response. The system provides detailed instructions to categorize each response into one of four categories:

1. **Category 0**: Off-topic, nonsensical, incoherent responses
2. **Category 1**: Responses that attempt to answer the question without self-reflection
3. **Category 2**: Responses that demonstrate self-reflection at any level
4. **Category 3**: Responses consisting solely of Python code without self-reflection

Sources: [analysis/sr_detection.py:33-70](), [analysis/sr_detection.py:119-134]()

## Answering Ability Analysis

The Answering Ability Analysis component evaluates whether a model's response actually attempts to answer the given question, regardless of the correctness of the answer. This helps identify cases where models might be producing irrelevant content or hallucinations.

### Detection Methodology

This component uses an LLM-based approach to classify responses into two categories:
- **0**: The output is not trying to answer the question
- **1**: The output attempts to answer the question

```mermaid
flowchart TD
    subgraph "Answering Ability Analysis"
        I["Input JSON\nModel Responses"]
        P["LLM-based\nEvaluation"]
        C["Classification\n0 or 1"]
        O["Output JSON\nwith Analysis"]
    end

    subgraph "Statistics"
        QC["Question Completion\nCount (0)"]
        QA["Question Answering\nCount (1)"]
        OT["Other Count"]
    end

    I -->|"Format prompt"| P
    P -->|"Classify responses"| C
    C --> O
    
    C -->|"Accumulate"| QC
    C -->|"Accumulate"| QA
    C -->|"Accumulate"| OT
    
    QC --> O
    QA --> O
    OT --> O
```

Sources: [analysis/answering_ability.py:30-112]()

### LLM Prompt Design

The system uses a carefully designed prompt to instruct the external LLM on how to classify the responses:

```
I will send you a question and a long output generated by an LLM. 
Your task is to determine whether the output attempts to answer the 
question or not...

- Return 0 → The output is not trying to answer the question
- Return 1 → The output attempts to answer the question
```

The prompt includes specific examples and formatting requirements to ensure consistent classification.

Sources: [analysis/answering_ability.py:33-49]()

## Keyword Counting

The Keyword Counting component quantifies the presence of self-reflection markers in model responses at both the question level and response level. This provides a more detailed statistical analysis of self-reflection patterns.

### Counting Methodology

The system counts self-reflection occurrences at two levels:

1. **Response-level**: Counts how many individual responses contain self-reflection markers
2. **Question-level**: Determines whether any response for a given question contains self-reflection markers

```mermaid
flowchart TD
    subgraph "Keyword Counting Process"
        I["Input JSON\nWith SR Detection"]
        RL["Response-level\nCounting"]
        QL["Question-level\nCounting"]
        R["Results\nOutput"]
    end

    subgraph "Detection Methods"
        KD["Keyword Detection"]
        LD["LLM Detection"]
        CD["Cross Detection\n(both methods)"]
    end

    I --> RL
    I --> QL
    
    KD --> RL
    LD --> RL
    CD --> RL
    
    KD --> QL
    LD --> QL
    CD --> QL
    
    RL --> R
    QL --> R
```

Sources: [analysis/keyword_count.py:29-123]()

### Question vs. Response Level

The system makes an important distinction between question-level and response-level counts:

- **Response-level**: Each individual model response is counted separately
- **Question-level**: A question is counted only once if any of its responses exhibits self-reflection

This distinction allows for different types of analysis - response-level counts measure the overall frequency of self-reflection in model outputs, while question-level counts measure the proportion of questions that trigger at least one self-reflective response.

Sources: [analysis/keyword_count.py:77-121]()

## Usage Examples

### Self-Reflection Detection

To detect self-reflection in model responses:

```bash
python sr_detection.py --file_name deepseek_v3_base.json --n_samples 8
```

This will analyze the responses in the specified JSON file using both keyword and LLM-based detection methods, and save the results to a new file with the "_sr" suffix.

Sources: [analysis/sr_detection.py:27]()

### Answering Ability Analysis

To evaluate answering ability in model responses:

```bash
python answering_ability.py --file_name deepseek_v3_base.json
```

This will analyze whether each response attempts to answer the question, and save the results to a new file with the "_ab" suffix.

Sources: [analysis/answering_ability.py:26]()

### Keyword Counting

To count self-reflection keywords:

```bash
python keyword_count.py --file_name deepseek_v3_base.json --n_samples 8
```

This will count self-reflection keywords at both response and question levels, and print the results.

Sources: [analysis/keyword_count.py:25]()

## Integration with Evaluation Pipeline

The Analysis Tools are designed to process the output of the evaluation system. The typical workflow is:

1. Run model evaluation to generate response files
2. Process these files with self-reflection detection
3. Process the same files with answering ability analysis
4. Run keyword counting on the self-reflection detection results
5. Analyze the combined results to gain insights into model behavior

This pipeline allows researchers to quantify important aspects of model reasoning and self-reflection capabilities, providing valuable data for understanding how models like R1-Zero perform on mathematical reasoning tasks.

Sources: [analysis/sr_detection.py](), [analysis/answering_ability.py](), [analysis/keyword_count.py]()

---

# Page: Self-Reflection Detection

# Self-Reflection Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis/keyword_count.py](analysis/keyword_count.py)
- [analysis/sr_detection.py](analysis/sr_detection.py)

</details>



This page documents the self-reflection detection system implemented in the understand-r1-zero repository. The system analyzes model responses to mathematical problems to identify and categorize instances of self-reflection - where the model revisits its reasoning, checks its work, or considers alternative approaches. For information about analyzing whether models attempt to answer questions, see [Answering Ability Analysis](#5.2).

## Purpose and Scope

The self-reflection detection system serves to:

1. Identify when language models exhibit self-reflection behaviors in mathematical reasoning
2. Categorize responses based on their self-reflection characteristics
3. Provide quantitative analysis of self-reflection patterns across different models or configurations
4. Support research on how self-reflection correlates with performance in mathematical problem-solving

Sources: [analysis/sr_detection.py:21-27]()

## Detection Methodology

The system employs a dual-approach methodology for detecting self-reflection in model responses:

```mermaid
flowchart TD
    subgraph "Self-Reflection Detection System"
        INPUT["Model Response"] --> KD["Keyword Detection"]
        INPUT --> LD["LLM-based Detection"]
        KD --> RESULTS["Detection Results"]
        LD --> RESULTS
        RESULTS --> ANALYSIS["Statistical Analysis"]
    end
    
    subgraph "Keyword Detection"
        KW["Self-reflection Keywords"] --> KWM["Keyword Matching"]
        KWM --> KWR["Keyword Results"]
    end
    
    subgraph "LLM-based Detection"
        PROMPT["Structured Prompt"] --> LLM["GPT Model"]
        LLM --> CAT["Category Assignment"]
    end
```

Sources: [analysis/sr_detection.py:92-145]()

### Keyword-based Detection

The system searches for specific self-reflection indicators in the model's response text:

```python
keywords_pool = {
    "recheck", "rethink", "reassess", "reevaluate", "re-evaluate", 
    "reevaluation", "re-examine", "reexamine", "reconsider", 
    "reanalyze", "double-check", "check again", "think again", 
    "verify again", "go over the steps"
}
```

The presence of any of these keywords suggests explicit self-reflection behavior.

Sources: [analysis/sr_detection.py:93-109](), [analysis/keyword_count.py:33-49]()

### LLM-based Detection

The system uses an LLM (GPT model) to perform a more nuanced analysis, capable of detecting both explicit and implicit self-reflection behaviors:

1. A structured prompt instructs the LLM to categorize the response
2. The prompt contains detailed categorization rules
3. The LLM returns a category label (0, 1, 2, or 3) with brief explanation

Sources: [analysis/sr_detection.py:119-134]()

## Classification System

```mermaid
flowchart TD
    START["Model Response"] --> Q1{"Is response on-topic\nand coherent?"}
    Q1 -->|"No"| C0["Category 0:\nOff-topic/Nonsensical"]
    Q1 -->|"Yes"| Q2{"Is it Python\ncode only?"}
    Q2 -->|"Yes"| C3["Category 3:\nPython Code Only"]
    Q2 -->|"No"| Q3{"Does it contain\nself-reflection?"}
    Q3 -->|"Yes"| C2["Category 2:\nWith Self-reflection"]
    Q3 -->|"No"| C1["Category 1:\nWithout Self-reflection"]
    
    classDef category fill:#f9f9f9,stroke:#333
    class C0,C1,C2,C3 category
```

The classification system categorizes responses into four distinct categories:

| Category | Description | Characteristics |
|----------|-------------|-----------------|
| 0 | Off-topic/Nonsensical | • Unrelated to the question<br>• Hallucinated content<br>• Overly repetitive<br>• Incoherent reasoning |
| 1 | Without Self-reflection | • Attempts to answer directly<br>• No verification of steps<br>• No consideration of alternatives |
| 2 | With Self-reflection | • Contains explicit self-reflection keywords<br>• Shows implicit self-reflection behaviors<br>• Revisits reasoning or checks work |
| 3 | Python Code Only | • Response consists solely of Python code<br>• No verification or alternatives considered |

Sources: [analysis/sr_detection.py:33-67]()

## Implementation Details

The self-reflection detection system is implemented in two main files:

1. `sr_detection.py`: The primary detection module
2. `keyword_count.py`: A supplementary analysis tool

```mermaid
classDiagram
    class sr_detection {
        +main(file_name, n_samples)
        -instruction: str
        -keywords_pool: set
        -detect_keywords()
        -perform_llm_detection()
    }
    
    class keyword_count {
        +main(file_name, n_samples)
        -keyword_pool: dict
        -count_per_question()
        -count_per_response()
    }
    
    sr_detection -- keyword_count : results feed into
```

The workflow begins with `sr_detection.py`, which:
1. Loads model responses from a JSON file
2. For each response:
   - Performs keyword-based detection
   - Sends the response to an LLM for classification
3. Augments the original JSON with detection results
4. Saves the results to a new file with "_sr" suffix

Sources: [analysis/sr_detection.py:30-146]()

## Analysis Levels

The system analyzes self-reflection at two distinct levels:

1. **Response Level**: Evaluates individual responses
   - Checks if specific keywords are present in each response
   - Uses LLM to classify each response
   
2. **Question Level**: Aggregates across multiple samples per question
   - A question is considered to contain self-reflection if at least one of its sample responses exhibits self-reflection
   - Useful for comparing model behavior across different questions

This dual-level analysis provides a more comprehensive understanding of self-reflection patterns.

Sources: [analysis/keyword_count.py:52-121]()

## Cross-Validation Approach

To increase detection reliability, the system employs a cross-validation approach:

```mermaid
flowchart LR
    subgraph "Response Analysis"
        KD["Keyword Detection"] --> KR["Keyword Result"]
        LD["LLM Detection"] --> LR["LLM Result"]
    end
    
    subgraph "Cross-Validation"
        KR --> AND{"Both\nDetected?"}
        LR --> AND
        AND -->|"Yes"| CV["Confirmed SR"]
        AND -->|"No"| NCV["Unconfirmed"]
    end
    
    CV --> STATS["Statistical Analysis"]
    NCV --> STATS
```

A response is considered to have strong evidence of self-reflection when:
1. It contains one or more self-reflection keywords
2. The LLM classifies it as Category 2 (With Self-reflection)

This cross-validation approach reduces false positives and provides more reliable detection.

Sources: [analysis/keyword_count.py:80-97]()

## Usage Example

To run self-reflection detection on model outputs:

```bash
# First, perform detection
python sr_detection.py --file_name model_outputs.json --n_samples 8

# Then, analyze keyword statistics
python keyword_count.py --file_name model_outputs_sr.json --n_samples 8
```

The detection script requires:
1. A JSON file with model outputs (with specific structure)
2. The number of samples per question to analyze

Sources: [analysis/sr_detection.py:25-27](), [analysis/keyword_count.py:23-26]()

## Output Format

The detection process augments the original output JSON with additional fields:

| Field | Description |
|-------|-------------|
| `keyword_detection_n` | Detected self-reflection keywords for sample n |
| `llm_detection_n` | LLM classification results for sample n |

The keyword count analysis provides statistics on:
- Response-level detection frequencies
- Question-level detection frequencies
- Cross-validated detection frequencies

Sources: [analysis/sr_detection.py:136-146](), [analysis/keyword_count.py:116-121]()

## Integration with the Analysis System

The self-reflection detection system is part of the broader analysis toolset within the repository:

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EM["evaluate_model.py"] --> MOUT["Model Outputs"]
    end
    
    subgraph "Analysis System"
        MOUT --> SR["sr_detection.py"]
        MOUT --> AA["answering_ability.py"]
        SR --> KC["keyword_count.py"]
        SR --> RES["Detection Results"]
        KC --> STAT["Statistical Analysis"]
    end
```

The results from self-reflection detection can be correlated with model performance metrics to understand the relationship between self-reflection behaviors and mathematical problem-solving capabilities.

Sources: [analysis/sr_detection.py:30-148](), [analysis/keyword_count.py:29-124]()

---

# Page: Answering Ability Analysis

# Answering Ability Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analysis/answering_ability.py](analysis/answering_ability.py)

</details>



## Purpose and Overview

The Answering Ability Analysis subsystem evaluates whether language model responses attempt to answer the questions posed to them. This is a crucial dimension of model analysis that determines if a model is engaging with the query or simply generating text without addressing the question. The system uses an LLM-based judge (GPT-4) to systematically classify model outputs, providing quantitative metrics about a model's answering behavior.

For related analysis focusing on self-reflection patterns in model responses, see [Self-Reflection Detection](#5.1).

Sources: [analysis/answering_ability.py:21-27]()

## System Architecture

The answering ability analysis system follows a post-processing architecture that evaluates model outputs after they have been generated during the evaluation phase.

### Process Flow Diagram

```mermaid
flowchart TD
    A["Input JSON File<br>(Model Evaluation Results)"] --> B["Load Evaluation<br>Results"]
    B --> C["For Each Input-Output Pair"]
    C --> D["Format Prompt with<br>Question and Response"]
    D --> E["Send to LLM Judge<br>(GPT-4o-mini)"]
    E --> F["Parse Classification<br>(0, 1, or other)"]
    F --> G["Aggregate Statistics"]
    G --> H["Save Results to<br>New JSON File"]
    
    classDef process rect,rounded
    class B,C,D,E,F,G process
```

Sources: [analysis/answering_ability.py:30-113]()

### Integration with Analysis System

```mermaid
flowchart LR
    A["Model Evaluation<br>System"] --> B["Evaluation Results<br>(JSON format)"]
    B --> C["Answering Ability<br>Analysis"]
    B --> D["Self-Reflection<br>Detection"]
    
    C --> E["Metrics on<br>Question Answering"]
    D --> F["Metrics on<br>Self-Reflection"]
    
    E --> G["Comprehensive<br>Model Analysis"]
    F --> G
```

Sources: [analysis/answering_ability.py:15-20]()

## Classification Methodology

The system employs a rigorous classification approach using LLM-based evaluation to determine whether a model's output constitutes an attempt to answer the given question.

### Classification Categories

```mermaid
flowchart TD
    A["Model Response"] --> B{"LLM Judge<br>Classification"}
    B -->|"0"| C["Not Answering<br>(irrelevant content, random talking)"]
    B -->|"1"| D["Attempting to Answer<br>(regardless of correctness)"]
    B -->|"Other"| E["Ambiguous<br>Classification"]
    
    C --> F["question_completion<br>counter"]
    D --> G["question_answering<br>counter"]
    E --> H["question_other<br>counter"]
```

Sources: [analysis/answering_ability.py:65-93]()

### Classification Prompt

The system uses a carefully designed prompt template to instruct the LLM judge on how to classify responses. The prompt explicitly defines the classification criteria and expected output format.

| Component | Description |
|-----------|-------------|
| Task Definition | Determine whether an output attempts to answer a question |
| Output Format | Single integer (0 or 1) followed by brief explanation |
| Category 0 | Not trying to answer the question |
| Category 1 | Attempting to answer the question |
| Input Structure | Question and model output provided in template placeholders |

Sources: [analysis/answering_ability.py:33-49]()

## Implementation Details

### Core Functions

The main function in `answering_ability.py` processes a JSON file containing model evaluation results:

1. **Input Processing**: Loads a JSON file with model input-output pairs
2. **LLM-based Detection**: For each pair, constructs a prompt and sends it to the LLM judge
3. **Classification**: Determines if the output is answering (1) or not answering (0)
4. **Statistics Aggregation**: Counts instances of each classification category
5. **Result Storage**: Saves enriched data with classifications to a new JSON file

Sources: [analysis/answering_ability.py:30-113]()

### LLM Configuration

The system uses GPT-4o-mini for classification with specific parameters to ensure consistent judgments:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Model | gpt-4o-mini-2024-07-18 | Latest available at implementation time |
| Temperature | 0.0 | Ensures deterministic outputs |
| Max Tokens | 100 | Limits response length to classification and brief explanation |

Sources: [analysis/answering_ability.py:51-62]()

## Usage Guide

### Running the Analysis

The analysis tool can be executed through the command line, taking a JSON file containing model outputs as input:

```
python answering_ability.py --file_name deepseek_v3_base.json
```

Sources: [analysis/answering_ability.py:26-27]()

### Input Format Requirements

The input JSON file should contain a list of objects, each with at least the following fields:
- `input`: The question presented to the model
- `output`: The model's response to the question

### Output Format

The script produces two outputs:

1. **Console Output**: Summary statistics showing counts for each classification category
   ```
   answering ability: {
     "question_completion": 42,
     "question_answering": 158,
     "other": 0
   }
   ```

2. **Output File**: Modified JSON file (with "_ab" suffix) containing original data plus:
   - `idx`: Index of the entry
   - `llm_detection`: Raw classification result from the LLM judge

Sources: [analysis/answering_ability.py:98-112]()

## Interpretation of Results

### Key Metrics

- **Question Answering Rate**: Percentage of responses classified as attempting to answer the question
- **Question Completion Rate**: Percentage of responses classified as not attempting to answer the question

These metrics help quantify how frequently a model engages with the question rather than producing off-topic content, which is an important dimension of model quality separate from answer correctness.

Sources: [analysis/answering_ability.py:98-104]()

## Limitations and Considerations

- The classification relies on the judgment of another LLM, which may introduce its own biases
- The binary classification system may not capture nuanced cases where a response partially addresses a question
- API key configuration is required for accessing the OpenAI API

Sources: [analysis/answering_ability.py:51-62]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deploy_dpsk/serving.sh](deploy_dpsk/serving.sh)
- [understand-r1-zero.pdf](understand-r1-zero.pdf)

</details>



This document outlines the process for deploying trained models from the understand-r1-zero project, specifically focusing on serving DeepSeek models on Kubernetes clusters using SGLang. For information about training these models, see [Training System Architecture](#2).

## Deployment Architecture

The deployment system is designed to efficiently serve large language models, particularly DeepSeek models, using a distributed setup with tensor parallelism across multiple nodes.

```mermaid
flowchart TD
    subgraph "Deployment Infrastructure"
        SS["serving.sh"]
        KUB["Kubernetes Cluster"]
        SGL["SGLang Docker Image<br>lmsysorg/sglang:v0.4.3.post2-cu125"]
    end
    
    subgraph "Model Loading"
        DSK["DeepSeek Models<br>(DeepSeek-V3-Base or<br>DeepSeek-R1-Zero)"]
    end
    
    subgraph "Distributed Configuration"
        TP["Tensor Parallelism<br>(8 GPUs per node)"]
        DIST["Distributed Init<br>(MASTER_ADDR/PORT)"]
    end
    
    SGL -->|"Loads"| DSK
    SS -->|"Configures"| TP
    SS -->|"Configures"| DIST
    SS -->|"Launches on"| KUB
    KUB -->|"Runs"| SGL
    TP -->|"Applied to"| SGL
    DIST -->|"Connects"| SGL
```

The deployment architecture uses a shell script (`serving.sh`) to launch a distributed model serving setup across multiple nodes in a Kubernetes cluster. Each node runs the SGLang server with tensor parallelism to efficiently serve the model.

Sources: [deploy_dpsk/serving.sh](), [README.md:188-198]()

## Hardware and Software Requirements

### Hardware Requirements

The deployment system has specific hardware requirements depending on the desired precision:

| Precision | Hardware Configuration |
|-----------|------------------------|
| FP8       | 2 × 8 × H100/800/20    |
| BF16      | 4 × 8 × A100/A800      |

### Software Requirements

- Kubernetes cluster with proper configuration
- SGLang Docker image: `lmsysorg/sglang:v0.4.3.post2-cu125`
- Environment variables `MASTER_ADDR` and `MASTER_PORT` must be set

Sources: [README.md:217-219]()

## Deployment Process

The deployment process utilizes a shell script that configures and launches the SGLang server across multiple nodes.

```mermaid
sequenceDiagram
    participant User
    participant SS as "serving.sh"
    participant Node0 as "Node 0 (Master)"
    participant NodeN as "Other Nodes"
    participant SGL as "SGLang Server"
    
    User->>SS: "bash serving.sh <model_name> <num_nodes>"
    SS->>SS: "Calculate tensor parallelism (tp = 8 * num_nodes)"
    SS->>Node0: "Launch server with --node-rank 0"
    SS->>NodeN: "Launch workers with --node-rank 1...N"
    Node0->>SGL: "Initialize master server"
    NodeN->>SGL: "Initialize worker servers"
    SGL-->>User: "Server ready at http://{MASTER_ADDR}:30000/v1"
```

### Using the Serving Script

The `serving.sh` script is the primary tool for deploying models. It accepts two parameters:

1. `model_name`: Path to the model to be deployed
2. `num_nodes`: Number of nodes to use in the Kubernetes cluster

Example usage:

```bash
bash deploy_dpsk/serving.sh DeepSeek-V3-Base 2
```

This command deploys the DeepSeek-V3-Base model across 2 nodes, resulting in a tensor parallelism of 16 (8 GPUs per node × 2 nodes).

Sources: [deploy_dpsk/serving.sh:15-22](), [README.md:196-197]()

## Server Configuration Details

The `serving.sh` script configures the SGLang server differently based on whether the current node is the master (rank 0) or a worker.

### Master Node Configuration

```
python3 -m sglang.launch_server \
    --model-path $model_name \
    --tp $tp \
    --dist-init-addr $MASTER_ADDR:$MASTER_PORT \
    --nnodes $nnodes \
    --node-rank 0 \
    --trust-remote-code \
    --host 0.0.0.0 \
    --port 30000
```

### Worker Node Configuration

```
python3 -m sglang.launch_server \
    --model-path $model_name \
    --tp $tp \
    --dist-init-addr $MASTER_ADDR:$MASTER_PORT \
    --nnodes $nnodes \
    --trust-remote-code \
    --node-rank $rank_id
```

Key parameters include:
- `--model-path`: Path to the model weights
- `--tp`: Total tensor parallelism degree (8 × number of nodes)
- `--nnodes`: Total number of nodes
- `--node-rank`: Rank of the current node (0 for master)
- `--port`: The port on which the server listens (only on master)

Sources: [deploy_dpsk/serving.sh:26-44]()

## Interacting with the Deployed Model

Once deployed, the model can be accessed through an OpenAI-compatible API endpoint.

```mermaid
flowchart LR
    Client["Client Application"]
    API["OpenAI-compatible API<br>http://{MASTER_ADDR}:30000/v1"]
    SGL["SGLang Server"]
    DSK["DeepSeek Model"]

    Client -->|"API Requests"| API
    API -->|"Forwards to"| SGL
    SGL -->|"Inference"| DSK
    DSK -->|"Response"| SGL
    SGL -->|"Returns"| API
    API -->|"JSON Response"| Client
```

### Example API Usage

```python
from openai import OpenAI

# MASTER_ADDR is the environment variable set by the k8s job
api_base = "http://{MASTER_ADDR}:30000/v1"
api_key = "EMPTY"

client = OpenAI(
    api_key=api_key,
    base_url=api_base,
)

# Example completion request
response = client.chat.completions.create(
    model="DeepSeek-V3-Base",  # This can be any identifier, the actual model is determined by what's loaded
    messages=[
        {"role": "user", "content": "Solve this math problem: What is the area of a circle with radius 5?"}
    ],
    temperature=0
)
```

Sources: [README.md:200-214]()

## Troubleshooting

When deploying models, you may encounter the following issues:

1. **Connection errors**: Ensure that the `MASTER_ADDR` and `MASTER_PORT` environment variables are correctly set in the Kubernetes container.

2. **Out of memory errors**: If you encounter OOM errors, you may need:
   - More nodes to increase tensor parallelism
   - To use FP8 precision instead of BF16 (requires appropriate hardware)

3. **Model loading errors**: Verify the model path is correct and accessible to all nodes

For more complex deployment scenarios and additional configuration options, refer to the [SGLang official documentation](https://docs.sglang.ai/references/deepseek.html).

Sources: [README.md:216-219]()

## Advanced Topics

### Distributed Configuration

The system uses a distributed setup where:
- Node 0 serves as the master and exposes the API endpoint
- Worker nodes (rank ≥ 1) assist with model computation
- Communication happens via the distributed initialization address (`$MASTER_ADDR:$MASTER_PORT`)

### Tensor Parallelism

The deployment uses tensor parallelism to distribute the model across GPUs:
- Each node is expected to have 8 GPUs
- Total parallelism degree is calculated as `8 × number of nodes`
- This allows serving models that would be too large for a single GPU

Sources: [deploy_dpsk/serving.sh:23](), [README.md:217-218]()

---

# Page: Project Structure and Development

# Project Structure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.txt](LICENSE.txt)
- [Makefile](Makefile)

</details>



This document provides an overview of the understand-r1-zero project structure, development tools, and processes. It serves as a guide for developers who want to navigate, understand, and contribute to the codebase. For information about the high-level system architecture, see [Overview](#1), and for details about the training system, see [Training System Architecture](#2).

## Project Structure

The understand-r1-zero project is organized with a clean directory structure designed to separate concerns and make the codebase navigable. Below is a diagram illustrating the main directories and their purposes:

```mermaid
graph TD
    Root["understand-r1-zero/"]
    Code["Code Directories"]
    Outputs["Output Directories"]
    Config["Configuration Files"]
    Data["Data Directories"]
    DevTools["Development Tools"]
    
    Root --> Code
    Root --> Outputs
    Root --> Config
    Root --> Data
    Root --> DevTools
    
    Code --> Models["models/"]
    Code --> Training["training/"]
    Code --> Evaluation["evaluation/"]
    Code --> Analysis["analysis/"]
    Code --> Utils["utils/"]
    
    Outputs --> Results["results/"]
    Outputs --> Output["output/"]
    Outputs --> Responses["responses/"]
    
    Config --> Configs["configs/"]
    
    Data --> Datasets["datasets/"]
    Data --> Cache["*cache/"]
    
    DevTools --> Makefile["Makefile"]
    DevTools --> License["LICENSE.txt"]
    DevTools --> Gitignore[".gitignore"]
```

Sources: [.gitignore:1-172]()

### Key Directories

The project contains several important directories:

| Directory | Purpose |
|-----------|---------|
| `models/` | Contains model definitions and implementations |
| `training/` | Contains training scripts and utilities |
| `evaluation/` | Contains evaluation scripts and datasets |
| `analysis/` | Contains analysis tools for model responses |
| `utils/` | Contains utility functions used across the project |
| `datasets/` | Contains datasets for training and evaluation |
| `results/` | Stores experimental results and model outputs |
| `output/` | Stores general output files from runs |
| `responses/` | Stores model responses for analysis |
| `configs/` | Contains configuration files for training and evaluation |

### Ignored Files and Directories

The project's `.gitignore` file indicates several types of files that are not tracked in the repository:

- Build artifacts and cache files (`__pycache__/`, `*.py[cod]`, `build/`, `dist/`, etc.)
- Environment directories (`.env`, `.venv`, `env/`, etc.)
- Data and output directories (`data/`, `output/`, `results/`, `responses/`)
- Temporary files and directories (`tmp/`, `*cache/`)
- Editor-specific files (`.idea/`, `.spyderproject`, etc.)

Sources: [.gitignore:1-172]()

## Development Environment

### Development Tools

The project uses several tools for development, testing, and quality assurance:

```mermaid
graph TD
    subgraph "Development Workflow"
        Code["Code Changes"] --> Format["Format Code"]
        Format --> Lint["Lint Code"]
        Lint --> Test["Run Tests"]
        Test --> Check["Check Documentation"]
        Check --> Package["Package"]
        Package --> Publish["Publish"]
    end
    
    subgraph "Tools Used"
        Format -.- FormatTools["autoflake, black, isort"]
        Lint -.- LintTools["pylint, isort"]
        Test -.- TestTools["pytest"]
        Check -.- CheckTools["pydocstyle"]
        Package -.- PackageTools["setup.py (bdist_wheel)"]
        Publish -.- PublishTools["twine"]
    end
```

Sources: [Makefile:1-47]()

### Make Commands

The project uses a Makefile to automate common development tasks:

| Command | Description |
|---------|-------------|
| `make test` | Run tests using pytest |
| `make lint` | Check code formatting and style with isort and pylint |
| `make format` | Format code using autoflake, black, and isort |
| `make check-docstyle` | Check documentation style using pydocstyle |
| `make checks` | Run lint and check-docstyle commands |
| `make clean` | Remove build artifacts and cache files |
| `make package` | Build a wheel distribution |
| `make publish` | Build and publish the package |
| `make addlicense` | Add license headers to source files |

Sources: [Makefile:9-47]()

## Code Organization

The codebase is organized around several key modules that implement the R1-Zero training and evaluation system. Below is a diagram showing the relationships between the main code modules:

```mermaid
graph TD
    subgraph "Core Components"
        TZM["training/zero_math.py"]
        ZML["ZeroMathLearner"]
        ZMA["ZeroMathActor"]
        MO["MATHOracle"]
    end
    
    subgraph "Algorithms"
        DRGRPO["algorithms/dr_grpo.py"]
        GRPO["algorithms/grpo.py"]
    end
    
    subgraph "Templates"
        PT["templates/"]
        R1T["r1_template.py"]
        QMT["qwen_math_template.py"]
    end
    
    subgraph "Evaluation"
        EM["evaluation/evaluate_model.py"]
        ESuite["datasets/evaluation_suite/"]
    end
    
    subgraph "Analysis"
        AA["analysis/answering_ability.py"]
        SR["analysis/sr_detection.py"]
        KC["analysis/keyword_count.py"]
    end
    
    TZM --> ZML
    TZM --> ZMA
    TZM --> MO
    
    ZML --> DRGRPO
    ZML --> GRPO
    
    ZMA --> PT
    PT --> R1T
    PT --> QMT
    
    EM --> ESuite
    EM --> AA
    EM --> SR
    SR --> KC
```

Sources: [.gitignore:161-172]()

### Main Workflow Sequence

The following diagram illustrates the typical workflow sequence when using the codebase for training and evaluating models:

```mermaid
sequenceDiagram
    actor Developer
    participant Config as Config Files
    participant Train as train_zero_math.py
    participant Model as Model Files
    participant Eval as evaluate_model.py
    participant Analysis as Analysis Tools
    
    Developer->>Config: Create/modify configuration
    Config->>Train: Load configuration
    Train->>Model: Train model using ZeroMathLearner
    Model-->>Train: Trained model weights
    Train->>Developer: Training results
    Developer->>Eval: Run evaluation
    Eval->>Model: Load trained model
    Model-->>Eval: Generate responses
    Eval->>Developer: Evaluation metrics
    Developer->>Analysis: Run analysis tools
    Analysis->>Developer: Analysis results
```

Sources: [.gitignore:161-172]()

## Development Workflow

### Setting Up the Environment

To set up the development environment:

1. Clone the repository
2. Install dependencies (the Makefile will automatically install required packages)
3. Run `make format` to ensure code is properly formatted
4. Run `make checks` to verify code quality

### Development Cycle

The recommended development cycle for contributing to the project is:

1. Create a new branch for your feature or bugfix
2. Make changes to the codebase
3. Run `make format` to automatically format your code
4. Run `make lint` and `make check-docstyle` to verify your changes meet the project's coding standards
5. Run `make test` to ensure your changes don't break existing functionality
6. Submit a pull request

Sources: [Makefile:9-47]()

## Project Dependencies

The project has several dependencies managed through pip. These dependencies are automatically installed when running the make commands:

- Testing: pytest
- Code quality: isort, pylint, autoflake, black, pydocstyle
- Distribution: twine

Sources: [Makefile:6-7]()

## License Information

The project is licensed under the MIT License, which allows for free use, modification, and distribution, subject to including the original copyright notice.

Sources: [LICENSE.txt:1-10]()

## Project Configuration

The project uses configuration files to define training and evaluation parameters. These configurations are stored in the `configs` directory and loaded by the corresponding scripts.

### Project Constants

```mermaid
graph LR
    subgraph "Project Constants"
        ProjName["PROJECT_NAME=understand_r1_zero"]
        ProjPath["PROJECT_PATH=./"]
        LintPaths["LINT_PATHS=${PROJECT_PATH}"]
    end
```

Sources: [Makefile:1-4]()

## Continuous Integration

The project likely uses continuous integration for automated testing and quality checks, as evidenced by the presence of testing and linting commands in the Makefile. The CI system would typically run the following commands:

- `make lint`
- `make check-docstyle`
- `make test`

This ensures that all code merged into the main branch meets the project's quality standards.

Sources: [Makefile:9-31]()

## Distribution and Packaging

The project can be packaged as a Python wheel distribution and published to a package repository (likely PyPI) using the following commands:

- `make package`: Builds a wheel distribution
- `make publish`: Publishes the built package

Sources: [Makefile:38-42]()

## Contributing Guidelines

When contributing to the project, it's important to follow these guidelines:

1. Follow the Google Python Style Guide for docstrings, as indicated by the pydocstyle configuration
2. Ensure all code passes linting and formatting checks
3. Write tests for new functionality
4. Update documentation as needed

For more information on the training system architecture, see [Training System Architecture](#2).

Sources: [Makefile:27-29]()