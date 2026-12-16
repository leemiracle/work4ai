<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 2 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlinf/config.py](rlinf/config.py)
- [rlinf/envs/action_utils.py](rlinf/envs/action_utils.py)
- [rlinf/models/embodiment/openpi/__init__.py](rlinf/models/embodiment/openpi/__init__.py)
- [rlinf/models/embodiment/openpi/checkpoint.py](rlinf/models/embodiment/openpi/checkpoint.py)

</details>



RLinf utilizes [Hydra](https://hydra.cc/) for compositional configuration management, enabling modular experiment design through YAML-based configuration files. This system allows users to define complex distributed training setups by composing reusable configuration components and overriding specific parameters without modifying code.

For information about how configurations are used to instantiate workers and manage distributed execution, see [Distributed Scheduler](#3.1). For details on configuring specific RL algorithms and models, see [Algorithm and Model Configuration](#2.3).

Sources: [rlinf/config.py:15-41]()

## Configuration Composition

Hydra enables hierarchical composition where base configuration files are inherited and selectively overridden using OmegaConf [rlinf/config.py:25-26](). Configuration files are organized by component type and can be composed using the `defaults` directive. The `<group>@<target>` syntax is used to mount presets onto specific configuration nodes.

**Title: Configuration Composition Flow**
```mermaid
graph TB
    MainConfig["MainHydraEntryPoint"] --> HydraMain["hydra.main"]
    HydraMain --> ConfigPath["config_path='config'"]
    HydraMain --> ConfigName["config_name='experiment_config'"]
    
    subgraph ConfigResolution["Hydra Configuration Resolution"]
        A["YAMLFiles"] --> B["DefaultsSection"]
        B --> C["GroupOverrides"]
        C --> D["FinalMergedOmegaConfObject"]
    end

    ConfigName --> ConfigResolution
    D --> ValidateCfg["validate_cfg"]
    ValidateCfg --> ClusterInit["Cluster"]
    ValidateCfg --> ComponentPlacementInit["HybridComponentPlacement"]
    
    subgraph WorkerInstantiation["Worker Instantiation Space"]
        ComponentPlacementInit --> ActorPlacement["actor_placement = get_strategy('actor')"]
        ActorPlacement --> ActorWorkerGroup["FSDPActor.create_group"]
        
        ComponentPlacementInit --> RolloutPlacement["rollout_placement = get_strategy('rollout')"]
        RolloutPlacement --> RolloutWorkerGroup["MultiStepRolloutWorker.create_group"]
        
        ComponentPlacementInit --> EnvPlacement["env_placement = get_strategy('env')"]
        EnvPlacement --> EnvWorkerGroup["EnvWorker.create_group"]
    end

    ActorWorkerGroup & RolloutWorkerGroup & EnvWorkerGroup --> EmbodiedRunnerInit["EmbodiedRunner"]
    EmbodiedRunnerInit --> RunnerRun["runner.run()"]
```

For details on how Hydra defaults work, configuration inheritance, overrides, and searchpath resolution for modular experiment design, see [Hydra Composition and Defaults](#2.1).

Sources: [rlinf/config.py:15-41]()

## Configuration File Structure

All RLinf experiments follow a standard configuration structure defined via `omegaconf.DictConfig` [rlinf/config.py:25-26](). The system supports multiple model backends, embodied policies (such as OpenPI and OpenVLA), and execution modes registered via `SupportedModel` [rlinf/config.py:50-86]().

| Section | Purpose | Code Reference / Implementation |
|---------|---------|---------------------------------|
| `cluster` | Distributed execution topology, node counts, and component placement | `rlinf.scheduler.cluster.Cluster` [rlinf/config.py:31]() |
| `runner` | Training loop orchestration, task types, logging, and checkpointing | `EmbodiedRunner`, `ReasoningRunner` |
| `algorithm` | RL hyperparameters (PPO, GRPO, SAC), loss types, and advantage estimation | Advantage estimation and loss configs |
| `actor` | Training worker logic, model architecture (`SupportedModel`), precision, and backend settings | `rlinf.config.SupportedModel` [rlinf/config.py:50-86]() |
| `rollout` | Inference engine settings (vLLM/SGLang/HuggingFace), precision, and backend configuration | `rlinf.config.torch_dtype_from_precision` [rlinf/config.py:38-40]() |
| `env` | Environment simulation settings, parallel env counts, and auto-reset | `rlinf.envs.SupportedEnvType` [rlinf/config.py:30]() |
| `reward` | Reward model usage and configurations (e.g., `ResNet`, trend rewards) | `SupportedModel.RESNET_REWARD` [rlinf/config.py:117]() |
| `critic` | Critic model usage and value-function heads | `SupportedModel.RECAP_VALUE_MODEL` [rlinf/config.py:119-124]() |

Sources: [rlinf/config.py:30-40](), [rlinf/config.py:50-124]()

## Component Placement Strategies

The `cluster` section defines the distributed execution topology using `Cluster` and `HybridComponentPlacement` [rlinf/config.py:31-36](). Placement strategies determine how workers are distributed across nodes, supporting packed, disaggregated, and automated layouts.

**Title: Config Entity to Implementation Mapping**
```mermaid
graph LR
    subgraph ConfigSpace["Natural Language & YAML Config Space"]
        YAMLPlacement["cluster.component_placement"]
        YAMLNodes["cluster.num_nodes"]
        YAMLModel["actor.model.model_type"]
        YAMLBackend["rollout.generation_backend"]
    end
    
    subgraph CodeClasses["Code Entity Space"]
        CC_CC["Cluster"]
        CC_PS["HybridComponentPlacement"]
        CC_SM["SupportedModel"]
        CC_MSW["MultiStepRolloutWorker"]
    end
    
    subgraph SystemExecution["System Execution Space"]
        RunnerEmbodied["EmbodiedRunner"]
    end
    
    YAMLPlacement --> CC_PS
    CC_PS -- "get_strategy" --> CC_SM
    YAMLNodes --> CC_CC
    YAMLModel --> CC_SM
    YAMLBackend --> CC_MSW
```

For details on COLLOCATED, DISAGGREGATED, and AUTO modes, GPU allocation syntax, and how to configure multi-node distributed training, see [Component Placement Strategies](#2.2).

Sources: [rlinf/config.py:31-36](), [rlinf/config.py:50-86]()

## Algorithm and Model Configuration

RLinf provides modular configurations for RL algorithms (such as PPO, SAC, and GRPO), neural network architectures registered via `SupportedModel` (e.g., `SupportedModel.QWEN2_5`, `SupportedModel.OPENPI`, `SupportedModel.OPENVLA`), optimization hyperparameters, and sampling strategies [rlinf/config.py:88-115](). These are organized under the `algorithm`, `actor`, `critic`, and `rollout` config blocks.

For documentation on how to configure RL algorithms, model architectures, training hyperparameters, and sampling parameters, see [Algorithm and Model Configuration](#2.3).

Sources: [rlinf/config.py:88-115]()

---

