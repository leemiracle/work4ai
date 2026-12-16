<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page PPO and Online RL Methods · fetched 2026-11-19 -->

# PPO and Online RL Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Elastic.md](docs/source/BestPractices/Elastic.md)
- [docs/source/Instruction/Pre-training-and-Fine-tuning.md](docs/source/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source/Instruction/RLHF.md](docs/source/Instruction/RLHF.md)
- [docs/source_en/BestPractices/Elastic.md](docs/source_en/BestPractices/Elastic.md)
- [docs/source_en/Instruction/Pre-training-and-Fine-tuning.md](docs/source_en/Instruction/Pre-training-and-Fine-tuning.md)
- [docs/source_en/Instruction/RLHF.md](docs/source_en/Instruction/RLHF.md)
- [examples/train/rlhf/ppo/full.sh](examples/train/rlhf/ppo/full.sh)
- [examples/train/rlhf/ppo/lora.sh](examples/train/rlhf/ppo/lora.sh)
- [swift/megatron/trainers/dpo_trainer.py](swift/megatron/trainers/dpo_trainer.py)
- [swift/megatron/trainers/kto_trainer.py](swift/megatron/trainers/kto_trainer.py)
- [swift/megatron/trainers/reward_trainer.py](swift/megatron/trainers/reward_trainer.py)
- [swift/megatron/trainers/trainer.py](swift/megatron/trainers/trainer.py)
- [swift/rlhf_trainers/dpo_trainer.py](swift/rlhf_trainers/dpo_trainer.py)
- [swift/rlhf_trainers/kto_trainer.py](swift/rlhf_trainers/kto_trainer.py)
- [swift/rlhf_trainers/ppo_trainer.py](swift/rlhf_trainers/ppo_trainer.py)
- [swift/rlhf_trainers/reward_trainer.py](swift/rlhf_trainers/reward_trainer.py)
- [swift/rlhf_trainers/rlhf_mixin.py](swift/rlhf_trainers/rlhf_mixin.py)
- [tests/general/test_selective_log_softmax.py](tests/general/test_selective_log_softmax.py)
- [tests/test_align/test_dpo_exo_loss.py](tests/test_align/test_dpo_exo_loss.py)
- [tests/test_align/test_rlhf_loss.py](tests/test_align/test_rlhf_loss.py)
- [tests/utils/test_dpo_discopop_loss.py](tests/utils/test_dpo_discopop_loss.py)
- [tests/utils/test_dpo_precompute.py](tests/utils/test_dpo_precompute.py)

</details>



## Purpose and Scope

This page documents **Proximal Policy Optimization (PPO)** training and **Reward Model (RM)** training within the `ms-swift` RLHF framework. These methods represent the "online" RL suite where a policy generates responses evaluated in real-time. Both are accessed via the `swift rlhf` command using `--rlhf_type ppo` or `--rlhf_type rm` [swift/pipelines/train/rlhf.py:23-25]().

PPO in `ms-swift` follows an actor-critic architecture where a policy model (actor) is optimized based on scores from a separate reward model. For group-based policy optimization (GRPO) using rule-based or external reward signals, see [4.3.1](). For offline methods like DPO, see [4.3.2]().

---

## System Architecture and Code Entities

The PPO and RM workflows are managed by the `SwiftRLHF` pipeline class, which handles model initialization, adapter preparation, and trainer dispatch [swift/pipelines/train/rlhf.py:23-25]().

### Code Entity Mapping

The following diagram bridges the user-facing CLI commands to the internal Python classes responsible for model orchestration and training loops.

**Diagram 1: CLI-to-Trainer Code Entity Mapping**
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language & CLI Space"]
        input_ppo["PPO CLI Command: swift rlhf --rlhf_type ppo"]
        input_rm["RM CLI Command: swift rlhf --rlhf_type rm"]
    end

    subgraph PipelineSpace ["Pipeline Orchestration (swift/pipelines/train/rlhf.py)"]
        SRLHF["SwiftRLHF"]
        PMT["_prepare_model_tokenizer"]
        PSM["_prepare_single_model"]
    end

    subgraph CodeEntitySpace ["Trainer Implementation Space (swift/rlhf_trainers/)"]
        PPOT["PPOTrainer (subclass of HFPPOTrainer in swift/rlhf_trainers/ppo_trainer.py)"]
        RT["RewardTrainer (in swift/rlhf_trainers/reward_trainer.py)"]
        MIXIN["RLHFTrainerMixin (in swift/rlhf_trainers/rlhf_mixin.py)"]
    end

    input_ppo & input_rm --> SRLHF
    SRLHF --> PMT
    PMT --> PSM
    
    PSM -- "task_type='seq_cls'" --> RT
    PMT -- "rlhf_type='ppo'" --> PPOT
    PPOT & RT -- "Inherits" --> MIXIN
```
Sources: [swift/pipelines/train/rlhf.py:23-25](), [swift/pipelines/train/rlhf.py:61-115](), [swift/rlhf_trainers/ppo_trainer.py:23](), [swift/rlhf_trainers/rlhf_mixin.py:20]()

---

## Reward Model (RM) Training

### Overview
Before PPO can be executed, a Reward Model provides the scalar feedback signal. The RM typically involves a sequence classification task with `num_labels=1` [swift/pipelines/train/rlhf.py:37-38](). The `SwiftRLHF` class automatically detects if a model is a reward model by checking for sequence classification architecture or task metadata [swift/pipelines/train/rlhf.py:49-59]().

### Data Flow for Online Rewards
In online RL (like GRPO or PPO), rewards can be computed using internal plugins or external deployments.

**Diagram 2: Reward Model and Plugin Data Flow**
```mermaid
graph LR
    subgraph PluginSpace ["In-Process Plugin Space (swift/rewards/rm_plugin.py)"]
        DefaultRM["DefaultRMPlugin (ORM)"]
        GenRM["GenRMPlugin (LLM-as-Judge)"]
    end

    subgraph ExternalServiceSpace ["External Service Space"]
        Deploy["swift deploy / vllm serve"]
        OpenAI["OpenAI Client API Call"]
    end

    subgraph TrainerLogicSpace ["Trainer Execution Space"]
        Input["Model Completions"]
        Score["Scalar Reward Output"]
    end

    Input --> DefaultRM & GenRM & OpenAI
    DefaultRM & GenRM & OpenAI --> Score
```
Sources: [swift/pipelines/train/rlhf.py:28-59](), [swift/rewards/rm_plugin.py:1-70](), [swift/megatron/trainers/reward_trainer.py:13-46]()

### Configuration
*   **Internal Plugin:** Uses `DefaultRMPlugin` for classification-head models or `GenRMPlugin` for generative models [swift/rewards/rm_plugin.py:20-70]().
*   **External Deployment:** Uses the OpenAI-compatible API to call a remote model service, reducing local VRAM requirements for large reward models [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:82-102]().

Sources: [swift/pipelines/train/rlhf.py:28-59](), [swift/rewards/rm_plugin.py:1-70](), [docs/source_en/Instruction/GRPO/DeveloperGuide/reward_model.md:1-22]()

---

## PPO Training Implementation

### Overview
PPO training in `ms-swift` involves four logical models: the **Policy** (actor), the **Value Model** (critic), the **Reference Model**, and the **Reward Model** [swift/pipelines/train/rlhf.py:121-140](). The `PPOTrainer` class extends the TRL `PPOTrainer` while integrating `SwiftMixin` for PEFT support and memory optimizations [swift/rlhf_trainers/ppo_trainer.py:24]().

### Component Requirements and Constraints
*   **Model Compatibility:** PPO currently requires the policy model and reward model to share the same template and tokenizer [examples/train/rlhf/ppo/lora.sh:2]().
*   **Multimodal Support:** PPO is currently restricted to text-based LLMs; multimodal PPO is not supported [examples/train/rlhf/ppo/lora.sh:3]().
*   **Sequence Parallelism:** Supports sequence parallelism via `sequence_parallel.prepare` during model setup [swift/pipelines/train/rlhf.py:103-105]().

### Training Execution Examples

**1. LoRA PPO (Memory Efficient):**
Uses DeepSpeed ZeRO-2 to manage multiple models.
```bash
# Required: ~4 * 50GiB VRAM
nproc_per_node=4
PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True' \
CUDA_VISIBLE_DEVICES=0,1,2,3 \
NPROC_PER_NODE=$nproc_per_node \
swift rlhf \
    --rlhf_type ppo \
    --model LLM-Research/Meta-Llama-3.1-8B-Instruct \
    --reward_model 'AI-ModelScope/Skywork-Reward-Llama-3.1-8B-v0.2' \
    --tuner_type lora \
    --dataset 'AI-ModelScope/alpaca-gpt4-data-zh#20000' \
    --deepspeed zero2 \
    --response_length 512
```
Sources: [examples/train/rlhf/ppo/lora.sh:6-39]()

**2. Full Parameter PPO:**
Requires significantly more VRAM (~8 * 65GiB) and typically uses DeepSpeed ZeRO-3.
```bash
nproc_per_node=8
PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True' \
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
NPROC_PER_NODE=$nproc_per_node \
swift rlhf \
    --rlhf_type ppo \
    --model LLM-Research/Meta-Llama-3.1-8B-Instruct \
    --reward_model 'AI-ModelScope/Skywork-Reward-Llama-3.1-8B-v0.2' \
    --tuner_type full \
    --deepspeed zero3 \
    --learning_rate 1e-6
```
Sources: [examples/train/rlhf/ppo/full.sh:6-36]()

---

## Shared RLHF Infrastructure

The `RLHFTrainerMixin` provides common utilities for all RLHF methods, including PPO, DPO, and KTO.

### Key Shared Features:
*   **Log Probability Calculation:** `get_per_token_logps` provides a unified way to extract log probabilities from logits, supporting sequence parallelism [swift/rlhf_trainers/rlhf_mixin.py:16](), [tests/test_align/test_rlhf_loss.py:18-40]().
*   **Packed Sequence Support:** `_packed_sequence_sum` allows efficient processing of packed data without host-side sequence length reading [swift/rlhf_trainers/rlhf_mixin.py:137-141]().
*   **Model Preparation:** The `_prepare_single_model` method in `SwiftRLHF` handles downloading, adapter attachment, and deepspeed context management for the various RL components [swift/pipelines/train/rlhf.py:61-115]().

### Comparison with Offline Methods

| Feature | PPO (`ppo`) | DPO/KTO (`dpo`, `kto`) |
| :--- | :--- | :--- |
| **Data Requirement** | Prompts only (online rollout) | Preference pairs or labeled responses |
| **Model Setup** | Policy, Ref, Value, Reward [swift/pipelines/train/rlhf.py:121] | Policy, Ref [swift/rlhf_trainers/dpo_trainer.py:53] |
| **Trainer Class** | `PPOTrainer` [swift/rlhf_trainers/ppo_trainer.py:24] | `DPOTrainer` / `KTOTrainer` [swift/rlhf_trainers/dpo_trainer.py:49] |
| **Loss Type** | PPO Objective | Sigmoid, IPO, Hinge, etc. [swift/rlhf_trainers/dpo_trainer.py:67] |

Sources: [swift/rlhf_trainers/rlhf_mixin.py:20-141](), [swift/rlhf_trainers/dpo_trainer.py:49-152](), [swift/rlhf_trainers/kto_trainer.py:24-130]()

---

