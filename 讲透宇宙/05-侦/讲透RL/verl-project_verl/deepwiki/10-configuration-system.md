<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 10 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/config/_generated_ppo_megatron_trainer.yaml](verl/trainer/config/_generated_ppo_megatron_trainer.yaml)
- [verl/trainer/config/_generated_ppo_torchtitan_trainer.yaml](verl/trainer/config/_generated_ppo_torchtitan_trainer.yaml)
- [verl/trainer/config/_generated_ppo_trainer.yaml](verl/trainer/config/_generated_ppo_trainer.yaml)
- [verl/trainer/config/_generated_ppo_veomni_trainer.yaml](verl/trainer/config/_generated_ppo_veomni_trainer.yaml)
- [verl/trainer/config/rollout/rollout.yaml](verl/trainer/config/rollout/rollout.yaml)
- [verl/workers/config/rollout.py](verl/workers/config/rollout.py)

</details>



## Purpose and Scope

This document describes verl's Hydra-based configuration system, which provides a flexible, hierarchical approach to managing training parameters. The system uses YAML files for declarative configuration and OmegaConf for advanced features like variable interpolation, default values, and type validation. 

As a parent page, this section provides a high-level overview of the configuration architecture and domains. For detailed breakdowns of specific sub-topics, refer to the following child pages:
- **Configuration Structure**: For details on Hydra/OmegaConf integration, `BaseConfig` dataclasses, CLI overrides, and tooling like `print_cfg.py`, see [Configuration Structure](#10.1).
- **Model Configuration**: For details on `HFModelConfig` and model-related parameters, see [Model Configuration](#10.2).
- **Engine Configuration**: For details on FSDP, Megatron, VeOmni, and TorchTitan engine configurations and optimizers, see [Engine Configuration](#10.3).
- **Rollout Configuration**: For details on `RolloutConfig`, backends, sampling, multi-turn setups, servers, Prometheus, and profiling, see [Rollout Configuration](#10.4).
- **Algorithm Configuration**: For details on algorithm-specific parameters and actor/critic/reference configurations, see [Algorithm Configuration](#10.5).
- **Complete Configuration Examples**: For fully annotated YAML configurations for FSDP and Megatron, see [Complete Configuration Examples](#10.6).

---

## Configuration Architecture

The configuration system follows a structured hierarchy where specialized configuration dataclasses inherit from `BaseConfig` [verl/base_config.py:20-20]() and are instantiated from YAML files via Hydra. The `RayPPOTrainer` and associated workers use these validated objects to initialize distributed training and inference engines. The utility function `omega_conf_to_dataclass` serves as the primary entry point for converting raw Hydra configurations into typed Python objects [verl/utils/config.py:23-23]().

### Configuration Flow

The following diagram illustrates how raw YAML files and CLI arguments are processed and transformed into typed Python objects used by the training logic.

Title: verl Configuration Flow
```mermaid
graph TB
    subgraph "Sources"
        YAML_Files["YAML_Files e.g., ppo_trainer.yaml"] --> Hydra_Compose["Hydra_Compose"]
        CLI_Args["CLI_Args e.g., actor.optim.lr=1e-5"] --> Hydra_Compose
        Defaults["Defaults Defined in Dataclasses"] --> Dataclass_Inst["Dataclass_Inst"]
    end
    
    subgraph "Processing"
        Hydra_Compose -->|"Returns"| DictConfig["DictConfig"]
        DictConfig -->|"Passed to"| omega_conf_to_dataclass["omega_conf_to_dataclass"]
        omega_conf_to_dataclass -->|"Instantiates via Hydra"| Dataclass_Inst
    end
    
    subgraph "Runtime_Entities"
        Dataclass_Inst -->|"Maps to"| ActorConfig["FSDPActorConfig"]
        Dataclass_Inst -->|"Maps to"| RolloutConfig["RolloutConfig"]
        Dataclass_Inst -->|"Maps to"| EngineConfig["FSDPEngineConfig"]
    end
```
Sources: [verl/utils/config.py:23-65](), [verl/base_config.py:20-20](), [verl/trainer/config/_generated_ppo_trainer.yaml:6-157]()

### Configuration Entity Mapping

The system maps YAML fields to specific Python classes using the `_target_` field [verl/utils/config.py:43-50](). This allows the codebase to maintain strict type annotations and dot-notation access across distributed worker boundaries.

Title: Configuration Entity Mapping to Code Symbols
```mermaid
graph TD
    subgraph "Base_Structure"
        BaseConfig["BaseConfig"] --> FSDPActorConfig["FSDPActorConfig"]
        BaseConfig --> McoreActorConfig["McoreActorConfig"]
        BaseConfig --> VeOmniActorConfig["VeOmniActorConfig"]
        BaseConfig --> TorchTitanActorConfig["TorchTitanActorConfig"]
    end

    subgraph "Engine_Entities"
        FSDPEngineConfig["FSDPEngineConfig"]
        McoreEngineConfig["McoreEngineConfig"]
        VeOmniEngineConfig["VeOmniEngineConfig"]
        TorchtitanEngineConfig["TorchtitanEngineConfig"]
    end

    subgraph "Component_Configs"
        PolicyLossConfig["PolicyLossConfig"]
        RolloutConfig["RolloutConfig"]
        MtpConfig["MtpConfig"]
        CheckpointEngineConfig["CheckpointEngineConfig"]
    end

    FSDPActorConfig -->|"uses"| FSDPEngineConfig
    McoreActorConfig -->|"uses"| McoreEngineConfig
    VeOmniActorConfig -->|"uses"| VeOmniEngineConfig
    TorchTitanActorConfig -->|"uses"| TorchtitanEngineConfig
    
    FSDPActorConfig -->|"configures"| PolicyLossConfig
    RolloutConfig -->|"manages"| MtpConfig
```
Sources: [verl/workers/config/rollout.py:145-186](), [verl/trainer/config/_generated_ppo_trainer.yaml:28-60](), [verl/trainer/config/_generated_ppo_megatron_trainer.yaml:45-99](), [verl/trainer/config/_generated_ppo_veomni_trainer.yaml:25-63](), [verl/trainer/config/_generated_ppo_torchtitan_trainer.yaml:23-53]()

---

## Overview of Configuration Domains

The configuration space is broken down into modular components that govern specific subsystems of the HybridFlow architecture:

1. **Structure and Tooling**: Managed through Hydra composition and `BaseConfig` subclasses [verl/base_config.py:20-20](). Refer to [Configuration Structure](#10.1).
2. **Model Parameters**: Governs path resolution, precision, and architectural attributes via `HFModelConfig`. Refer to [Model Configuration](#10.2).
3. **Training Engines**: Defines parallelism, memory offloading, and backend strategies for FSDP, Megatron-Core, VeOmni, and TorchTitan. Refer to [Engine Configuration](#10.3).
4. **Rollout and Inference**: Configures vLLM, SGLang, sampling hyperparameters, multi-turn chat templates, and Prometheus tracing metrics through `RolloutConfig` [verl/workers/config/rollout.py:184-194](). Refer to [Rollout Configuration](#10.4).
5. **RL Algorithms**: Dictates advantage estimation formulas, KL penalty coefficients, loss aggregation modes, and actor/critic/reference tuning parameters. Refer to [Algorithm Configuration](#10.5).
6. **Reference Layouts**: Provides complete YAML templates for multi-node deployments and single-node FSDP/Megatron setups [verl/trainer/config/_generated_ppo_trainer.yaml:1-4](). Refer to [Complete Configuration Examples](#10.6).

Sources: [verl/base_config.py:20-20](), [verl/workers/config/rollout.py:184-194](), [verl/trainer/config/_generated_ppo_trainer.yaml:1-4]()

---

