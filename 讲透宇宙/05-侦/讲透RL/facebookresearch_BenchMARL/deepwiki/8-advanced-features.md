<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 8 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [benchmarl/utils.py](benchmarl/utils.py)
- [docs/source/concepts/features.rst](docs/source/concepts/features.rst)

</details>



This document covers the advanced functionality available in BenchMARL for production-level experiment management, including logging systems, checkpointing, evaluation pipelines, device management, and extensibility features. For basic experiment setup and configuration, see [Core Concepts](#3). For extending BenchMARL with custom components, see [Extending BenchMARL](#8.2).

## Logging System

BenchMARL provides a comprehensive logging infrastructure that supports multiple backends and formats through the `Logger` class and integrated reporting systems.

### Multi-Backend Logging Architecture

```mermaid
graph TB
    subgraph "Logger System"
        Logger["Logger"]
        LoggerConfig["ExperimentConfig.loggers"]
        
        Logger --> TensorBoard["TensorboardLogger"]
        Logger --> WandB["WandbLogger"] 
        Logger --> CSV["CSVLogger"]
        Logger --> MLFlow["MLFlowLogger"]
    end
    
    subgraph "Data Collection"
        CollectionMetrics["log_collection()"]
        TrainingMetrics["log_training()"]
        EvaluationMetrics["log_evaluation()"]
        HyperParams["log_hparams()"]
    end
    
    subgraph "Output Formats"
        JsonWriter["JsonWriter"]
        VideoFrames["Video Rendering"]
        Metrics["Scalar Metrics"]
        HParams["Hyperparameters"]
    end
    
    LoggerConfig --> Logger
    CollectionMetrics --> Logger
    TrainingMetrics --> Logger
    EvaluationMetrics --> Logger
    HyperParams --> Logger
    
    Logger --> JsonWriter
    Logger --> VideoFrames
    Logger --> Metrics
    Logger --> HParams
    
    JsonWriter --> MarLEval["MARL-Eval Compatible JSON"]
```

The logging system automatically tracks training metrics, collection statistics, evaluation results, and hyperparameters across all configured backends. The `Logger` class coordinates between different logger implementations and handles format conversion.

**Sources:** [benchmarl/experiment/logger.py:29-84](), [benchmarl/conf/experiment/base_experiment.yaml:102-111]()

### Metrics Collection and Reporting

```mermaid
graph LR
    subgraph "Collection Phase"
        Batch["TensorDictBase batch"]
        GlobalDone["_get_global_done()"]
        GroupRewards["_log_individual_and_group_rewards()"]
    end
    
    subgraph "Training Phase"  
        TrainingTD["training_td"]
        LossValues["Loss Values"]
        GradNorms["Gradient Norms"]
    end
    
    subgraph "Evaluation Phase"
        Rollouts["List[TensorDictBase]"]
        VideoFrames["video_frames"]
        EpisodeRewards["Episode Rewards"]
    end
    
    Batch --> GlobalDone
    GlobalDone --> GroupRewards
    
    TrainingTD --> LossValues
    LossValues --> GradNorms
    
    Rollouts --> EpisodeRewards
    Rollouts --> VideoFrames
    
    GroupRewards --> JsonWriter
    LossValues --> JsonWriter  
    EpisodeRewards --> JsonWriter
```

The system automatically extracts and logs relevant metrics from training batches, loss computations, and evaluation rollouts. Group-level and agent-level statistics are computed and aggregated appropriately.

**Sources:** [benchmarl/experiment/logger.py:113-165](), [benchmarl/experiment/logger.py:176-260]()

## Checkpointing and State Management

BenchMARL implements comprehensive state persistence through the checkpointing system, enabling experiment resumption and model deployment.

### State Dictionary Architecture

```mermaid
graph TB
    subgraph "Experiment State"
        ExperimentState["state_dict()"]
        TotalTime["total_time"]
        TotalFrames["total_frames"] 
        ItersPerfomed["n_iters_performed"]
        MeanReturn["mean_return"]
    end
    
    subgraph "Algorithm State"
        LossModules["loss_{group}"]
        ReplayBuffers["buffer_{group}"]
        Collector["collector"]
    end
    
    subgraph "Persistence Layer"
        CheckpointFile["checkpoint_{frames}.pt"]
        ConfigPickle["config.pkl"]
        KeepCheckpoints["keep_checkpoints_num"]
    end
    
    ExperimentState --> TotalTime
    ExperimentState --> TotalFrames
    ExperimentState --> ItersPerfomed  
    ExperimentState --> MeanReturn
    
    ExperimentState --> LossModules
    ExperimentState --> ReplayBuffers
    ExperimentState --> Collector
    
    LossModules --> CheckpointFile
    ReplayBuffers --> CheckpointFile
    Collector --> CheckpointFile
    
    CheckpointFile --> ConfigPickle
    CheckpointFile --> KeepCheckpoints
```

The checkpointing system captures complete experiment state including training progress, model parameters, optimizer states, and replay buffer contents. Automatic checkpoint rotation prevents disk space issues.

**Sources:** [benchmarl/experiment/experiment.py:947-965](), [benchmarl/experiment/experiment.py:967-1012]()

### Checkpoint Management and Restoration

The system provides flexible checkpoint management with configurable intervals and automatic cleanup:

| Configuration Parameter | Purpose | Default |
|------------------------|---------|---------|
| `checkpoint_interval` | Frames between checkpoints | 0 (disabled) |
| `checkpoint_at_end` | Save final checkpoint | False |
| `keep_checkpoints_num` | Max checkpoints to retain | 3 |
| `restore_file` | Checkpoint file to load | null |
| `restore_map_location` | Device mapping for loading | null |

**Sources:** [benchmarl/conf/experiment/base_experiment.yaml:123-130](), [benchmarl/experiment/experiment.py:376-377]()

## Evaluation and Rendering

The evaluation system provides comprehensive model assessment with optional video rendering and configurable evaluation protocols.

### Evaluation Pipeline Architecture

```mermaid
graph TB
    subgraph "Evaluation Trigger"
        EvaluationInterval["evaluation_interval"]
        EvaluationCheck["total_frames % evaluation_interval == 0"]
    end
    
    subgraph "Evaluation Execution"
        EvaluationLoop["_evaluation_loop()"]
        StaticSeed["evaluation_static"]
        DeterministicActions["evaluation_deterministic_actions"]
        EvaluationEpisodes["evaluation_episodes"]
    end
    
    subgraph "Rollout Collection"
        TestEnv["test_env"]
        Policy["policy"]
        MaxSteps["max_steps"]
        RenderCallback["render_callback"]
    end
    
    subgraph "Output Generation"
        Rollouts["List[TensorDictBase]"]
        VideoFrames["video_frames"]
        EvalMetrics["evaluation metrics"]
    end
    
    EvaluationInterval --> EvaluationCheck
    EvaluationCheck --> EvaluationLoop
    
    EvaluationLoop --> StaticSeed
    EvaluationLoop --> DeterministicActions
    EvaluationLoop --> EvaluationEpisodes
    
    StaticSeed --> TestEnv
    DeterministicActions --> Policy
    EvaluationEpisodes --> MaxSteps
    
    TestEnv --> Rollouts
    RenderCallback --> VideoFrames
    Policy --> EvalMetrics
    
    Rollouts --> EvalMetrics
    VideoFrames --> EvalMetrics
```

The evaluation system runs periodically during training and supports both deterministic and stochastic evaluation modes. Video rendering captures the first evaluation episode when enabled.

**Sources:** [benchmarl/experiment/experiment.py:881-944](), [benchmarl/conf/experiment/base_experiment.yaml:89-101]()

## Device Management

BenchMARL supports heterogeneous device configurations for optimal performance across different hardware setups.

### Multi-Device Architecture

```mermaid
graph TB
    subgraph "Device Configuration"
        SamplingDevice["sampling_device"]
        TrainDevice["train_device"] 
        BufferDevice["buffer_device"]
    end
    
    subgraph "Data Collection"
        EnvSimulation["Environment Simulation"]
        PolicyExecution["Policy Execution"]
        Collector["SyncDataCollector"]
    end
    
    subgraph "Training Pipeline"
        LossComputation["Loss Computation"]
        GradientUpdates["Gradient Updates"]
        ParameterSync["Parameter Synchronization"]
    end
    
    subgraph "Memory Management"
        ReplayBuffer["Replay Buffer Storage"]
        DiskStorage["LazyMemmapStorage"]
        TensorStorage["LazyTensorStorage"]
    end
    
    SamplingDevice --> EnvSimulation
    SamplingDevice --> PolicyExecution
    SamplingDevice --> Collector
    
    TrainDevice --> LossComputation
    TrainDevice --> GradientUpdates
    TrainDevice --> ParameterSync
    
    BufferDevice --> ReplayBuffer
    BufferDevice --> DiskStorage
    BufferDevice --> TensorStorage
```

The device management system allows independent device assignment for collection, training, and storage operations, enabling optimal resource utilization and memory management.

**Sources:** [benchmarl/conf/experiment/base_experiment.yaml:5-11](), [benchmarl/algorithms/common.py:180-191]()

### Storage Backend Selection

| Buffer Device | Storage Type | Use Case |
|---------------|--------------|----------|
| `"cpu"` | `LazyTensorStorage` | CPU-based buffer storage |
| `"cuda"` | `LazyTensorStorage` | GPU-based buffer storage |
| `"disk"` | `LazyMemmapStorage` | Disk-based storage for large buffers |

**Sources:** [benchmarl/algorithms/common.py:180-191]()

## Callback System

BenchMARL provides a flexible callback system for custom experiment monitoring and intervention through the `Callback` interface.

### Callback Hook Points

```mermaid
graph TB
    subgraph "Experiment Lifecycle"
        Setup["_on_setup()"]
        BatchCollected["_on_batch_collected()"]
        TrainStep["_on_train_step()"]
        TrainEnd["_on_train_end()"]
        EvaluationEnd["_on_evaluation_end()"]
    end
    
    subgraph "Callback Interface"
        OnSetup["on_setup()"]
        OnBatchCollected["on_batch_collected()"]
        OnTrainStep["on_train_step()"]
        OnTrainEnd["on_train_end()"]
        OnEvaluationEnd["on_evaluation_end()"]
    end
    
    subgraph "Callback Implementation"
        CustomCallback["Custom Callback"]
        CallbackLogic["User-Defined Logic"]
        CallbackReturn["Optional Return Values"]
    end
    
    Setup --> OnSetup
    BatchCollected --> OnBatchCollected
    TrainStep --> OnTrainStep
    TrainEnd --> OnTrainEnd
    EvaluationEnd --> OnEvaluationEnd
    
    OnSetup --> CustomCallback
    OnBatchCollected --> CustomCallback
    OnTrainStep --> CustomCallback
    OnTrainEnd --> CustomCallback
    OnEvaluationEnd --> CustomCallback
    
    CustomCallback --> CallbackLogic
    CallbackLogic --> CallbackReturn
```

The callback system enables custom monitoring, logging, early stopping, and other intervention strategies without modifying core experiment code.

**Sources:** [benchmarl/experiment/experiment.py:317-347](), [benchmarl/experiment/callback.py]()

## Advanced Configuration

Advanced experiment configuration enables fine-tuning of performance, memory usage, and training dynamics through the `ExperimentConfig` dataclass.

### Performance and Memory Configuration

| Configuration Category | Key Parameters | Purpose |
|------------------------|----------------|---------|
| **Collection** | `parallel_collection`, `collect_with_grad` | Collection strategy optimization |
| **Memory** | `buffer_device`, `off_policy_memory_size` | Memory management |
| **Training** | `clip_grad_norm`, `clip_grad_val` | Gradient clipping |
| **Exploration** | `exploration_eps_init`, `exploration_anneal_frames` | Exploration strategy |

### Batch Size and Training Configuration

```mermaid
graph LR
    subgraph "On-Policy Settings"
        OnPolicyFrames["on_policy_collected_frames_per_batch"]
        OnPolicyEnvs["on_policy_n_envs_per_worker"]
        OnPolicyMinibatch["on_policy_minibatch_size"]
        OnPolicyIters["on_policy_n_minibatch_iters"]
    end
    
    subgraph "Off-Policy Settings"
        OffPolicyFrames["off_policy_collected_frames_per_batch"]
        OffPolicyEnvs["off_policy_n_envs_per_worker"]
        OffPolicyBatch["off_policy_train_batch_size"]
        OffPolicySteps["off_policy_n_optimizer_steps"]
    end
    
    subgraph "Computed Values"
        TrainBatchSize["train_batch_size()"]
        TrainMinibatchSize["train_minibatch_size()"]
        OptimizerSteps["n_optimizer_steps()"]
    end
    
    OnPolicyFrames --> TrainBatchSize
    OnPolicyMinibatch --> TrainMinibatchSize
    OnPolicyIters --> OptimizerSteps
    
    OffPolicyBatch --> TrainBatchSize
    OffPolicyBatch --> TrainMinibatchSize
    OffPolicySteps --> OptimizerSteps
```

The configuration system automatically computes derived training parameters based on whether algorithms are on-policy or off-policy, ensuring optimal batch sizing and training frequency.

**Sources:** [benchmarl/experiment/experiment.py:54-315](), [benchmarl/conf/experiment/base_experiment.yaml:54-86]()

---

