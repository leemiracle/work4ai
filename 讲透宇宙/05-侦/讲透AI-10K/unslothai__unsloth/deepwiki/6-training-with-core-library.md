<!-- source: DeepWiki mcp.deepwiki.com · repo unslothai/unsloth · page 6 Training with Core Library · fetched 2026-11-19 -->

# Training with Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_context_parallel_compose_refusal.py](tests/test_context_parallel_compose_refusal.py)
- [tests/test_generation_failure_is_visible.py](tests/test_generation_failure_is_visible.py)
- [tests/test_lean_flash_varlen.py](tests/test_lean_flash_varlen.py)
- [tests/test_lean_varlen_backend_check.py](tests/test_lean_varlen_backend_check.py)
- [tests/test_optim_muon_dtensor_gloo.py](tests/test_optim_muon_dtensor_gloo.py)
- [tests/test_parallel_capabilities_precision.py](tests/test_parallel_capabilities_precision.py)
- [tests/test_parallel_capabilities_tp_blocked.py](tests/test_parallel_capabilities_tp_blocked.py)
- [tests/test_parallel_capabilities_tp_model.py](tests/test_parallel_capabilities_tp_model.py)
- [tests/test_parallel_cp_compose_gloo.py](tests/test_parallel_cp_compose_gloo.py)
- [tests/test_parallel_env.py](tests/test_parallel_env.py)
- [tests/test_pp_env_gloo.py](tests/test_pp_env_gloo.py)
- [tests/test_rl_config_compat.py](tests/test_rl_config_compat.py)
- [tests/test_warnings_issued_guard.py](tests/test_warnings_issued_guard.py)
- [tests/utils/test_attention_masks.py](tests/utils/test_attention_masks.py)
- [tests/utils/test_hybrid_packing_default.py](tests/utils/test_hybrid_packing_default.py)
- [tests/utils/test_packing.py](tests/utils/test_packing.py)
- [tests/utils/test_packing_host_sync.py](tests/utils/test_packing_host_sync.py)
- [unsloth/models/rl_config_compat.py](unsloth/models/rl_config_compat.py)
- [unsloth/parallel_capabilities.py](unsloth/parallel_capabilities.py)
- [unsloth/trainer.py](unsloth/trainer.py)
- [unsloth/utils/attention_dispatch.py](unsloth/utils/attention_dispatch.py)
- [unsloth/utils/packing.py](unsloth/utils/packing.py)

</details>



This page provides a high-level overview of how Unsloth supports training directly using its core library integrations. Unsloth does not implement independent standalone training loops; instead, it dynamically patches and extends established training frameworks such as Hugging Face TRL and PEFT, injecting high-performance Triton kernels, custom data collators, and memory optimizations transparently.

As a parent page, this section outlines the core training sub-topics and links to detailed child pages for each capability.

---

## System Overview

Unsloth’s training architecture relies on runtime interception of trainer classes, argument compatibility layers, and memory-efficient sequence collation.

| Component | Location | Description |
|---|---|---|
| `UnslothTrainer` | [unsloth/trainer.py:46-68]() | Subclass of TRL's `SFTTrainer` supporting auto sample packing and vision data collator validation. |
| `_patch_trl_trainer` | [unsloth/trainer.py:50-64]() | Entry point for patching TRL training arguments and trainer behaviors. |
| `configure_sample_packing` / `configure_padding_free` | [unsloth/utils/packing.py:162-190]() | Adjusts training arguments for packed and padding-free sequence execution. |
| `Query` & `FEATURES` | [unsloth/parallel_capabilities.py:60-110]() | Validation registry verifying parallel layouts, attention backends, and feature compositions. |

### Training Initialization & Patching
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Script["User Training Script"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        subgraph trainer_py ["unsloth/trainer.py"]
            UT["UnslothTrainer"]
            PC["_patch_trl_trainer"]
        end
        subgraph packing_py ["unsloth/utils/packing.py"]
            CSP["configure_sample_packing"]
        end
        subgraph parallel_py ["unsloth/parallel_capabilities.py"]
            QC["Query & check_features"]
        end
    end

    Script -->|"Instantiates"| UT
    UT -->|"Invokes"| PC
    PC -->|"Applies"| CSP
    Script -->|"Validates Layout"| QC
```
Sources: [unsloth/trainer.py:46-68](), [unsloth/utils/packing.py:162-190](), [unsloth/parallel_capabilities.py:60-110]()

---

## Standard Fine-tuning (SFT)

Supervised fine-tuning (SFT) is handled via `UnslothTrainer`, extending TRL's `SFTTrainer` with built-in validation (such as `UnslothVisionDataCollator` for multimodal paths), gradient checkpointing adjustments, and automatic sample packing [unsloth/trainer.py:46-91]().

For detailed implementation and block-swapping strategies, see [Standard Fine-tuning (SFT)](#6.1).

Sources: [unsloth/trainer.py:46-91]()

---

## Reinforcement Learning Training

Unsloth integrates deeply with TRL's reinforcement learning trainers (GRPO, DPO, PPO), incorporating AST-based dynamic patching, vLLM generation offloading, and configuration compatibility layers (`rl_config_compat.py`) to safely filter retired arguments and handle renames across TRL versions [unsloth/models/rl_config_compat.py:11-54]().

For detailed mechanics on reward routing and prefix grouping, see [Reinforcement Learning Training](#6.2).

Sources: [unsloth/models/rl_config_compat.py:11-54]()

---

## PEFT and LoRA Integration

Parameter-efficient fine-tuning leverages Hugging Face PEFT conventions while replacing standard linear layers with fused kernels, managing target module configurations, and supporting DoRA adapter setups.

For adapter registration and module targeting details, see [PEFT and LoRA Integration](#6.3).

---

## Training vs Inference Mode

Unsloth models maintain dual forward pass implementations. A runtime flag (`_flag_for_generation`) detects whether the model is executing text generation (inference/rollouts) or backpropagation training, enabling mode-specific kernel paths and KV-cache management.

For the dual forward pass architecture, see [Training vs Inference Mode](#6.4).

---

## Sample Packing and Padding-Free Training

To optimize throughput, multiple short sequences are packed into fixed-length batches or processed padding-free using Flash Attention `varlen` modes. Sequence boundaries are masked dynamically via functions like `mask_packed_sequence_boundaries` to prevent cross-sample attention contamination [tests/utils/test_packing.py:139-162]().

For packed sequence utilities and hybrid batching, see [Sample Packing and Padding-Free Training](#6.5).

Sources: [tests/utils/test_packing.py:139-162]()

---

## Distributed and Parallel Training

Distributed execution supports FSDP2 native sharding, Tensor Parallelism (`tp_native`), Context Parallelism / Ulysses, and rigorous capability detection via `parallel_capabilities.py` to prevent unsupported feature intersections before launching training jobs [unsloth/parallel_capabilities.py:4-30]().

For sharding rules, optimizer offload, and parallel topologies, see [Distributed and Parallel Training](#6.6).

Sources: [unsloth/parallel_capabilities.py:4-30]()

---

## Performance and Parallel Composition

### Parallel & Optimization Management
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ParallelReq["Distributed Training Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        subgraph parallel_capabilities_py ["unsloth/parallel_capabilities.py"]
            Q["Query"]
            Rules["RULES Validation"]
            Cells["CELLS Evaluation"]
        end
        subgraph attention_dispatch_py ["unsloth/utils/attention_dispatch.py"]
            SAB["select_attention_backend"]
        end
    end

    ParallelReq -->|"Builds"| Q
    Q -->|"Evaluates"| Rules
    Rules -->|"Matches"| Cells
    Cells -->|"Dispatches"| SAB
```
Sources: [unsloth/parallel_capabilities.py:60-157](), [unsloth/utils/attention_dispatch.py:32-92]()

---

## Subpage Links

Explore the detailed child pages for comprehensive documentation:

| Topic | Link |
|---|---|
| Standard Fine-tuning (SFT) | [Standard Fine-tuning (SFT)](#6.1) |
| Reinforcement Learning Training | [Reinforcement Learning Training](#6.2) |
| PEFT and LoRA Integration | [PEFT and LoRA Integration](#6.3) |
| Training vs Inference Mode | [Training vs Inference Mode](#6.4) |
| Sample Packing and Padding-Free Training | [Sample Packing and Padding-Free Training](#6.5) |
| Distributed and Parallel Training | [Distributed and Parallel Training](#6.6) |

Sources: [unsloth/trainer.py:46-91](), [unsloth/parallel_capabilities.py:60-157]()

---

