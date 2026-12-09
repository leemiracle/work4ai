<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 9 Utilities and Infrastructure · fetched 2026-11-28 -->

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [docs/source/api_ref_utilities.rst](docs/source/api_ref_utilities.rst)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py](torchtune/modules/low_precision/_register_nf4_dispatch_ops.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)
- [torchtune/utils/__init__.py](torchtune/utils/__init__.py)

</details>



This page documents the supporting utilities and infrastructure components in torchtune that enable training workflows. These utilities provide foundational services including device management, logging, precision handling, seed management, and version checking.

**Scope**: This page covers core utility functions and helper modules. For specific subsystems, see:
- Metric logging systems: [Metric Logging](#9.1)
- Device and precision management: [Device and Precision Management](#9.2)
- Distributed training utilities: [Parallelism Strategies](#5.1)
- Memory optimization utilities: [Memory Optimizations](#5.2)
- Checkpointing infrastructure: [Checkpointing System](#6)

---

## Overview of Utility Modules

torchtune organizes utilities across two main modules:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `torchtune.utils` | Core utilities for device, logging, versioning | Device management, logger factory, version checking |
| `torchtune.training` | Training-specific utilities | Precision, seed, profiling, pooling helpers |

**Architecture**: Utility modules provide stateless helper functions and factory methods. They are designed to be imported directly by recipes and other components without creating circular dependencies.

### Natural Language to Code Entity Space: Utility Organization

```mermaid
graph TB
    subgraph "torchtune.utils"
        DEVICE["_device.py<br/>get_device, batch_to_device<br/>get_world_size_and_rank"]
        LOGGING["_logging.py<br/>get_logger, log_rank_zero<br/>deprecated"]
        VERSION["_version.py<br/>torch_version_ge"]
    end
    
    subgraph "torchtune.training"
        PRECISION["precision.py<br/>get_dtype, set_default_dtype<br/>validate_expected_param_dtype"]
        SEED["seed.py<br/>set_seed"]
        POOLING["pooling.py<br/>get_unmasked_sequence_lengths"]
        PROFILER["_profiler.py<br/>setup_torch_profiler"]
        MODEL_UTIL["_model_util.py<br/>disable_dropout"]
    end
    
    subgraph "Child Pages (Detailed Coverage)"
        METRIC_LOG["Metric Logging<br/>Page 9.1"]
        DEVICE_PREC["Device & Precision<br/>Page 9.2"]
    end
    
    RECIPES["Recipes"] --> DEVICE
    RECIPES --> LOGGING
    RECIPES --> PRECISION
    RECIPES --> SEED
    
    DEVICE -.Detail in.-> DEVICE_PREC
    PRECISION -.Detail in.-> DEVICE_PREC
    LOGGING -.Detail in.-> METRIC_LOG
```

Sources: [torchtune/utils/__init__.py:7-31](), [torchtune/training/__init__.py:6-154]()

---

## Logging Infrastructure

torchtune provides a comprehensive logging system with utilities for creating loggers, rank-aware logging, and deprecation warnings.

### Logger Factory

The `get_logger()` function creates Python loggers with consistent formatting:

```mermaid
graph LR
    FACTORY["get_logger(name)"]
    CONFIG["Logger Configuration<br/>- Format: timestamp + level<br/>- Handler: StreamHandler<br/>- Level: INFO/DEBUG"]
    LOGGER["Python Logger<br/>ready to use"]
    
    FACTORY --> CONFIG
    CONFIG --> LOGGER
```

**Key Functions**:
- `get_logger(name, level="INFO")` - Creates a configured logger instance [torchtune/utils/_logging.py:15]()
- `log_rank_zero(logger, msg, level)` - Logs only on rank 0 in distributed training [torchtune/utils/_logging.py:15]()
- `log_once(logger, msg, level)` - Logs a message only once per process [torchtune/utils/_logging.py:15]()
- `deprecated(msg)` - Decorator to mark functions/classes as deprecated [torchtune/utils/_logging.py:15]()

**Usage Pattern**: Recipes typically create module-level loggers:
```python
from torchtune.utils import get_logger
_log = get_logger(__name__)
```

Sources: [torchtune/utils/__init__.py:15](), [torchtune/training/_distributed.py:47]()

---

## Version Checking Utilities

torchtune includes version comparison utilities to handle PyTorch version-specific features.

### torch_version_ge

```mermaid
graph TB
    INPUT["torch_version_ge(version_str)"]
    CHECK{"Parse & Compare<br/>Current vs Target"}
    RESULT_TRUE["Returns True<br/>Feature available"]
    RESULT_FALSE["Returns False<br/>Feature unavailable"]
    
    INPUT --> CHECK
    CHECK -->|">="| RESULT_TRUE
    CHECK -->|"<"| RESULT_FALSE
```

**Purpose**: Enables conditional logic based on PyTorch version for API compatibility.

**Example**: The distributed state dict API check in `_distributed.py`:
```python
_DISTRIBUTED_STATE_DICT_API_IS_AVAILABLE = (
    "dev" not in torch_version and torch_version_ge("2.6.0")
) or ("dev" in torch_version and torch_version.split("dev")[1] >= "20241220")
```

This pattern allows graceful degradation when newer PyTorch features are unavailable.

Sources: [torchtune/training/_distributed.py:50-55](), [torchtune/utils/__init__.py:17]()

---

## Seed Management

Deterministic training requires consistent random seed initialization across all random number generators.

### set_seed Function

The `set_seed()` utility initializes seeds for:
- Python's `random` module
- NumPy random state
- PyTorch CPU random state
- PyTorch CUDA random state (all devices)

```mermaid
graph TD
    SET_SEED["set_seed(seed)"]
    PYTHON["random.seed(seed)"]
    NUMPY["np.random.seed(seed)"]
    TORCH_CPU["torch.manual_seed(seed)"]
    TORCH_CUDA["torch.cuda.manual_seed_all(seed)"]
    
    SET_SEED --> PYTHON
    SET_SEED --> NUMPY
    SET_SEED --> TORCH_CPU
    SET_SEED --> TORCH_CUDA
```

**Usage in Recipes**: Called during setup to ensure reproducibility:
```python
from torchtune.training import set_seed
set_seed(seed=cfg.seed)
```

Sources: [torchtune/training/__init__.py:82](), [torchtune/training/seed.py:1-25]()

---

## Profiling Infrastructure

torchtune provides utilities for PyTorch profiler integration to analyze performance bottlenecks.

### setup_torch_profiler

```mermaid
graph TB
    CONFIG["Profiler Config<br/>- activities<br/>- schedule<br/>- output_dir"]
    SETUP["setup_torch_profiler(cfg)"]
    PROFILER["torch.profiler.profile<br/>Context Manager"]
    DUMMY["DummyProfiler<br/>No-op Context"]
    
    CONFIG --> SETUP
    SETUP -->|Enabled| PROFILER
    SETUP -->|Disabled| DUMMY
```

**Default Settings**:
- `DEFAULT_PROFILER_ACTIVITIES` - CPU and CUDA activities [torchtune/training/_profiler.py:35]()
- `DEFAULT_SCHEDULE` - Wait=5, warmup=5, active=2, repeat=1 [torchtune/training/_profiler.py:36]()
- `DEFAULT_TRACE_OPTS` - Chrome trace export options [torchtune/training/_profiler.py:37]()
- `DEFAULT_PROFILE_DIR` - "./profiling_outputs" [torchtune/training/_profiler.py:34]()

**Profiler Key**: Config key `PROFILER_KEY = "_profiler"` identifies profiler config sections [torchtune/training/_profiler.py:39]().

Sources: [torchtune/training/__init__.py:33-41](), [torchtune/training/_profiler.py:1-150]()

---

## Helper Utilities

### Pooling Utilities

**get_unmasked_sequence_lengths**: Computes actual sequence lengths by counting non-padding tokens. Used for pooling operations in classification tasks.

```mermaid
graph LR
    INPUT["Input IDs<br/>+ Padding Mask"]
    COUNT["Count<br/>Non-masked Tokens"]
    OUTPUT["Sequence Lengths<br/>Per Sample"]
    
    INPUT --> COUNT
    COUNT --> OUTPUT
```

Sources: [torchtune/training/pooling.py:1-20](), [torchtune/training/__init__.py:75]()

### Model Utilities

**disable_dropout**: Disables all dropout layers in a model. Useful for evaluation or when dropout is controlled separately.

```mermaid
graph TB
    MODEL["Model<br/>with Dropout Layers"]
    TRAVERSE["Traverse Modules"]
    DISABLE["Set p=0 for<br/>nn.Dropout modules"]
    RESULT["Model with<br/>Disabled Dropout"]
    
    MODEL --> TRAVERSE
    TRAVERSE --> DISABLE
    DISABLE --> RESULT
```

Sources: [torchtune/training/_model_util.py:1-20](), [torchtune/training/__init__.py:32]()

---

## Gradient Scaling Utilities

For mixed precision training without autocast, manual gradient scaling may be required.

### Gradient Scaling Functions

```mermaid
graph LR
    GRADS["Gradients<br/>model.parameters()"]
    SCALE_["scale_grads_()<br/>In-place scaling"]
    SCALE["scale_grads()<br/>Returns scaled grads"]
    OUTPUT["Scaled Gradients"]
    
    GRADS --> SCALE_
    GRADS --> SCALE
    SCALE_ --> OUTPUT
    SCALE --> OUTPUT
```

**Functions**:
- `scale_grads_(grads, scale_factor)` - In-place gradient scaling [torchtune/training/_grad_scaler.py:31]()
- `scale_grads(grads, scale_factor)` - Returns new scaled gradients [torchtune/training/_grad_scaler.py:31]()

Sources: [torchtune/training/_grad_scaler.py:1-40](), [torchtune/training/__init__.py:31]()

---

## Distributed Utilities (Core Functions)

While detailed distributed training is covered in [Parallelism Strategies](#5.1), core helper functions are managed here.

### World Size and Rank

```mermaid
graph TB
    CHECK{"torch.distributed<br/>initialized?"}
    DIST["dist.get_world_size()<br/>dist.get_rank()"]
    SINGLE["world_size=1<br/>rank=0"]
    RESULT["(world_size, rank)"]
    
    CHECK -->|Yes| DIST
    CHECK -->|No| SINGLE
    DIST --> RESULT
    SINGLE --> RESULT
```

**Function**: `get_world_size_and_rank()` returns `(world_size, rank)` tuple, handling both distributed and single-device cases [torchtune/training/_distributed.py:306-317]().

Sources: [torchtune/training/_distributed.py:306-317](), [torchtune/utils/__init__.py:13]()

### is_distributed

Checks if environment is configured for distributed training by verifying `MASTER_PORT`, `MASTER_ADDR`, `WORLD_SIZE`, and `RANK` environment variables [torchtune/training/_distributed.py:184-205]().

Sources: [torchtune/training/_distributed.py:184-205]()

---

## Tensor Management

### Natural Language to Code Entity Space: Infrastructure Operations

| Operation | Code Entity | Description |
|-----------|-------------|-------------|
| Broadcast | `_broadcast_tensor` | Broadcasts tensors across ranks, handling device-specific backends (NCCL, XCCL, HCCL) [torchtune/training/_distributed.py:207-231]() |
| Threading | `set_torch_num_threads` | Optimizes CPU thread usage by setting `torch.set_num_threads` based on `os.cpu_count()` and GPU count [torchtune/training/_distributed.py:286-300]() |
| Backend | `get_distributed_backend` | Detects hardware and returns `nccl`, `gloo`, `xccl`, or `hccl` [torchtune/training/_distributed.py:233-260]() |
| Memory Stats | `VALID_BACKENDS_FOR_MEMORY_STATS` | Defines backends (`cuda`, `xpu`, `npu`, `hpu`) supporting memory profiling [torchtune/training/_distributed.py:58]() |

### NF4 Tensor Dispatch

For QLoRA and low-precision operations, torchtune implements custom dispatch logic for `NF4Tensor`.

**clone**: Implemented via `to_nf4(args[0][0].get_original_weight())` to handle cloning of quantized weights [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py:11-20]().

Sources: [torchtune/training/_distributed.py:207-300](), [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py:11-20]()

---

## Integration with Recipes

Utilities are designed for seamless integration into recipe workflows:

```mermaid
sequenceDiagram
    participant Recipe
    participant Utils as "torchtune.utils"
    participant Training as "torchtune.training"
    
    Recipe->>Utils: get_logger(__name__)
    Recipe->>Utils: get_device(device_type)
    Recipe->>Training: set_seed(cfg.seed)
    Recipe->>Training: set_default_dtype(dtype)
    Recipe->>Utils: get_world_size_and_rank()
    
    Note over Recipe,Training: Setup Phase Complete
    
    loop Training Loop
        Recipe->>Utils: batch_to_device(batch, device)
        Recipe->>Utils: log_rank_zero(logger, msg)
    end
```

**Pattern**: Utilities are imported and called during recipe setup and used throughout training loops. They provide foundational services without introducing complex state management.

Sources: [torchtune/training/__init__.py:1-155](), [torchtune/utils/__init__.py:1-32]()

---

