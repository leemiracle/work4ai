<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 2 Training Engine · fetched 2026-11-19 -->

# Training Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [docs/training.md](docs/training.md)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/trainer/classifier.py](src/soup_cli/trainer/classifier.py)
- [src/soup_cli/trainer/grpo.py](src/soup_cli/trainer/grpo.py)
- [src/soup_cli/trainer/ppo.py](src/soup_cli/trainer/ppo.py)
- [src/soup_cli/trainer/pretrain.py](src/soup_cli/trainer/pretrain.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)

</details>



The Soup training engine is a high-level orchestration layer that abstracts complex LLM training paradigms into a unified configuration-driven workflow. It manages the entire lifecycle of a training run—from hardware-aware preflight checks and multi-GPU dispatching to the execution of task-specific trainer wrappers.

The engine is designed to be "local-first," providing consumer-grade GPU optimizations like **Layer Streaming** alongside enterprise features like **DeepSpeed ZeRO-3** and **FSDP2** [CHANGELOG.md:78-84]().

### Training Dispatch Architecture

When `soup train` is invoked, the system validates the `SoupConfig` and determines the appropriate `TrainerWrapper` based on the `task` and `backend` fields.

```mermaid
graph TD
    CLI["soup train --config soup.yaml"] --> Loader["load_config()"]
    Loader --> Preflight["_hardware_fit_preflight()"]
    Preflight --> Dispatcher{"Task Dispatcher"}
    
    subgraph Wrappers ["Trainer Wrappers"]
        Dispatcher -->|"task: sft"| SFT["SFTTrainerWrapper"]
        Dispatcher -->|"task: dpo/orpo/..."| Pref["PreferenceTrainerWrapper"]
        Dispatcher -->|"task: grpo/ppo"| RL["RLTrainerWrapper"]
        Dispatcher -->|"task: pretrain"| PT["PretrainTrainerWrapper"]
        Dispatcher -->|"task: classifier"| CLS["ClassifierTrainerWrapper"]
    end

    SFT --> Lifecycle["Trainer Lifecycle: setup -> train -> save"]
    Pref --> Lifecycle
    RL --> Lifecycle
```
**Sources:** [src/soup_cli/commands/train.py:16-20](), [src/soup_cli/trainer/sft.py:165-183](), [src/soup_cli/trainer/grpo.py:161-170]()

---

### Hardware-Fit Preflight Gate
Before allocating VRAM, Soup runs a static analytical predictor to estimate peak memory usage. This gate prevents "instant OOMs" by calculating the requirements for weights, optimizer states, gradients, and activations based on the model size, sequence length, and bit-depth [src/soup_cli/commands/train.py:127-143]().

| Component | Calculation Basis |
| :--- | :--- |
| **Weights** | Model parameters (B) × precision (bytes) |
| **Optimizer** | Selected `training.optimizer` (e.g., AdamW 8-bit vs 32-bit) |
| **Activations** | `data.max_length` × `training.batch_size` |
| **PEFT** | LoRA rank `r` vs full fine-tuning |

Users can bypass this gate using the `--allow-oom-attempt` flag [src/soup_cli/commands/train.py:90-95](). Note that this gate is automatically skipped when **Layer Streaming** is enabled, as streaming bounds peak VRAM to a single decoder layer [src/soup_cli/commands/train.py:102-103]().

**Sources:** [src/soup_cli/commands/train.py:37-88](), [src/soup_cli/commands/train.py:115-146]()

---

### Multi-GPU and Re-execution
Soup handles multi-GPU orchestration by re-executing itself through `accelerate launch` [CHANGELOG.md:95-98](). 

*   **GPU Selection:** Controlled via `--gpus auto|N`.
*   **Distributed Backends:** Supports **FSDP2** (`full_shard`) and **DeepSpeed** (ZeRO-2, ZeRO-3, and ZeRO++ with quantized communications) [docs/commands.md:18-19]().
*   **Offloading:** Supports ZeRO-3 with CPU parameter offloading (`--deepspeed zero3_offload`) to train models exceeding total VRAM [CHANGELOG.md:78-82]().

**Sources:** [src/soup_cli/commands/train.py:90-103](), [docs/commands.md:18-20]()

---

### The Trainer Lifecycle
Each task wrapper follows a standard internal lifecycle to ensure consistent experiment tracking and artifact generation.

1.  **`setup()`**: Applies `training.seed` to the global RNG and torch generators before model loading to ensure deterministic LoRA initialization [CHANGELOG.md:19-34](). Loads the model via `transformers`, `unsloth`, or `mlx` backends.
2.  **`prepare_data()`**: Handles format normalization, tokenization, and optional **Multipack FFD bin-packing** to eliminate padding waste [docs/peft-and-efficiency.md:95-103]().
3.  **`train()`**: Executes the main loop, managing gradient accumulation, checkpointing, and logging to TensorBoard or Weights & Biases.
4.  **`on_train_end()`**: Handles adapter merging, model export (GGUF/ONNX), and `ShipVerdict` evaluation gates.

**Sources:** [src/soup_cli/trainer/sft.py:165-183](), [CHANGELOG.md:64-72](), [docs/peft-and-efficiency.md:112-114]()

---

### Training Paradigms (Child Pages)

#### [Supervised Fine-Tuning (SFT)](#2.1)
The primary entry point for instruction tuning. Supports vision/multimodal models, **Multipack** sampling, and **Spectrum** targeted fine-tuning. For details, see [Supervised Fine-Tuning (SFT)](#2.1).

#### [Preference Optimization (DPO, ORPO, SimPO, KTO, IPO, BCO)](#2.2)
Direct alignment from human preferences without reinforcement learning. Includes **DPO**, **ORPO**, **SimPO**, and **KTO**. For details, see [Preference Optimization (DPO, ORPO, SimPO, KTO, IPO, BCO)](#2.2).

#### [Reinforcement Learning (GRPO, PPO, RLVR)](#2.3)
Advanced alignment for reasoning tasks. Features **GRPO** (Group Relative Policy Optimization) which eliminates the need for a critic model, and **RLVR** for verifiable reward environments (e.g., code execution). For details, see [Reinforcement Learning (GRPO, PPO, RLVR)](#2.3).

#### [Reward Hacking Detection and Mitigation](#2.4)
A closed-loop system that monitors for "reward hacking" (where the model exploits reward functions). Uses **InfoRM** detectors and PID controllers to adjust KL-penalty or rollback checkpoints. For details, see [Reward Hacking Detection and Mitigation](#2.4).

#### [Specialised Training Tasks](#2.5)
Support for non-text tasks including **ASR** (Whisper), **TTS**, **Sequence Classification**, and **Process Reward Model (PRM)** training. For details, see [Specialised Training Tasks](#2.5).

---

