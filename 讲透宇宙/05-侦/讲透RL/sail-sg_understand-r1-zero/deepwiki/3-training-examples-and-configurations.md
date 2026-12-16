<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/understand-r1-zero · page 3 Training Examples and Configurations · fetched 2026-11-13 -->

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

