<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 8 Advanced Topics · fetched 2026-11-13 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [openrl/supports/opengpu/gpu_info.py](openrl/supports/opengpu/gpu_info.py)
- [openrl/supports/opengpu/manager.py](openrl/supports/opengpu/manager.py)
- [openrl/utils/logger.py](openrl/utils/logger.py)
- [tests/test_supports/test_opendata/test_opendata.py](tests/test_supports/test_opendata/test_opendata.py)
- [tests/test_supports/test_opengpu/test_gpuinfo.py](tests/test_supports/test_opengpu/test_gpuinfo.py)
- [tests/test_supports/test_opengpu/test_manager.py](tests/test_supports/test_opengpu/test_manager.py)

</details>



## Purpose and Scope

This document covers advanced features and optimization techniques in the OpenRL framework, focusing on GPU resource management and logging/visualization tools. These components are crucial for efficient training of reinforcement learning models, especially in large-scale or distributed environments.

For basic usage and core features, see [Overview](#1). For environment and agent configurations, refer to [Environment System](#2) and [Agents and Algorithms](#3) respectively.

## 8.1 GPU Management

OpenRL provides a flexible GPU management system that allows efficient allocation and utilization of GPU resources during training. This system automatically detects available GPUs, monitors their usage, and assigns them to different components based on configuration.

### 8.1.1 GPU Detection and Information

OpenRL uses the `GPUInfo` class to collect and represent information about available GPUs:

```mermaid
flowchart TD
    U["User Code"] --> A["LocalGPUManager"]
    A --> B["get_local_GPU_info()"]
    B --> C["Detect available GPUs"]
    C -->|"For each GPU"| D["GPUInfo"]
    D --> E["GPU ID"]
    D --> F["Memory Total"]
    D --> G["Memory Used"]
    D --> H["Memory Free"]
    D --> I["Product Name"]
    J["os.environ['CUDA_VISIBLE_DEVICES']"] -.->|"Optional filter"| C
    K["Sort GPUs by<br>available memory"] --> L["Return GPU List"]
```

The system detects available GPUs using the `gpustat` tool, collects information about each device, and sorts them by available memory to prioritize GPUs with more resources.

Sources: [openrl/supports/opengpu/gpu_info.py:30-63](), [openrl/supports/opengpu/gpu_info.py:66-137]()

### 8.1.2 GPU Allocation Strategies

OpenRL supports different strategies for allocating GPUs to learners and workers:

```mermaid
flowchart TD
    A["LocalGPUManager"] --> B{gpu_usage_type}
    B -->|"auto"| C["Distribute GPUs<br>across learners/workers"]
    B -->|"single"| D["Assign all to first GPU"]
    C --> E["get_learner_gpu(learner_id)"]
    D --> E
    C --> F["get_worker_gpu(worker_id)"]
    D --> F
    G["disable_cuda=True"] -.->|"Override"| H["Return None<br>(Use CPU)"]
    E --> I["Return GPU ID"]
    F --> I
    E -.->|"If no GPU"| H
    F -.->|"If no GPU"| H
```

The `LocalGPUManager` provides methods to obtain GPU assignments for learners and workers based on the configured strategy:

- **auto**: Distributes GPUs across learners and workers for parallel processing
- **single**: Assigns all components to the first available GPU

Sources: [openrl/supports/opengpu/manager.py:110-192]()

### 8.1.3 Configuration Example

To configure GPU usage in OpenRL, you can set the following parameters in your training configuration:

```python
parser.add_argument("--disable_cuda", action="store_true", help="Disable CUDA")
parser.add_argument(
    "--gpu_usage_type", 
    type=str, 
    default="auto",
    choices=["auto", "single"], 
    help="GPU usage strategy"
)
parser.add_argument("--learner_num", type=int, default=1, help="Number of learners")
```

When `disable_cuda` is set to True, the system will fall back to CPU-only computation regardless of GPU availability.

Sources: [openrl/supports/opengpu/manager.py:111-134]()

## 8.2 Logging and Visualization

OpenRL provides a comprehensive logging system that supports multiple backends for tracking experiment progress, visualizing results, and debugging.

### 8.2.1 Logger Architecture

The `Logger` class integrates with different logging backends and provides a unified interface for logging training information:

```mermaid
flowchart TD
    A["Agent Training"] --> B["Logger"]
    B --> C["_init()"]
    C --> D["Setup log directories"]
    C --> E{Backend Selection}
    E -->|"use_wandb=True"| F["wandb.init()"]
    E -->|"use_tensorboard=True"| G["SummaryWriter()"]
    B --> H["log_info(infos, step)"]
    H --> I["Format metrics"]
    I -->|"If enabled"| J["wandb.log()"]
    I -->|"If enabled"| K["writter.add_scalars()"]
    I -->|"If log_to_terminal"| L["logging.info()"]
    B --> M["log_learner_info(learner_id, infos, step)"]
```

The logger is initialized with the experiment configuration and provides methods to log metrics and information during training.

Sources: [openrl/utils/logger.py:31-65](), [openrl/utils/logger.py:66-156]()

### 8.2.2 Logging Backends

OpenRL supports the following logging backends:

| Backend | Description | Configuration Parameter |
|---------|-------------|-------------------------|
| File Logging | Writes logs to a text file | Enabled by default when `log_path` is provided |
| Terminal Output | Displays logs in the console | Controlled by `log_to_terminal` |
| Weights & Biases | Integrates with wandb for experiment tracking | `use_wandb=True` |
| TensorBoard | Integrates with TensorBoard for visualization | `use_tensorboard=True` |

Each backend can be configured independently, allowing for flexible logging setups.

Sources: [openrl/utils/logger.py:46-47](), [openrl/utils/logger.py:66-156]()

### 8.2.3 Logging Methods

The logger provides several methods for logging different types of information:

```mermaid
flowchart TD
    A["Logger"] --> B["info(msg)"]
    A --> C["log_info(infos, step)"]
    A --> D["log_learner_info(learner_id, infos, step)"]
    C --> E["General metrics"]
    D --> F["Learner-specific metrics"]
    E --> G["Format: key: value"]
    F --> H["Format: Learner_{id}/key: value"]
```

- `info(msg)`: Logs a simple message
- `log_info(infos, step)`: Logs a dictionary of metrics with a step counter
- `log_learner_info(learner_id, infos, step)`: Logs metrics specific to a learner

Sources: [openrl/utils/logger.py:163-207]()

### 8.2.4 Configuration Example

To configure logging in OpenRL, you can initialize the `Logger` with parameters like:

```python
logger = Logger(
    cfg=config,
    project_name="openrl",
    scenario_name="cartpole",
    wandb_entity="your_entity",
    exp_name="experiment_1",
    log_path="./logs",
    use_wandb=True,
    use_tensorboard=False,
    log_level=logging.INFO,
    log_to_terminal=True
)
```

This creates a logger that outputs to both terminal and Weights & Biases, with an INFO log level.

Sources: [openrl/utils/logger.py:32-44]()

## 8.3 Advanced Data Handling

OpenRL includes a data handling system (`opendata`) that provides utilities for loading and managing datasets for training and evaluation.

### 8.3.1 Data Path Management

The `data_abs_path` function handles different data source prefixes:

```python
# Local path
data_path = data_abs_path("./data")

# Server data path with custom fallback
data_path = data_abs_path("data_server://dataset", fallback_dir="/tmp")
```

This allows for flexible data source configuration across different environments.

Sources: [openrl/supports/opendata/utils/opendata_utils.py]() (referenced in [tests/test_supports/test_opendata/test_opendata.py:29-42]())

### 8.3.2 Dataset Loading

The `load_dataset` function provides a standardized interface for loading datasets:

```python
# Load training data
train_data = load_dataset("path/to/dataset", "train")

# Load validation data
val_data = load_dataset("path/to/dataset", "validation")
```

Sources: [openrl/supports/opendata/utils/opendata_utils.py]() (referenced in [tests/test_supports/test_opendata/test_opendata.py:45-58]())

## 8.4 Runtime Optimization Tips

### 8.4.1 GPU Memory Management

When training large models, consider the following optimization strategies:

1. Use the `auto` GPU usage type for multi-GPU systems to distribute the workload
2. Monitor GPU memory usage with the `log_info` method to detect memory leaks
3. For very large models, consider gradient accumulation to reduce memory requirements

### 8.4.2 Distributed Training

For large-scale experiments, OpenRL supports distributed training with multiple workers:

1. Configure the `learner_num` parameter based on available GPU resources
2. Use asynchronous environment vectorization for improved throughput
3. Monitor learner-specific metrics using `log_learner_info`

## Summary

This page covered the advanced features of OpenRL that are essential for optimizing performance and monitoring training:

1. **GPU Management**: Efficient detection and allocation of GPU resources for training
2. **Logging and Visualization**: Comprehensive logging system with multiple backend support
3. **Data Handling**: Utilities for managing and loading datasets
4. **Optimization Tips**: Strategies for improving training performance

For details on implementing custom components or extending these systems, see [Development and Testing](#9).

---

