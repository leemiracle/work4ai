<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 3 LLM Post-Training · fetched 2026-11-13 -->

# LLM Post-Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/dpo.py](agilerl/algorithms/dpo.py)
- [agilerl/algorithms/grpo.py](agilerl/algorithms/grpo.py)
- [agilerl/algorithms/ppo_llm.py](agilerl/algorithms/ppo_llm.py)
- [agilerl/algorithms/reinforce_llm.py](agilerl/algorithms/reinforce_llm.py)
- [agilerl/algorithms/sft.py](agilerl/algorithms/sft.py)
- [docs/api/algorithms/grpo.rst](docs/api/algorithms/grpo.rst)
- [docs/api/algorithms/gspo.rst](docs/api/algorithms/gspo.rst)
- [docs/api/algorithms/llmppo.rst](docs/api/algorithms/llmppo.rst)
- [docs/api/algorithms/llmreinforce.rst](docs/api/algorithms/llmreinforce.rst)
- [docs/llm_finetuning/index.rst](docs/llm_finetuning/index.rst)
- [docs/tutorials/llm_finetuning/grpo_finetuning.rst](docs/tutorials/llm_finetuning/grpo_finetuning.rst)
- [docs/tutorials/llm_finetuning/grpo_hpo.rst](docs/tutorials/llm_finetuning/grpo_hpo.rst)
- [docs/tutorials/llm_finetuning/index.rst](docs/tutorials/llm_finetuning/index.rst)
- [tests/test_algorithms/test_llms/test_dpo.py](tests/test_algorithms/test_llms/test_dpo.py)
- [tests/test_algorithms/test_llms/test_grpo.py](tests/test_algorithms/test_llms/test_grpo.py)

</details>



This page provides a high-level overview of AgileRL's capabilities for Large Language Model (LLM) post-training, encompassing various fine-tuning algorithms, environment integration, specialized kernels, and model architecture handling. LLM post-training in AgileRL focuses on enhancing reasoning capabilities and aligning models with human preferences through reinforcement learning (RL), preference-based learning, and supervised fine-tuning (SFT).

The core idea is to treat LLMs as agents that learn to optimize rewards by generating sequences of tokens. This approach allows models to develop emergent behaviors and sophisticated reasoning patterns through trial and error, rather than relying solely on supervised examples.

## LLM Algorithms

AgileRL provides a suite of algorithms tailored for LLM post-training, building upon the `LLMAlgorithm` base class [agilerl/algorithms/core/base.py:36-36](). These algorithms address different aspects of fine-tuning, from direct policy optimization to preference-based learning and supervised methods.

The available algorithms include:
- **GRPO (Group Relative Policy Optimization)**: An efficient PPO variant that eliminates the critic network by normalizing rewards across a batch of samples and uses group-based evaluation to reduce variance [agilerl/algorithms/grpo.py:170-174]().
- **GSPO (Group Sequence Policy Optimization)**: A specialization of GRPO focusing on sequence-level importance ratios.
- **CISPO (Clamped Importance-Weighted Sequence Policy Optimization)**: Another GRPO specialization using a clamped importance-weighted log-probability objective.
- **PPO (Proximal Policy Optimization)**: A standard RL algorithm adapted for LLMs, often using a learned value head for advantage estimation [agilerl/algorithms/ppo_llm.py:67-68]().
- **REINFORCE**: A policy gradient method for LLMs, often incorporating Return Batch Normalization (ReBN) for stable updates [agilerl/algorithms/reinforce_llm.py:64-67]().
- **DPO (Direct Preference Optimization)**: A preference-based algorithm that directly optimizes a policy to align with human preferences without explicit reward modeling [agilerl/algorithms/dpo.py:44-45]().
- **SFT (Supervised Fine-Tuning)**: A foundational supervised learning approach that trains LLMs via token-level cross-entropy loss on prompt-response pairs [agilerl/algorithms/sft.py:42-45]().

For detailed documentation on each algorithm, including their loss variants, importance sampling levels, and advantage granularity, see [LLM Algorithms (GRPO, GSPO, CISPO, PPO, REINFORCE, DPO, SFT)](#3.1).

## LLM Environments and Rollouts

AgileRL's `llm_envs` module provides the necessary harness to integrate LLMs with reinforcement learning environments. This includes tools for managing environment servers, collecting rollouts, and logging completion data. The system supports various types of environments, including those for reasoning tasks, QA, and dataset-driven scenarios.

The `RolloutHarness` [tests/test_algorithms/test_llms/test_grpo.py:160-160]() class is central to this, converting datasets into Gymnasium-style environments. It defines how prompts are presented, how LLM completions are processed, and how rewards are calculated.

```mermaid
graph TD
    subgraph "LLM Post-Training Stack"
        A[LLM Algorithms] --> B[LLM Environments & Rollouts]
        B --> C[LLM Kernels, LoRA & Quantization]
        C --> D[Model Architectures & Runtime Dispatch]
    end

    subgraph "LLM Algorithms"
        GRPO_ALG["`GRPO`"]
        PPO_ALG["`PPO`"]
        REINFORCE_ALG["`REINFORCE`"]
        DPO_ALG["`DPO`"]
        SFT_ALG["`SFT`"]
    end

    subgraph "LLM Environments & Rollouts"
        LLM_ENVS_MODULE["`agilerl/llm_envs`"]
        ROLLOUT_HARNESS["`RolloutHarness`"]
        DATASET_ENV["`DatasetEnv`"]
        ENV_SERVERS["`Env Servers`"]
        COLLECTORS["`Collectors`"]
        RUBRICS["`Rubrics`"]
        QA_ENVS["`QA/Dataset Envs`"]
        LOGGING_PIPELINE["`Completion Logging Pipeline`"]
    end

    GRPO_ALG --> LLM_ENVS_MODULE
    PPO_ALG --> LLM_ENVS_MODULE
    REINFORCE_ALG --> LLM_ENVS_MODULE
    DPO_ALG --> LLM_ENVS_MODULE
    SFT_ALG --> LLM_ENVS_MODULE

    LLM_ENVS_MODULE --> ROLLOUT_HARNESS
    LLM_ENVS_MODULE --> DATASET_ENV
    LLM_ENVS_MODULE --> ENV_SERVERS
    LLM_ENVS_MODULE --> COLLECTORS
    LLM_ENVS_MODULE --> RUBRICS
    LLM_ENVS_MODULE --> QA_ENVS
    LLM_ENVS_MODULE --> LOGGING_PIPELINE
```
Sources: [agilerl/llm_envs](), [tests/test_algorithms/test_llms/test_grpo.py:160-160](), [agilerl/algorithms/dpo.py:21-21]()

For a deeper dive into the `agilerl/llm_envs` harness, OpenEnv integration, environment servers, collectors, rubrics, QA/dataset environments, and the LLM rollout/completion logging pipeline, refer to [LLM Environments and Rollouts](#3.2).

## LLM Kernels, LoRA and Quantization

To optimize performance and memory usage during LLM fine-tuning, AgileRL leverages specialized kernels, LoRA (Low-Rank Adaptation) techniques, and quantization options.

Key features include:
- **Fused LoRA/MoE-LoRA Operations**: Efficiently integrates LoRA adapters, including support for Mixture-of-Experts (MoE) architectures.
- **Fused Loss and Logprobs**: Utilizes optimized kernels (e.g., from `liger-kernel`) for memory-efficient computation of loss and log-probabilities, especially critical for large sequence lengths [agilerl/algorithms/grpo.py:23-28](), [agilerl/algorithms/ppo_llm.py:21-30](), [agilerl/algorithms/reinforce_llm.py:20-29](), [agilerl/algorithms/dpo.py:40-41](), [agilerl/algorithms/sft.py:36-40]().
- **vLLM Colocation**: Enables efficient co-location of the training process with vLLM for accelerated inference during rollouts.
- **LoRA Merging**: Tools for merging LoRA adapters back into the base model.
- **Quantization Options**: Support for various quantization schemes (e.g., 4-bit, 8-bit) to reduce memory footprint, often via `BitsAndBytesConfig` [agilerl/algorithms/ppo_llm.py:47-47](), [agilerl/algorithms/reinforce_llm.py:46-46]().

```mermaid
graph TD
    subgraph "LLM Kernels, LoRA & Quantization"
        KERNELS_MODULE["`agilerl/algorithms/core/llm_ops`"]
        LIGER_KERNEL["`liger-kernel`"]
        FUSED_LORA["`Fused LoRA/MoE-LoRA Ops`"]
        FUSED_LOSS_LOGPROBS["`Fused Loss & Logprobs`"]
        VLLM_COLOCATION["`vLLM Colocation`"]
        LORA_MERGING["`LoRA Merging`"]
        QUANTIZATION_OPTIONS["`Quantization Options`"]
        LLM_UTILS["`agilerl/utils/llm_utils`"]
    end

    KERNELS_MODULE --> LIGER_KERNEL
    KERNELS_MODULE --> FUSED_LORA
    KERNELS_MODULE --> FUSED_LOSS_LOGPROBS
    VLLM_COLOCATION --> LLM_UTILS
    LORA_MERGING --> LLM_UTILS
    QUANTIZATION_OPTIONS --> LLM_UTILS

    FUSED_LOSS_LOGPROBS -- "Used by" --> GRPO_ALG
    FUSED_LOSS_LOGPROBS -- "Used by" --> PPO_ALG
    FUSED_LOSS_LOGPROBS -- "Used by" --> REINFORCE_ALG
    FUSED_LOSS_LOGPROBS -- "Used by" --> DPO_ALG
    FUSED_LOSS_LOGPROBS -- "Used by" --> SFT_ALG
```
Sources: [agilerl/algorithms/grpo.py:23-28](), [agilerl/algorithms/ppo_llm.py:21-30](), [agilerl/algorithms/reinforce_llm.py:20-29](), [agilerl/algorithms/dpo.py:40-41](), [agilerl/algorithms/sft.py:36-40](), [agilerl/algorithms/ppo_llm.py:47-47](), [agilerl/algorithms/reinforce_llm.py:46-46]()

For an in-depth look at fused LoRA/MoE-LoRA operations, fused loss and logprobs, vLLM colocation, LoRA merging, quantization options, and `llm_utils`, see [LLM Kernels, LoRA and Quantization](#3.3).

## Model Architectures and Runtime Dispatch

The `agilerl/architectures` module provides a catalog of supported LLM architectures and mechanisms for runtime configuration and dispatch. This allows AgileRL to work with a variety of HuggingFace `PreTrainedModel` [agilerl/algorithms/grpo.py:21-21]() and PEFT `PeftModel` [agilerl/algorithms/grpo.py:20-20]() models.

Key aspects include:
- **Model Catalog**: A registry of compatible LLM architectures.
- **Runtime Configuration**: Dynamic loading and configuration of models based on specified parameters.
- **Dispatch Mechanisms**: Efficiently routes requests to the appropriate model implementation.
- **Expert Kernels**: Integration with specialized kernels for models like Nemotron-H Mamba and GPT-OSS.

For comprehensive details on the model catalog, runtime configuration, dispatch mechanisms, and expert kernels, refer to [Model Architectures and Runtime Dispatch](#3.4).

Sources: [agilerl/architectures](), [agilerl/algorithms/grpo.py:20-21]()

---

