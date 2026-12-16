<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 2 Training Systems · fetched 2026-11-19 -->

# Training Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [README.md](README.md)
- [ai-framework/pytorch/install.md](ai-framework/pytorch/install.md)
- [llm-algo/glm4.md](llm-algo/glm4.md)
- [llm-algo/qwen2.md](llm-algo/qwen2.md)
- [llm-localization/ascend/firefly-ascend.md](llm-localization/ascend/firefly-ascend.md)
- [llm-localization/ascend/mindformers/trick.md](llm-localization/ascend/mindformers/trick.md)
- [llm-train/README.md](llm-train/README.md)
- [llm-train/peft/Prefix-Tuning.md](llm-train/peft/Prefix-Tuning.md)
- [llmops/FAQ.md](llmops/FAQ.md)
- [paper/README.md](paper/README.md)
- [pic/damodel.jpeg](pic/damodel.jpeg)
- [pic/llm-action-v4.jpg](pic/llm-action-v4.jpg)
- [pic/llm/model/llm-timeline-v2.png](pic/llm/model/llm-timeline-v2.png)
- [pic/llm/train/pretrain/llm-pretrain-pipeline-v2.png](pic/llm/train/pretrain/llm-pretrain-pipeline-v2.png)

</details>



This document provides an overview of the Large Language Model (LLM) training components and techniques available in the `llm-action` repository. It covers different training approaches, distributed training strategies, parameter-efficient fine-tuning methods, and training optimization techniques.

## Training Approaches Overview

The repository supports multiple approaches for training and adapting LLMs, ranging from full-parameter updates to alignment with human preferences.

```mermaid
flowchart TD
    A["LLM Training"] --> B["Pre-training"]
    A --> C["Fine-tuning"]
    A --> D["Alignment"]
    
    C --> C1["Full Fine-tuning"]
    C --> C2["Parameter-Efficient Fine-tuning"]
    
    C2 --> P1["LoRA"]
    C2 --> P2["P-Tuning v2"]
    C2 --> P3["QLoRA"]
    C2 --> P4["Prefix Tuning"]
    C2 --> P5["GaLore"]
    
    D --> D1["RLHF"]
    D --> D2["DPO"]
    D --> D3["GRPO"]
```

Sources: [README.md:100-165](), [README.md:19-27]()

### Pre-training
Pre-training involves training a model from scratch or continuing pre-training on a large corpus. The repository provides implementations for models like LLaMA, Bloom, and GPT2 [README.md:108-113]().

### Fine-tuning
Fine-tuning adapts a pre-trained model to specific tasks:
1.  **Full Fine-tuning**: Updates all model parameters (e.g., Stanford Alpaca 7B) [README.md:108-108]().
2.  **Parameter-Efficient Fine-tuning (PEFT)**: Updates a small subset of parameters (LoRA, QLoRA, P-Tuning v2) [README.md:115-132](). For details, see [Parameter-Efficient Fine-Tuning](#2.2).

### Alignment Training
Alignment techniques ensure model outputs follow human intent:
- **RLHF**: Reinforcement Learning from Human Feedback, supported via DeepSpeed-Chat [README.md:164-173]().
- **DPO/GRPO**: Direct Preference Optimization and Group Relative Policy Optimization for efficient alignment [README.md:27-27]().

## Distributed Training Frameworks

Training large models requires distributing the workload across multiple GPUs or NPUs.

```mermaid
graph TD
    subgraph "Distributed Frameworks"
        DS["DeepSpeed"]
        M-LM["Megatron-LM"]
        M-DS["Megatron-DeepSpeed"]
        MF["MindFormers (Ascend)"]
    end

    subgraph "Code Entities"
        DS_Config["deepspeed_config.json"]
        M_Train["pretrain_gpt.py"]
        MF_Yaml["qwen2_5_72b_config.yaml"]
    end

    DS --- DS_Config
    M-LM --- M_Train
    MF --- MF_Yaml
```

Sources: [README.md:134-150](), [llm-localization/ascend/mindformers/trick.md:5-19]()

### Frameworks Supported
- **DeepSpeed**: Features ZeRO (Zero Redundancy Optimizer) stages 1, 2, and 3 [README.md:134-150]().
- **Megatron-LM**: Specialized in Tensor and Pipeline parallelism [README.md:144-144]().
- **MindFormers**: Huawei Ascend-specific training framework [llm-localization/ascend/mindformers/trick.md:5-19]().

For details on parallelism strategies, see [Distributed Training](#2.1).

## Parameter-Efficient Fine-Tuning (PEFT)

PEFT methods reduce the memory footprint by only training auxiliary weights.

```mermaid
graph TD
    subgraph "PEFT Logic"
        LoRA["LoRA (Low-Rank)"]
        PT2["P-Tuning v2"]
        PreT["Prefix Tuning"]
    end

    subgraph "Implementation Space"
        L_Code["peft/tuners/lora.py"]
        P_Code["Prefix-Tuning.md"]
        SFT_Arg["--sft_type=lora"]
    end

    LoRA --- L_Code
    PT2 --- SFT_Arg
    PreT --- P_Code
```

Sources: [README.md:115-132](), [llm-train/peft/Prefix-Tuning.md:1-10]()

- **LoRA/QLoRA**: Adds low-rank matrices; QLoRA uses 4-bit quantization [README.md:123-132]().
- **P-Tuning v2**: Uses deep prompt tuning for better performance on small models like ChatGLM-6B [README.md:121-121]().

For details, see [Parameter-Efficient Fine-Tuning](#2.2).

## Data Engineering

High-quality data is critical for both pre-training and fine-tuning.

- **Data Processing**: Deduplication, filtering, and cleaning of large-scale corpora [README.md:39-40]().
- **Data Selection**: Techniques like **LESS** for selecting high-influence samples for fine-tuning [README.md:40-40]().
- **Formatting**: Supporting SFT datasets (e.g., Alpaca format) and chat templates using Jinja [README.md:108-108]().

For details, see [Data Engineering](#2.3).

## Training Optimization Techniques

The repository highlights several techniques to improve training efficiency:

- **Mixed Precision**: Using FP16 or BF16 to speed up computation and reduce memory [llm-localization/ascend/mindformers/trick.md:14-14]().
- **Gradient Checkpointing**: Trading compute for memory by not storing intermediate activations.
- **FlashAttention**: Optimized attention kernels for faster throughput.
- **Throughput Calculation**: Calculated as `global_batch_size / device_num / per_step_seconds` [llm-localization/ascend/mindformers/trick.md:17-19]().

Sources: [llm-localization/ascend/mindformers/trick.md:17-19](), [README.md:26-26]()

## Practical Training Execution

A standard training bootstrap script (`bootstrap-llm.sh`) manages the environment and execution parameters:

| Parameter | Description |
| :--- | :--- |
| `--sft_type` | Type of fine-tuning (full, lora, etc.) |
| `--pre_model_path` | Path to the base model weights |
| `--train_dataset_path` | S3 or local path to training data |
| `--global_batch_size` | `batch_size * DP * micro_batch_num` |

Sources: [llm-localization/ascend/mindformers/trick.md:5-14](), [README.md:102-113]()

---

