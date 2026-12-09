<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · page 7 Examples and Tutorials · fetched 2026-11-28 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dpo_gemma.ipynb](examples/dpo_gemma.ipynb)
- [examples/grpo_gemma.ipynb](examples/grpo_gemma.ipynb)
- [examples/logit_distillation.ipynb](examples/logit_distillation.ipynb)
- [examples/model_load/from_safetensor_load/gemma2_model_load.ipynb](examples/model_load/from_safetensor_load/gemma2_model_load.ipynb)
- [examples/model_load/from_safetensor_load/gemma3_model_load.ipynb](examples/model_load/from_safetensor_load/gemma3_model_load.ipynb)
- [examples/qlora_gemma.ipynb](examples/qlora_gemma.ipynb)
- [examples/rl/grpo/gsm8k/run_gemma2_2b.sh](examples/rl/grpo/gsm8k/run_gemma2_2b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_12b.sh](examples/rl/grpo/gsm8k/run_gemma3_12b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_1b.sh](examples/rl/grpo/gsm8k/run_gemma3_1b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_4b.sh](examples/rl/grpo/gsm8k/run_gemma3_4b.sh)
- [examples/rl/grpo/gsm8k/run_gemma_7b.sh](examples/rl/grpo/gsm8k/run_gemma_7b.sh)
- [examples/rl/grpo/gsm8k/run_llama3.1_8b.sh](examples/rl/grpo/gsm8k/run_llama3.1_8b.sh)
- [examples/rl/grpo/gsm8k/run_llama3.2_1b.sh](examples/rl/grpo/gsm8k/run_llama3.2_1b.sh)
- [examples/rl/grpo/gsm8k/run_qwen3.sh](examples/rl/grpo/gsm8k/run_qwen3.sh)
- [examples/rl/grpo/gsm8k/run_qwen3_simplereward.sh](examples/rl/grpo/gsm8k/run_qwen3_simplereward.sh)
- [examples/rl/grpo/gsm8k/verl_compatible/run_llama3.2_1b.sh](examples/rl/grpo/gsm8k/verl_compatible/run_llama3.2_1b.sh)
- [scripts/forward_pass_logit_checker.py](scripts/forward_pass_logit_checker.py)
- [tunix/tests/lora_params_test_base.py](tunix/tests/lora_params_test_base.py)

</details>



The purpose of this page is to provide a high-level overview of practical examples and step-by-step tutorials demonstrating Tunix capabilities across fine-tuning, reinforcement learning, preference optimization, knowledge distillation, and agentic workloads. Tunix provides JAX-native workflows for post-training large language models on TPU infrastructures using utilities like `grain` for data pipelines and Orbax for checkpointing.

For details on core training frameworks, see [Training Frameworks](#4). For model loading and auto-model factories, see [Model Architectures](#2).

## Overview of Tunix Example Workloads

Tunix includes end-to-end examples and scripts demonstrating supervised fine-tuning, preference alignment, reinforcement learning, and model compression. The following diagram illustrates how the core example categories map to underlying Tunix engine components and model families.

```mermaid
graph TB
    subgraph "Example Workloads"
        GRPO_EX["GRPO GSM8K<br/>examples/rl/grpo/gsm8k"]
        QLORA_EX["QLoRA Fine-Tuning<br/>examples/qlora_gemma.ipynb"]
        DPO_EX["DPO Preference Optimization<br/>examples/dpo_gemma.ipynb"]
        DIST_EX["Knowledge Distillation<br/>examples/logit_distillation.ipynb"]
    end
    
    subgraph "Core Systems"
        GRPO_LEARNER["GrpoLearner"]
        PEFT_TRAINER["PeftTrainer"]
        DPO_TRAINER["DPOTrainer"]
        DIST_TRAINER["DistillationTrainer"]
    end
    
    subgraph "Model Architectures"
        GEMMA_FAM["Gemma Family<br/>tunix.models.gemma3"]
        QWEN_FAM["Qwen Family<br/>tunix.models.qwen3"]
        LLAMA_FAM["Llama Family<br/>tunix.models.llama3"]
    end
    
    GRPO_EX --> GRPO_LEARNER
    QLORA_EX --> PEFT_TRAINER
    DPO_EX --> DPO_TRAINER
    DIST_EX --> DIST_TRAINER
    
    GRPO_LEARNER --> QWEN_FAM
    GRPO_LEARNER --> GEMMA_FAM
    GRPO_LEARNER --> LLAMA_FAM
    PEFT_TRAINER --> GEMMA_FAM
    DPO_TRAINER --> GEMMA_FAM
    DIST_TRAINER --> GEMMA_FAM
```

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:39-100](), [examples/qlora_gemma.ipynb:1-50](), [examples/dpo_gemma.ipynb:1-35](), [examples/logit_distillation.ipynb:9-37]()

---

## 7.1. GRPO Training on GSM8K (Llama3/Qwen2)

Group Relative Policy Optimization (GRPO) eliminates the need for a separate value function model by generating multiple rollout responses per prompt and calculating relative advantages within the group. Tunix provides automated run scripts and CLI entrypoints for training models like Llama3, Qwen2/Qwen3, and Gemma on the GSM8K math reasoning benchmark.

Run scripts such as `examples/rl/grpo/gsm8k/run_qwen3.sh` and `examples/rl/grpo/gsm8k/run_gemma3_1b.sh` configure distributed mesh topologies, LoRA ranks, optimizer settings, and reward function paths.

For details, see [GRPO Training on GSM8K (Llama3/Qwen2)](#7.1).

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:1-100](), [examples/rl/grpo/gsm8k/run_gemma3_1b.sh:1-57]()

---

## 7.2. QLoRA Fine-Tuning Example

Parameter-efficient fine-tuning (PEFT) with Quantized LoRA enables training large models under strict memory constraints by freezing base weights and introducing low-rank trainable matrices. The QLoRA tutorial demonstrates loading pre-trained weights from HuggingFace or Kaggle, attaching LoRA adapters via `lora.LoraProvider`, and executing fine-tuning pipelines on translation or instruction datasets.

The workflow integrates `grain` data loaders and `PeftTrainer` to manage gradient updates and memory efficiency on TPU devices.

For details, see [QLoRA Fine-Tuning Example](#7.2).

Sources: [examples/qlora_gemma.ipynb:1-50]()

---

## 7.3. DPO Preference Optimization (Gemma3)

Direct Preference Optimization (DPO) aligns language models with human preferences using prompt, chosen, and rejected response pairs without training a separate reward model. The DPO example demonstrates fine-tuning Gemma3 instruction-tuned variants using `DPOTrainer` and preference datasets.

This setup supports vision-language preference alignment and integrates with Weights & Biases for metric tracking.

For details, see [DPO Preference Optimization (Gemma3)](#7.3).

Sources: [examples/dpo_gemma.ipynb:1-40]()

---

## 7.4. Knowledge Distillation (Gemma 7B to 2B)

Knowledge distillation transfers capabilities from a larger teacher model to a smaller student model using logit-based matching. The distillation tutorial uses `DistillationTrainer` and `LogitStrategy` to train a Gemma 2B student model to mimic the raw logits of a Gemma 7B teacher model.

The setup utilizes custom model forward functions, one-hot label generation, and temperature scaling to balance distillation loss with task-specific cross-entropy loss.

For details, see [Knowledge Distillation (Gemma 7B to 2B)](#7.4).

Sources: [examples/logit_distillation.ipynb:1-50]()

---

## 7.5. Agentic Examples: DeepSWE, DeepScaleR, FrozenLake

Tunix supports experimental agentic workloads involving multi-turn interactions, tool use, and asynchronous trajectory collection. The agentic examples cover DeepSWE (SWE-bench agent and environment with safety action guards), DeepScaleR (large-scale math reasoning training and evaluation), and the FrozenLake environment demo for grid-world reinforcement learning.

These workloads coordinate asynchronous rollout generation, tool execution engines, and policy updates within the experimental orchestration framework.

For details, see [Agentic Examples: DeepSWE, DeepScaleR, FrozenLake](#7.5).

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:1-30]()

---

