<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [areno/accel/_extension.py](areno/accel/_extension.py)
- [areno/api/advantages.py](areno/api/advantages.py)
- [areno/api/algorithms.py](areno/api/algorithms.py)
- [areno/api/openai_chat.py](areno/api/openai_chat.py)
- [areno/api/tool_call_parser.py](areno/api/tool_call_parser.py)
- [areno/cli/train.py](areno/cli/train.py)
- [areno/engine/protocol.py](areno/engine/protocol.py)
- [areno/engine/runtime/rollout.py](areno/engine/runtime/rollout.py)
- [docs/index.rst](docs/index.rst)
- [tests/test_agentic_cpu.py](tests/test_agentic_cpu.py)
- [tests/test_config_data_cpu.py](tests/test_config_data_cpu.py)
- [tests/test_protocol_cpu.py](tests/test_protocol_cpu.py)
- [tests/test_runtime_utils_cpu.py](tests/test_runtime_utils_cpu.py)
- [tests/test_setup_guardrails_cpu.py](tests/test_setup_guardrails_cpu.py)
- [tests/test_train_cli_config_cpu.py](tests/test_train_cli_config_cpu.py)

</details>



This page defines the technical terms, abbreviations, and domain-specific concepts used throughout the AReno codebase. It serves as a bridge between the reinforcement learning (RL) domain and the specific implementation details of the AReno engine.

## Core Concepts & Terms

### Agentic Rollout
The process of generating trajectories where the model acts as an agent, potentially interacting with external tools or environments via a local OpenAI-compatible proxy. Unlike standard LLM generation, agentic rollouts capture multi-turn interactions, tool calls, and tool responses to form a complete training trajectory.
*   **Implementation**: Managed by `RolloutSession` in [areno/api/agentic.py:31-31]().
*   **Data Flow**: `AgentBatch` expands prompt records [tests/test_agentic_cpu.py:34-35]() into samples that are processed through the `areno serve` proxy.

### Algorithm Registry
A central registry that maps algorithm names (e.g., `gspo`, `grpo`, `ppo`) to their specific `AlgorithmSpec`. This specification defines the trainer class, the default loss function, and whether the algorithm requires a rollout phase.
*   **Implementation**: [areno/api/algorithms.py:24-24]().
*   **Usage**: The CLI uses `get_algorithm` to resolve the requested `--algo` flag [areno/cli/train.py:24-24]().

### areno_accel
The compiled C++/CUDA extension containing fused kernels for high-performance training and inference. It is lazily loaded to allow Python-only tasks (like documentation generation or CPU testing) to run without a GPU.
*   **Implementation**: [areno/accel/_extension.py:1-41]().
*   **Kernels**: Includes fused activations, RMSNorm, and MoE routing [docs/index.rst:149-150]().

### Attention Backend
AReno supports two primary backends for attention:
1.  **Flash**: High-throughput training/inference using `flash-attn`. Default for Ampere+ GPUs.
2.  **Native**: A PyTorch-native fallback for unsupported hardware (e.g., Turing T4) or specific model dimensions (e.g., large head dims) [tests/test_config_data_cpu.py:104-120]().
*   **Implementation**: Selected via `RuntimeConfig` [tests/test_config_data_cpu.py:20-20]().

### Data Pack
A dictionary-like structure containing batched tensors (input IDs, labels, masks) used during the training step. AReno provides utilities to shard these packs across Data Parallel (DP) ranks.
*   **Implementation**: Sharded via `split_data_pack_by_dp` [tests/test_runtime_utils_cpu.py:51-65]().

### DP (Data Parallelism)
A distributed training strategy where the model is replicated across multiple GPU groups, and each group processes a different shard of the data. AReno calculates `dp_size` as `world_size / tp_size` [tests/test_config_data_cpu.py:88-94]().

### TP (Tensor Parallelism)
A strategy where individual model layers (e.g., Linear, Attention) are sharded across multiple GPUs within a node. AReno uses a `TPCluster` protocol for orchestration.
*   **Implementation**: Validated in `ModelConfig.validate_tp` [tests/test_config_data_cpu.py:46-51]().

---

## Natural Language to Code Mapping

The following diagrams bridge the gap between high-level system concepts and the actual code entities.

### Training Loop Orchestration
This diagram shows how CLI options flow into the API and eventually trigger Engine operations.

```mermaid
graph TD
    subgraph "CLI Space (areno/cli/)"
        A["'areno train' command"] --> B["_trainer_config_from_options()"]
    end

    subgraph "API Space (areno/api/)"
        B -- "TrainerConfig" --> C["Trainer class"]
        C --> D["AlgorithmSpec (Registry)"]
        D -- "selects" --> E["xxx_loss_fn"]
    end

    subgraph "Engine Space (areno/engine/)"
        C -- "calls" --> F["ArenoEngine"]
        F -- "manages" --> G["TPCluster / Workers"]
        F -- "executes" --> H["train_step()"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width:2px
```
**Sources**: [areno/cli/train.py:160-161](), [areno/api/algorithms.py:24-24](), [areno/api/trainer.py:127-128]().

### Agentic Rollout Data Flow
This diagram maps the lifecycle of an agentic interaction from messages to training tokens.

```mermaid
graph LR
    subgraph "Input"
        M["OpenAI Messages"]
    end

    subgraph "Normalization (areno/api/openai_chat.py)"
        M --> N["normalize_messages()"]
        N --> P["messages_to_prompt_tokens()"]
    end

    subgraph "Rollout (areno/api/agentic.py)"
        P --> RS["RolloutSession"]
        RS --> AT["AgentTrajectoryTurn"]
    end

    subgraph "Training Preparation"
        AT --> TR["_train_rows_from_samples()"]
        TR --> TK["Token Rows / Loss Masks"]
    end
```
**Sources**: [areno/api/openai_chat.py:14-15](), [areno/api/agentic.py:31-31](), [tests/test_agentic_cpu.py:75-82]().

---

## Technical Abbreviations Table

| Abbreviation | Full Term | Context in AReno | Code Pointer |
| :--- | :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning | Standard NLL loss on prompt-response pairs. | [areno/cli/train.py:1-1]() |
| **DPO** | Direct Preference Optimization | Pairwise preference training without a reward model. | [areno/api/trainer_config.py:27-27]() |
| **GSPO** | Grouped Sequence Policy Optimization | Sequence-level clipped policy gradient (variant of RLVR). | [areno/cli/train.py:105-105]() |
| **GRPO** | Grouped Relative Policy Optimization | Token-level clipped policy gradient with group relative rewards. | [areno/cli/train.py:106-106]() |
| **PPO** | Proximal Policy Optimization | Actor-critic RL algorithm using clipped surrogate loss. | [areno/api/trainer_config.py:29-29]() |
| **KV Cache** | Key-Value Cache | Memory management for inference/rollout tokens. | [tests/test_config_data_cpu.py:79-80]() |
| **TP** | Tensor Parallel | Sharding weights across GPUs (intra-op parallelism). | [areno/engine/config.py:84-84]() |
| **DP** | Data Parallel | Replicating model across GPUs (inter-op parallelism). | [areno/engine/runtime/common.py:17-18]() |

**Sources**: [areno/cli/train.py:1-12](), [areno/api/trainer_config.py:7-15](), [tests/test_config_data_cpu.py:79-94]().

---

## Implementation Details

### Loss Mask Policy
Determines which tokens in a trajectory contribute to the loss calculation. In agentic RL, this is crucial for deciding whether to train on tool calls or only on the final assistant response.
*   **Class**: `LossMaskPolicy` in `areno.api.agentic`.
*   **Behavior**: Can mask `assistant_tool_calls` [tests/test_agentic_cpu.py:60-60]().
*   **Logic**: Uses `_tool_call_loss_mask` to stop masking before tool response sentinels [tests/test_agentic_cpu.py:85-92]().

### Tool Call Parsers
Model-specific logic to extract structured tool calls from raw text generated during rollout.
*   **Protocol**: `ToolCallParser` [areno/api/tool_call_parser.py:27-27]().
*   **Inference**: `infer_tool_call_parser_name` looks at the model path and `chat_template` [areno/api/tool_call_parser.py:52-72]().
*   **Supported**: `Gemma4`, `Qwen`, `MiniCPM`, and a generic `Json` parser [areno/api/tool_call_parser.py:75-164]().

**Sources**: [areno/api/agentic.py:30-31](), [areno/api/tool_call_parser.py:1-164]().