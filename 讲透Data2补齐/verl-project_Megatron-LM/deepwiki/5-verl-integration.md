<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/Megatron-LM · page 5 VERL Integration · fetched 2026-11-22 -->

# VERL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/verl/README.md](experimental/lite/examples/verl/README.md)
- [experimental/lite/examples/verl/scripts/run_qwen3moe_sft.sh](experimental/lite/examples/verl/scripts/run_qwen3moe_sft.sh)
- [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml](experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml)
- [experimental/lite/examples/verl/verl_mlite/engine/config.py](experimental/lite/examples/verl/verl_mlite/engine/config.py)
- [experimental/lite/examples/verl/verl_mlite/launch.py](experimental/lite/examples/verl/verl_mlite/launch.py)
- [experimental/lite/megatron/lite/runtime/contracts/weights.py](experimental/lite/megatron/lite/runtime/contracts/weights.py)
- [experimental/lite/tests/unit/verl/test_mlite_qat_yaml_unit.py](experimental/lite/tests/unit/verl/test_mlite_qat_yaml_unit.py)

</details>



The VERL integration layer provides a bridge between the Megatron Lite (`mlite`) runtime and the [VERL](https://github.com/volcengine/verl) framework. This integration allows Megatron Lite to serve as a high-performance training engine for Actor and Reference models within Reinforcement Learning from Human Feedback (RLHF) pipelines, such as PPO and GRPO.

The integration is encapsulated in the `verl_mlite` Python package, which registers a custom engine backend and provides a compatibility layer to handle dependency gaps between Megatron-LM, Transformers, and vLLM.

## Architecture Overview

The integration follows a decoupled design where the `verl_mlite` package acts as a plugin to VERL. It registers the `mlite` engine strategy, allowing users to select Megatron Lite via Hydra configurations.

### System-to-Code Mapping

The following diagram illustrates how high-level RLHF components map to specific classes and modules within the `verl_mlite` and `megatron.lite` namespaces.

**Diagram: RLHF Engine Mapping**
```mermaid
graph TD
    subgraph "VERL Framework Space"
        A["verl.workers.actor.BasePPOActor"]
        B["verl.workers.ref.BasePPORef"]
    end

    subgraph "VERL Integration Layer (verl_mlite)"
        C["MegatronLiteEngine"]
        D["MegatronLiteEngineConfig"]
        E["verl_mlite.compat.apply_runtime_patches"]
    end

    subgraph "Megatron Lite Runtime Space"
        F["megatron.lite.runtime.MegatronLiteRuntime"]
        G["megatron.lite.runtime.MegatronLiteEngine"]
    end

    A -->|"uses strategy='mlite'"| C
    B -->|"uses strategy='mlite'"| C
    C -->|"instantiates"| F
    D -->|"configures"| C
    E -->|"monkey-patches"| A
    F -->|"contains"| G
```
Sources: [experimental/lite/examples/verl/verl_mlite/engine/config.py:15-19](), [experimental/lite/examples/verl/verl_mlite/engine/mlite_engine.py:12-13](), [experimental/lite/examples/verl/verl_mlite/launch.py:12-22]()

## The verl_mlite Package

The `verl_mlite` package is the entry point for using Megatron Lite with VERL. It performs three primary functions:
1.  **Backend Registration**: It registers the `mlite` engine with VERL's `EngineRegistry` [experimental/lite/examples/verl/verl_mlite/launch.py:18-20]().
2.  **Configuration Management**: It provides a Hydra-compatible `MegatronLiteEngineConfig` that mirrors the parameters of the underlying `mlite` runtime [experimental/lite/examples/verl/verl_mlite/config/engine/mlite.yaml:1-27]().
3.  **Runtime Compatibility**: It applies patches to the environment to ensure interoperability between different versions of Transformers and vLLM [experimental/lite/examples/verl/verl_mlite/launch.py:17-17]().

### Package Layout
| Path | Description |
| :--- | :--- |
| `verl_mlite/engine/` | Implementation of the `BaseEngine` and Hydra config objects. |
| `verl_mlite/config/` | Hydra YAML files for engines, actors, and references. |
| `verl_mlite/compat/` | Runtime patches for site-packages and dependency bridging. |
| `scripts/` | Runnable shell scripts for SFT and GRPO. |

Sources: [experimental/lite/examples/verl/README.md:10-21]()

## Key Integration Components

### MegatronLiteEngine & Engine Config
The `MegatronLiteEngine` implements the VERL `BaseEngine` interface. It manages the lifecycle of the model, including initialization, forward/backward passes, and checkpointing. It supports advanced features like Parameter/Optimizer offloading to CPU and Quantization-Aware Training (QAT).

For details, see [MegatronLiteEngine & VERL Engine Config](#5.1).

### Compatibility Layer & Weight Resync
Because RLHF involves multiple models (Actor, Rollout, Reference, Critic) potentially running in different processes or frameworks, `verl_mlite` includes a compatibility layer. This layer handles "weight resync"—the process of moving updated weights from the training Actor (Megatron Lite) to the inference Rollout (typically vLLM). It supports multiple formats including `BF16`, `BLOCK_FP8`, and `MXFP4`.

For details, see [Compatibility Layer & Weight Resync](#5.2).

### Launch Scripts & Recipes
The integration provides production-ready recipes for training state-of-the-art models. This includes support for Qwen3 MoE and DeepSeek-V4 using SFT and GRPO. These scripts manage the complex environment setup, including `PYTHONPATH` adjustments and hardware-specific optimizations.

For details, see [VERL Launch Scripts & Recipes](#5.3).

## Integration Lifecycle

The following diagram shows the initialization and execution flow when launching a VERL task with the `mlite` backend.

**Diagram: Integration Execution Flow**
```mermaid
sequenceDiagram
    participant Shell as "scripts/run_qwen3moe_sft.sh"
    participant Launch as "verl_mlite.launch"
    participant Compat as "verl_mlite.compat"
    participant Engine as "verl_mlite.engine.mlite_engine"
    participant MLite as "megatron.lite.runtime"

    Shell->>Launch: python -m verl_mlite.launch verl.trainer.main
    Launch->>Compat: apply_runtime_patches()
    Launch->>Engine: Import (Register "mlite" strategy)
    Launch->>Engine: MegatronLiteEngine.initialize()
    Engine->>MLite: MegatronLiteRuntime.build_runtime()
    Engine->>MLite: MegatronLiteEngine.load_hf_weights()
    Note over Engine, MLite: Training Loop Starts
    Engine->>MLite: forward_backward_batch()
```
Sources: [experimental/lite/examples/verl/verl_mlite/launch.py:12-22](), [experimental/lite/examples/verl/scripts/run_qwen3moe_sft.sh:105-131](), [experimental/lite/examples/verl/README.md:12-13]()

## Summary of Sub-Pages

### [MegatronLiteEngine & VERL Engine Config](#5.1)
Deep dive into the `BaseEngine` implementation. Covers `initialize()`, `forward_backward_batch()`, and the `mlite.yaml` Hydra schema.

### [Compatibility Layer & Weight Resync](#5.2)
Covers the `sitecustomize.py` patching strategy, Transformers/vLLM bridging, and the `ResyncFormat` contracts for weight streaming.

### [VERL Launch Scripts & Recipes](#5.3)
Details on the runnable scripts for Qwen3 and DeepSeek, including dynamic context parallelism (CP) and router replay (R3) configurations.

---

