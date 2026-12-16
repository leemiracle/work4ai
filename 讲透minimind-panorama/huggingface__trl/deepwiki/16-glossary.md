<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 16 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/dataset_formats.md](docs/source/dataset_formats.md)
- [docs/source/example_overview.md](docs/source/example_overview.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/paper_index.md](docs/source/paper_index.md)
- [tests/test_utils.py](tests/test_utils.py)
- [trl/trainer/base_trainer.py](trl/trainer/base_trainer.py)
- [trl/trainer/dpo_config.py](trl/trainer/dpo_config.py)
- [trl/trainer/grpo_config.py](trl/trainer/grpo_config.py)
- [trl/trainer/kto_config.py](trl/trainer/kto_config.py)
- [trl/trainer/reward_config.py](trl/trainer/reward_config.py)
- [trl/trainer/rloo_config.py](trl/trainer/rloo_config.py)
- [trl/trainer/sft_config.py](trl/trainer/sft_config.py)
- [trl/trainer/utils.py](trl/trainer/utils.py)

</details>



This page provides definitions, technical implementation details, and code pointers for core concepts, domain-specific jargon, abbreviations, and architectural components across the TRL codebase.

---

## 1. Core Training Paradigms

### SFT (Supervised Fine-Tuning)
Supervised Fine-Tuning is the process of training a foundation model on a target dataset of instructions and responses using standard token-level negative log-likelihood (cross-entropy) loss. In TRL, this is managed via `SFTTrainer`, which supports text formatting, dataset packing, and vision-language model inputs [trl/trainer/sft_config.py:23-110]().

### DPO (Direct Preference Optimization)
Direct Preference Optimization aligns language models directly to human preferences without requiring a separate reward model or reinforcement learning loop. It optimizes the policy model using a dataset of paired chosen and rejected completions [trl/trainer/dpo_config.py:23-106]().
*   **Loss Variants**: Supports `sigmoid`, `hinge`, `ipo`, `exo_pair`, `nca_pair`, `robust`, and multi-loss combinations like MPO [trl/trainer/dpo_config.py:82-89]().
*   **Reference Model**: Requires a frozen reference model (or dynamic PEFT adapter toggling) to compute the implicit reward difference via log-probability ratios.

### GRPO (Group Relative Policy Optimization)
Group Relative Policy Optimization is an on-policy reinforcement learning algorithm introduced in DeepSeekMath that eliminates the need for a separate critic (value) model. For each prompt, the policy generates a group of $G$ completions, scores them via reward functions, and normalizes the rewards relative to the group mean and standard deviation to compute policy gradient advantages [trl/trainer/grpo_config.py:64-66]().

### RLOO (REINFORCE Leave-One-Out)
REINFORCE Leave-One-Out is an online reinforcement learning algorithm where the baseline for each sample in a group of generations is computed as the average of all *other* generated rewards in the same group (leave-one-out baseline), reducing variance without a value network [trl/trainer/rloo_config.py:23-61]().

### KTO (Kahneman-Tversky Optimization)
Kahneman-Tversky Optimization aligns language models using simple binary feedback (desirable vs. undesirable) rather than paired preferences, framing utility around human psychological loss aversion [README.md:136-138]().

### JSD (Jensen-Shannon Divergence)
Jensen-Shannon Divergence is a symmetric and smoothed measure of the difference between two probability distributions. In TRL's distillation trainers (such as `DistillationTrainer`), generalized JSD loss functions balance forward and reverse KL divergence between teacher and student log-logits.

### TIS/MIS (Truncated Importance Sampling / Marginal Importance Sampling)
Techniques used in asynchronous and off-policy reinforcement learning to correct for distribution shifts between the policy that generated the rollouts ($\theta_{\text{old}}$) and the current optimizing policy ($\theta$).

Sources: [trl/trainer/sft_config.py:23-110](), [trl/trainer/dpo_config.py:23-106](), [trl/trainer/grpo_config.py:64-66](), [trl/trainer/rloo_config.py:23-61]()

---

## 2. Data Processing & Architectural Optimizations

### Dataset Packing
The process of concatenating multiple tokenized text sequences into fixed-length blocks (separated by EOS tokens) up to `max_length`. This maximizes GPU compute efficiency by avoiding padding overhead during training [trl/trainer/sft_config.py:77-79]().

### BFD Packing (Best-Fit Decreasing)
A deterministic packing strategy (`packing_strategy="bfd"` or `"bfd_split"`) that sorts sequences by length in descending order and packs them into bins using a best-fit heuristic to minimize wasted padding space and truncation overflow [trl/trainer/sft_config.py:80-82]().

### Padding-Free Mode
An optimization mode (`padding_free=True`) that eliminates padding tokens by flattening all variable-length sequences in a training batch into a single continuous 1D token tensor. It relies on FlashAttention 2 or 3 sequence-parallel block indices and `position_ids` to maintain correct attention boundaries [trl/trainer/sft_config.py:83-88]().

### Fused LM Head
An optimization technique where language modeling head projections and loss computations (e.g., Liger kernels or selective cross-entropy) are fused into a single CUDA/Triton kernel. This avoids materializing massive activation tensors for the full vocabulary [trl/trainer/utils.py:200-205]().

### Prefix-Preserving Template
A chat template configuration where prompt and system instructions are strictly isolated from completion tokens, ensuring that chat formatting tokens (like turn headers) remain unaltered during tokenization and loss masking.

Sources: [trl/trainer/sft_config.py:77-88](), [trl/trainer/utils.py:200-205]()

---

## 3. Infrastructure & Distributed Training Jargon

### Colocate Mode
A deployment strategy for online RL training (such as with vLLM) where both the generation engine and the training policy model share the same GPU physical memory pool, relying on weight synchronization handles rather than network RPCs.

### vLLM Server vs. Colocate Modes
*   **Server Mode**: vLLM runs as an independent HTTP/FastAPI microservice process. TRL communicates with it via HTTP requests for generation and receives prompt-completion rollouts.
*   **Colocate Mode**: vLLM runs inside the trainer process space, sharing PyTorch CUDA allocators and synchronizing weights in-memory via PyTorch/NCCL tensors.

### Reference Model Management
Mechanisms used by preference and RL trainers to maintain a frozen copy of the base policy for KL divergence penalties. TRL supports full weight duplication, PEFT adapter freezing, and dynamic weight synchronization callbacks (`SyncRefModelCallback`) [trl/trainer/base_trainer.py:37-60]().

### Model Unwrapping
The process of extracting the core PyTorch `PreTrainedModel` instance from distributed framework wrappers (such as DeepSpeed ZeRO-3 `DeepSpeedEngine` or PyTorch FSDP `FullyShardedDataParallel`) to perform clean inference, generation, or weight exports [trl/trainer/utils.py:200-205]().

### MFU (Model Flops Utilization)
A metric computed during training (`compute_mfu` [tests/test_utils.py:36-38]()) representing the ratio of sustained floating-point operations per second (FLOP/s) relative to the theoretical peak hardware capability of the GPU accelerator.

Sources: [trl/trainer/base_trainer.py:37-60](), [tests/test_utils.py:36-38](), [trl/trainer/utils.py:200-205]()

---

## 4. Data Flow & System Diagrams

### Natural Language to Code Entity Space: SFT & Preference Pipelines
The following diagram maps natural language datasets and templates to their corresponding TRL code execution entities.

**Natural Language to Code Entity Space (SFT/Preference)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["RawDatasetJson"]
        NL2["Jinja2ChatTemplate"]
    end

    subgraph "CodeEntitySpace"
        CE1["Dataset.map"]
        CE2["apply_chat_template"]
        CE3["DataCollatorForLanguageModeling"]
        CE4["SFTTrainer.compute_loss"]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
```
Sources: [trl/trainer/sft_config.py:23-110](), [trl/trainer/dpo_config.py:23-106]()

### Natural Language to Code Entity Space: Online RL Generation Loop
The following diagram illustrates how prompts are turned into rollouts and evaluated in online RL algorithms like GRPO.

**Natural Language to Code Entity Space (GRPO Loop)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R1["PromptQueryText"]
        R2["RewardFunctionCallable"]
    end

    subgraph "CodeEntitySpace"
        E1["VLLMClient.generate"]
        E2["GRPOTrainer._prepare_generations"]
        E3["accuracy_reward"]
        E4["GRPOTrainer.compute_loss"]
    end

    R1 --> E1
    E1 --> E2
    E2 --> E3
    R2 --> E3
    E3 --> E4
```
Sources: [trl/trainer/grpo_config.py:64-108](), [docs/source/paper_index.md:39-76]()

Sources: [trl/trainer/sft_config.py:23-110](), [trl/trainer/dpo_config.py:23-106](), [trl/trainer/grpo_config.py:64-108](), [docs/source/paper_index.md:39-76]()

---

## 5. Domain Jargon & Specific Mechanisms

### Completion-Only Loss
A masking strategy used in SFT and RL verification where loss gradients are computed exclusively over assistant completion tokens, setting prompt token labels to `-100` so they are ignored by the cross-entropy loss function [trl/trainer/sft_config.py:97-102]().

### Assistant-Only Loss
A specialized conversational masking strategy (`assistant_only_loss=True`) that restricts loss calculation strictly to the assistant dialogue turns within multi-turn conversation datasets [trl/trainer/sft_config.py:103-106]().

### Reference Logprobs Caching
An optimization in `DPOTrainer` (`precompute_ref_log_probs=True`) that precomputes and caches reference model log-probabilities for the entire dataset prior to the training loop, saving GPU memory by unloading the reference model entirely during optimization [trl/trainer/dpo_config.py:71-78]().

### Harness
An external evaluation or agent environment wrapper (such as OpenEnv or Harbor task suites) that interfaces with TRL trainers to execute multi-step interactive rollouts, shell commands, or tool-calling loops [docs/source/example_overview.md:26-38]().

Sources: [trl/trainer/sft_config.py:97-106](), [trl/trainer/dpo_config.py:71-78](), [docs/source/example_overview.md:26-38]()