<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/understand-r1-zero · page 2 Training System Architecture · fetched 2026-11-13 -->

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

