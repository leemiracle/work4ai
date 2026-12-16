<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanochat · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dev/LOG.md](dev/LOG.md)
- [nanochat/dataloader.py](nanochat/dataloader.py)
- [nanochat/dataset.py](nanochat/dataset.py)
- [nanochat/engine.py](nanochat/engine.py)
- [nanochat/gpt.py](nanochat/gpt.py)
- [nanochat/optim.py](nanochat/optim.py)
- [scripts/base_train.py](scripts/base_train.py)
- [tests/test_engine.py](tests/test_engine.py)

</details>



This page provides definitions for codebase-specific terminology, architectural components, and domain concepts used throughout the `nanochat` repository. It serves as a technical reference for engineers to understand the specific implementation of optimization algorithms, data structures, and hardware-specific abstractions.

## Core Architectural Concepts

### The Complexity Dial (`--depth`)
The primary hyperparameter in `nanochat`. It is a single integer representing the number of layers in the GPT transformer [README.md:6-7](). Setting this dial triggers an auto-configuration system that scales width, heads, learning rates, and training horizons to maintain compute-optimality [README.md:77-87]().

### CORE Score
A benchmark metric used to evaluate model capability, derived from the DCLM paper [README.md:12](). It aggregates performance across 22 evaluations (e.g., ARC, MMLU). The "GPT-2 threshold" is defined as **0.256525** [README.md:24]().

### BPB (Bits Per Byte)
A vocabulary-size-invariant unit for validation loss [README.md:101-102](). It allows for comparing models trained with different tokenizers or vocabulary sizes by normalizing the negative log-likelihood.

---

## Optimization & Precision

### Muon
A high-performance optimizer for matrix parameters (2D weights). It uses **Polar Express** for orthogonalization and **NorMuon** for variance reduction [nanochat/optim.py:67-87]().
*   **Polar Express**: An orthogonalization method using a sign-based iteration to compute the zeroth power of the gradient [nanochat/optim.py:79-82](). It uses specific coefficients for quintic iteration [nanochat/optim.py:100-108]().
*   **NorMuon**: A variance reduction technique that applies a per-neuron/column adaptive learning rate to normalize update scales [nanochat/optim.py:84-86]().
*   **MuonEq**: Row equilibration that rescales each row to the mean row norm to improve the conditioning of the spectrum entering orthogonalization [nanochat/optim.py:89-90]().
*   **Cautious Weight Decay**: A mechanism implemented in the fused step that applies updates only when the gradient and parameter signs align [nanochat/optim.py:125-126]().

### COMPUTE_DTYPE
A global configuration that manages explicit precision across the model, replacing the "magic" of `torch.amp.autocast` [dev/LOG.md:74-79](). It is auto-detected based on hardware: `bf16` for Ampere+ (SM 80+), `fp16` for pre-Ampere (requiring a `GradScaler`), and `fp32` for CPU/MPS [nanochat/common.py:17-32]().

### Linear (Custom Layer)
A specialized `nn.Linear` subclass that explicitly casts weights to the input's `dtype` during the forward pass [nanochat/gpt.py:45-51](). This ensures matmuls occur in `COMPUTE_DTYPE` while keeping master weights in `fp32` for optimizer precision [nanochat/common.py:13-15]().

### System Flow: Optimizer to Hardware
The following diagram bridges the high-level optimizer logic to the specific code entities that execute the training step.

**Diagram: Optimization and Precision Pipeline**
```mermaid
graph TD
    subgraph "LogicSpace"
        [A_TrainingLoop] --> [B_WeightUpdate]
        [B_WeightUpdate] --> [C_PrecisionManagement]
    end

    subgraph "CodeEntitySpace"
        [B_WeightUpdate] --> [D_MuonAdamW]
        [D_MuonAdamW] --> [F_muon_step_fused]
        [D_MuonAdamW] --> [G_adamw_step_fused]
        
        [C_PrecisionManagement] --> [H_COMPUTE_DTYPE]
        [C_PrecisionManagement] --> [I_Linear_forward]
    end

    subgraph "Execution"
        [F_muon_step_fused] --> [J_PolarExpressIteration]
        [G_adamw_step_fused] --> [K_FusedAdamWKernel]
        [I_Linear_forward] --> [L_F_linear_cast]
    end
```
**Sources:** [nanochat/optim.py:24-64](), [nanochat/optim.py:112-149](), [nanochat/gpt.py:45-51](), [nanochat/common.py:13-32]()

---

## Data Pipeline Terms

### ClimbMix-400B
The default pretraining dataset, a 400-billion token mixture of web text, code, and math [dev/LOG.md:107-114](). It is stored as Parquet shards hosted on HuggingFace [nanochat/dataset.py:23-27]().

### BOS-Aligned Best-Fit
The data packing strategy used in the `dataloader` [nanochat/dataloader.py:4-8](). 
*   **BOS-Aligned**: Every sequence in a batch begins with the `<|bos|>` token [nanochat/dataloader.py:5]().
*   **Best-Fit**: An algorithm that searches a document buffer to find the largest document that fits the remaining space in a sequence, minimizing waste while maintaining 100% token utilization (no padding) [nanochat/dataloader.py:81-94]().

### Row Group (RG)
The unit of sharding within a Parquet file. The dataloader uses `rg_idx` to manage distributed data loading and resumption [nanochat/dataloader.py:29-31]().

---

## RL Training Terms

### GRPO (nanochat variant)
A simplified reinforcement learning approach mentioned in research notes for tasks like GSM8K.
*   **Trust-Region Removal**: Simplification by removing KL regularization to a reference model.
*   **DAPO Normalization**: Usage of token-level normalization instead of sequence-level.
*   **Advantage Calculation**: Usage of simple group-relative rewards (e.g., reward - mean_reward).

---

## Inference & Engine Concepts

### Engine
The inference orchestrator that manages token generation, tool use, and the KV cache [nanochat/engine.py:169-173](). It handles the transition from **Prefill** (processing the prompt) to **Decode** (generating new tokens) [nanochat/engine.py:181-205]().

### KVCache (FA3 Style)
A Key-Value cache designed for **Flash Attention 3**. Unlike traditional caches, it stores tensors in `(B, T, H, D)` layout and allows for in-place updates via the `flash_attn_with_kvcache` API [nanochat/engine.py:82-90]().

### Calculator Tool
A "tool use" mechanism where the model can trigger Python execution by generating specific tokens (e.g., `<|python_start|>`). The `Engine` intercepts these, evaluates the expression safely with a timeout, and injects the result back into the generation stream [nanochat/engine.py:46-80]().

### System Flow: Inference Request to Hardware
The following diagram maps the inference lifecycle from natural language prompt to code-level cache management.

**Diagram: Inference Engine Architecture**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [P_UserPrompt] --> [G_GeneratedResponse]
    end

    subgraph "CodeEntitySpace"
        [P_UserPrompt] --> [E_Engine_generate]
        [E_Engine_generate] --> [PRE_Engine_prefill]
        [PRE_Engine_prefill] --> [KVC_P_KVCache_prefill]
        [E_Engine_generate] --> [LOOP_GenerationLoop]
        [LOOP_GenerationLoop] --> [SNT_sample_next_token]
        [LOOP_GenerationLoop] --> [TOOL_use_calculator]
        [LOOP_GenerationLoop] --> [ADV_KVCache_advance]
    end

    subgraph "HardwareSpace"
        [LOOP_GenerationLoop] --> [FA3_CausalSelfAttention_forward]
        [FA3_CausalSelfAttention_forward] --> [KVC_L_KVCache_get_layer_cache]
        [FA3_CausalSelfAttention_forward] --> [KERNEL_flash_attn_with_kvcache]
    end
```
**Sources:** [nanochat/engine.py:82-138](), [nanochat/engine.py:141-156](), [nanochat/engine.py:169-220](), [nanochat/gpt.py:106-122]()

---

## Table of Code Pointers

| Term | File Reference | Primary Role |
| :--- | :--- | :--- |
| `GPTConfig` | [nanochat/gpt.py:29-40]() | Defines model dimensions and sliding window patterns. |
| `MuonAdamW` | [nanochat/optim.py:23-24]() | Hybrid optimizer combining AdamW and Muon. |
| `list_parquet_files` | [nanochat/dataset.py:32-65]() | Discovers data shards and handles legacy path fallbacks. |
| `apply_rotary_emb` | [nanochat/gpt.py:57-65]() | Implements RoPE (Rotary Positional Embeddings). |
| `ve_gate` | [nanochat/gpt.py:81-82]() | Gating mechanism for ResFormer-style Value Embeddings. |
| `RowState` | [nanochat/engine.py:160-168]() | Tracks per-sequence state (Python blocks, forced tokens) during batch inference. |
| `KVCache` | [nanochat/engine.py:82-105]() | Manages memory for KV pairs during inference. |
| `muon_step_fused` | [nanochat/optim.py:112-149]() | Compiled kernel for the Muon optimization step. |
| `adamw_step_fused` | [nanochat/optim.py:24-64]() | Compiled kernel for the AdamW optimization step. |

**Sources:** [nanochat/gpt.py:29-82](), [nanochat/optim.py:23-149](), [nanochat/dataset.py:32-65](), [nanochat/engine.py:82-168]()