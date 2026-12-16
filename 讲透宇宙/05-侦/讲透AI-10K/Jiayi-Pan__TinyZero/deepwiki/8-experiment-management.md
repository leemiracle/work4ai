<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 8 Experiment Management · fetched 2026-11-19 -->

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.ngc.vllm](docker/Dockerfile.ngc.vllm)
- [docker/Dockerfile.vemlp.vllm.te](docker/Dockerfile.vemlp.vllm.te)
- [examples/ppo_trainer/run_deepseek_megatron.sh](examples/ppo_trainer/run_deepseek_megatron.sh)
- [verl/utils/tracking.py](verl/utils/tracking.py)

</details>



The experiment management system in TinyZero provides unified tracking, logging, and environment management capabilities for distributed PPO training experiments. This system enables researchers to monitor training progress, manage hyperparameters, and track experimental results across multiple backend systems.

For information about the core training orchestration and configuration, see [Core Training System](#3). For details on training scripts and workflow execution, see [Training Workflows](#7).

## Unified Tracking System

The TinyZero experiment management system is built around the `Tracking` class, which provides a unified interface for logging experimental data to multiple backends simultaneously. This abstraction allows researchers to switch between different tracking systems without modifying their training code.

### Tracking Class Architecture

```mermaid
graph TB
    subgraph "Tracking Interface"
        TrackingClass["Tracking"]
        SupportedBackends["supported_backend = ['wandb', 'mlflow', 'console']"]
    end
    
    subgraph "Backend Implementations"
        WandbLogger["wandb logger"]
        MlflowAdapter["_MlflowLoggingAdapter"]
        LocalLogger["LocalLogger (console)"]
    end
    
    subgraph "Logging Operations"
        LogMethod["log(data, step, backend)"]
        DataTransform["_transform_params_to_json_serializable"]
        DictFlattener["_flatten_dict"]
    end
    
    subgraph "Configuration Processing"
        ConfigParams["config parameters"]
        MlflowParams["_compute_mlflow_params_from_objects"]
        JsonSerialization["JSON serialization"]
    end
    
    TrackingClass --> SupportedBackends
    TrackingClass --> WandbLogger
    TrackingClass --> MlflowAdapter
    TrackingClass --> LocalLogger
    
    LogMethod --> WandbLogger
    LogMethod --> MlflowAdapter
    LogMethod --> LocalLogger
    
    ConfigParams --> MlflowParams
    MlflowParams --> DataTransform
    DataTransform --> DictFlattener
    DictFlattener --> JsonSerialization
```

Sources: [verl/utils/tracking.py:24-63]()

### Backend Configuration

The tracking system supports three primary backends that can be used individually or in combination:

| Backend | Purpose | Configuration |
|---------|---------|---------------|
| `wandb` | Weights & Biases integration | Requires `WANDB_API_KEY` environment variable |
| `mlflow` | MLflow experiment tracking | Automatic run management with parameter logging |
| `console` | Local console logging | Uses `LocalLogger` for immediate feedback |

The `Tracking` class constructor accepts a `default_backend` parameter that can be either a string or list of strings to enable multiple backends simultaneously.

Sources: [verl/utils/tracking.py:27-57]()

## Configuration and Logging Setup

Training experiments are configured through YAML configuration files and environment variables. The logging configuration is integrated into the main training configuration system.

### Training Script Configuration

```mermaid
graph LR
    subgraph "Script Configuration"
        ShellScript["run_deepseek_megatron.sh"]
        ConfigArgs["--config-path=./config"]
        ConfigName["--config-name='ppo_megatron_trainer'"]
    end
    
    subgraph "Logging Parameters"
        LoggerBackends["trainer.logger=['console','wandb']"]
        ProjectName["trainer.project_name='verl_megatron_gsm8k_examples'"]
        ExperimentName["trainer.experiment_name='deepseek_llm_7b_function_rm'"]
    end
    
    subgraph "Data Configuration"
        TrainFiles["data.train_files"]
        ValFiles["data.val_files"]
        BatchSizes["data.train_batch_size=1024"]
    end
    
    subgraph "Model Configuration"
        ActorModel["actor_rollout_ref.model.path"]
        CriticModel["critic.model.path"]
        OptimParams["actor_rollout_ref.actor.optim.lr=2e-6"]
    end
    
    ShellScript --> ConfigArgs
    ShellScript --> LoggerBackends
    ShellScript --> ProjectName
    ShellScript --> ExperimentName
    
    LoggerBackends --> TrainFiles
    ProjectName --> ValFiles
    ExperimentName --> BatchSizes
    
    ConfigArgs --> ActorModel
    ConfigName --> CriticModel
    ConfigArgs --> OptimParams
```

Sources: [examples/ppo_trainer/run_deepseek_megatron.sh:25-27]()

### Parameter Serialization

The tracking system includes robust parameter serialization capabilities to handle complex configuration objects:

- **Dataclass Support**: Automatic conversion of dataclass objects using `dataclasses.asdict()`
- **Path Handling**: Conversion of `Path` objects to strings for JSON compatibility
- **Enum Processing**: Extraction of enum values using `.value` attribute
- **List Flattening**: Conversion of lists to dictionaries with indexed keys for MLflow compatibility

Sources: [verl/utils/tracking.py:79-96]()

## Environment Management

The experiment management system integrates with containerized environments to ensure reproducible experimental conditions.

### Docker Environment Setup

```mermaid
graph TB
    subgraph "Base Environment"
        BaseImage["nvcr.io/nvidia/pytorch:24.05-py3"]
        TorchVersion["torch==2.4.0"]
        CudaVersion["cu124"]
    end
    
    subgraph "Core Dependencies"
        Accelerate["accelerate"]
        Hydra["hydra-core"]
        TensorDict["tensordict"]
        Transformers["transformers<=4.46.0"]
    end
    
    subgraph "Distributed Computing"
        VllmEngine["vllm==0.6.3"]
        RayFramework["ray (via vllm)"]
        FlashAttention["flash-attn==2.7.0.post2"]
    end
    
    subgraph "Experiment Tracking"
        WandbPackage["wandb==0.18.7"]
        PySpy["py-spy"]
    end
    
    subgraph "High-Performance Computing"
        Apex["NVIDIA/apex"]
        TransformerEngine["TransformerEngine@v1.7"]
    end
    
    BaseImage --> TorchVersion
    TorchVersion --> CudaVersion
    
    BaseImage --> Accelerate
    BaseImage --> Hydra
    BaseImage --> TensorDict
    BaseImage --> Transformers
    
    CudaVersion --> VllmEngine
    VllmEngine --> RayFramework
    CudaVersion --> FlashAttention
    
    BaseImage --> WandbPackage
    BaseImage --> PySpy
    
    CudaVersion --> Apex
    FlashAttention --> TransformerEngine
```

Sources: [docker/Dockerfile.ngc.vllm:1-44](), [docker/Dockerfile.vemlp.vllm.te:13-42]()

### Environment Variables

Key environment variables for experiment management:

| Variable | Purpose | Usage |
|----------|---------|-------|
| `WANDB_API_KEY` | Weights & Biases authentication | Required for wandb backend |
| `CUDNN_PATH` | CUDA Deep Neural Network library path | Required for TransformerEngine |
| `MAX_JOBS` | Parallel compilation jobs | Controls resource usage during installation |

Sources: [verl/utils/tracking.py:42-44]()

## Logging and Metrics

The experiment tracking system provides standardized logging capabilities across all supported backends.

### Log Data Structure

The `log()` method accepts structured data with the following characteristics:

- **Step-based Logging**: Each log entry is associated with a training step
- **Backend Filtering**: Optional backend parameter to selectively log to specific systems
- **Metric Standardization**: Consistent data format across all backend implementations

### MLflow Integration

The MLflow adapter (`_MlflowLoggingAdapter`) provides specialized functionality for MLflow tracking:

- **Automatic Run Management**: Starts runs with experiment names
- **Parameter Flattening**: Converts nested configurations to flat key-value pairs
- **Metric Logging**: Step-based metric tracking with `mlflow.log_metrics()`

Sources: [verl/utils/tracking.py:65-70]()

### Console Logging

The console backend uses `LocalLogger` from the aggregate logger system to provide immediate feedback during training. This backend is particularly useful for debugging and development scenarios where external tracking systems are not available.

Sources: [verl/utils/tracking.py:54-57]()

## Practical Usage Examples

### Basic Tracking Setup

```python
# Initialize tracking with multiple backends
tracker = Tracking(
    project_name='verl_megatron_gsm8k_examples',
    experiment_name='deepseek_llm_7b_function_rm',
    default_backend=['console', 'wandb'],
    config=training_config
)

# Log training metrics
tracker.log({
    'train_loss': 0.045,
    'learning_rate': 2e-6,
    'kl_divergence': 0.001
}, step=1000)
```

### Configuration-based Logging

Training scripts use Hydra configuration overrides to specify logging parameters:

```bash
trainer.logger=['console','wandb'] \
trainer.project_name='verl_megatron_gsm8k_examples' \
trainer.experiment_name='deepseek_llm_7b_function_rm'
```

This approach allows for flexible experiment configuration without modifying training code.

Sources: [examples/ppo_trainer/run_deepseek_megatron.sh:25-27]()

---

