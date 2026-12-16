<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 9 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/sampling/evaluation_sampling_api.py](sample_factory/algo/sampling/evaluation_sampling_api.py)
- [sample_factory/algo/sampling/stats.py](sample_factory/algo/sampling/stats.py)
- [sample_factory/algo/sampling/sync_sampling_api.py](sample_factory/algo/sampling/sync_sampling_api.py)
- [sample_factory/algo/utils/tensor_utils.py](sample_factory/algo/utils/tensor_utils.py)
- [sample_factory/cfg/arguments.py](sample_factory/cfg/arguments.py)
- [sample_factory/eval.py](sample_factory/eval.py)
- [sf_examples/sampler/use_simplified_sampling_api.py](sf_examples/sampler/use_simplified_sampling_api.py)
- [tests/algo/test_learner.py](tests/algo/test_learner.py)

</details>



This document provides a comprehensive reference for Sample Factory's public APIs. These APIs enable users to integrate Sample Factory's training and evaluation capabilities into custom applications, create custom sampling workflows, and extend the framework's functionality.

For configuration and parameter details, see [Configuration](#7). For environment integration patterns, see [Environment Integration](#5). For advanced training concepts, see [Advanced Topics](#8).

## API Overview

Sample Factory exposes three main categories of APIs that work together to provide flexible access to the framework's capabilities:

```mermaid
graph TB
    subgraph "Core APIs"
        RUNNER["Runner"]
        CONFIG_API["Configuration APIs<br/>parse_sf_args()<br/>parse_full_cfg()"]
        EVAL_FUNC["Evaluation Functions<br/>do_eval()<br/>generate_trajectories()"]
    end
    
    subgraph "Sampling APIs"
        EVAL_API["EvalSamplingAPI<br/>Asynchronous Evaluation"]
        SYNC_API["SyncSamplingAPI<br/>Synchronous Sampling"]
        SAMPLING_LOOP["SamplingLoop<br/>Event-driven Sampling"]
    end
    
    subgraph "Utility APIs"
        TENSOR_UTILS["Tensor Utilities<br/>clone_tensor()<br/>cat_tensors()"]
        STATS_UTILS["Statistics Handlers<br/>timing_msg_handler()<br/>stats_msg_handler()"]
        CONFIG_UTILS["Configuration Utilities<br/>cfg_dict()<br/>verify_cfg()"]
    end
    
    CONFIG_API --> EVAL_FUNC
    CONFIG_API --> EVAL_API
    CONFIG_API --> SYNC_API
    
    EVAL_FUNC --> EVAL_API
    SYNC_API --> SAMPLING_LOOP
    EVAL_API --> SAMPLING_LOOP
    
    SAMPLING_LOOP --> TENSOR_UTILS
    SAMPLING_LOOP --> STATS_UTILS
    EVAL_FUNC --> CONFIG_UTILS
```

Sources: [sample_factory/eval.py](), [sample_factory/cfg/arguments.py](), [sample_factory/algo/sampling/evaluation_sampling_api.py](), [sample_factory/algo/sampling/sync_sampling_api.py](), [sample_factory/algo/utils/tensor_utils.py](), [sample_factory/algo/sampling/stats.py]()

## Core APIs

The core APIs provide the primary entry points for training and evaluation workflows. These APIs handle configuration parsing, model evaluation, and high-level orchestration.

### Configuration APIs

```mermaid
graph LR
    CLI_ARGS["Command Line Arguments"] --> PARSE_SF["parse_sf_args()"]
    PARSE_SF --> PARSER["ArgumentParser"]
    PARSER --> PARSE_FULL["parse_full_cfg()"]
    PARSE_FULL --> CONFIG["Config Object"]
    CONFIG --> VERIFY["verify_cfg()"]
    VERIFY --> VALIDATED_CONFIG["Validated Config"]
    
    CONFIG --> LOAD_CHECKPOINT["load_from_checkpoint()"]
    LOAD_CHECKPOINT --> MERGED_CONFIG["Merged Config"]
```

**Key Functions:**
- `parse_sf_args(argv, evaluation)` - Parse known Sample Factory arguments [sample_factory/cfg/arguments.py:24-52]()
- `parse_full_cfg(parser, argv)` - Parse complete configuration from arguments [sample_factory/cfg/arguments.py:55-63]()
- `verify_cfg(cfg, env_info)` - Validate configuration compatibility [sample_factory/cfg/arguments.py:105-201]()
- `load_from_checkpoint(cfg)` - Load configuration from saved checkpoint [sample_factory/cfg/arguments.py:227-261]()

### Evaluation APIs

```mermaid
graph TB
    DO_EVAL["do_eval(cfg)"] --> SETUP["Environment Setup<br/>obtain_env_info_in_a_separate_process()"]
    SETUP --> GEN_TRAJ["generate_trajectories()"]
    GEN_TRAJ --> EVAL_API["EvalSamplingAPI"]
    EVAL_API --> SAMPLING["Trajectory Sampling"]
    SAMPLING --> STATS["Statistics Collection"]
    STATS --> SAVE["Save Results<br/>_save_eval_results()"]
    STATS --> PRINT["Print Summaries<br/>_print_eval_summaries()"]
```

**Key Functions:**
- `do_eval(cfg)` - Main evaluation entry point [sample_factory/eval.py:113-119]()
- `generate_trajectories(cfg, env_info, sample_env_episodes)` - Generate trajectory data [sample_factory/eval.py:77-110]()

Sources: [sample_factory/eval.py:1-120](), [sample_factory/cfg/arguments.py:24-296]()

## Sampling APIs

The sampling APIs provide fine-grained control over data collection and evaluation processes. These APIs are designed for custom training loops and evaluation scenarios.

### EvalSamplingAPI

The `EvalSamplingAPI` provides asynchronous evaluation capabilities with full control over the sampling process:

```mermaid
graph TB
    INIT["EvalSamplingAPI.__init__()"] --> SETUP_BUFFERS["BufferMgr Setup"]
    SETUP_BUFFERS --> SETUP_PARAM["ParameterServer Setup"]
    SETUP_PARAM --> SETUP_LEARNERS["Learner Initialization"]
    SETUP_LEARNERS --> SAMPLING_LOOP["SamplingLoop Creation"]
    
    START["start()"] --> MODEL_INIT["Model Initialization"]
    MODEL_INIT --> ASYNC_SAMPLING["Asynchronous Sampling"]
    
    ASYNC_SAMPLING --> NEW_TRAJ["_on_new_trajectories()"]
    NEW_TRAJ --> STATS_UPDATE["Statistics Update"]
    
    STOP["stop()"] --> JOIN_THREAD["Thread Cleanup"]
```

**Key Methods:**
- `init()` - Initialize sampling components [sample_factory/algo/sampling/evaluation_sampling_api.py:255-283]()
- `start(init_model_data)` - Begin sampling process [sample_factory/algo/sampling/evaluation_sampling_api.py:300-303]()
- `stop()` - Stop sampling and cleanup [sample_factory/algo/sampling/evaluation_sampling_api.py:312-315]()

**Properties:**
- `eval_stats` - Access to collected statistics [sample_factory/algo/sampling/evaluation_sampling_api.py:285-288]()
- `eval_episodes` - Episode count per policy [sample_factory/algo/sampling/evaluation_sampling_api.py:291-292]()
- `total_samples` - Total samples collected [sample_factory/algo/sampling/evaluation_sampling_api.py:253]()

### SyncSamplingAPI

The `SyncSamplingAPI` provides synchronous trajectory collection for simple use cases:

```mermaid
graph LR
    INIT_SYNC["SyncSamplingAPI.__init__()"] --> SAMPLING_LOOP_SYNC["SamplingLoop"]
    SAMPLING_LOOP_SYNC --> THREAD_START["Thread Start"]
    
    START_SYNC["start()"] --> GET_TRAJ["get_trajectories_sync()"]
    GET_TRAJ --> TRAJ_QUEUE["Trajectory Queue"]
    TRAJ_QUEUE --> PROCESS["Process Trajectory"]
    PROCESS --> GET_TRAJ
    
    GET_TRAJ --> STOP_SYNC["stop()"]
```

**Key Methods:**
- `get_trajectories_sync()` - Synchronously retrieve trajectories [sample_factory/algo/sampling/sync_sampling_api.py:51-60]()
- `start(init_model_data)` - Start sampling [sample_factory/algo/sampling/sync_sampling_api.py:33-34]()
- `stop()` - Stop and join sampling thread [sample_factory/algo/sampling/sync_sampling_api.py:62-65]()

### SamplingLoop

The `SamplingLoop` is the core event-driven sampling engine used by both evaluation APIs:

**Key Components:**
- Event-driven architecture using signal-slot pattern [sample_factory/algo/sampling/evaluation_sampling_api.py:36-38]()
- Message handling system for stats and timing [sample_factory/algo/sampling/evaluation_sampling_api.py:69-78]()
- Trajectory callback system [sample_factory/algo/sampling/evaluation_sampling_api.py:188-200]()

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:1-316](), [sample_factory/algo/sampling/sync_sampling_api.py:1-66]()

## Utility APIs

The utility APIs provide supporting functionality for tensor operations, statistics handling, and configuration management.

### Tensor Utilities

```mermaid
graph TB
    INPUT_TENSOR["Tensor | np.ndarray"] --> CLONE["clone_tensor()"]
    INPUT_TENSOR --> UNSQUEEZE["unsqueeze_tensor()"]
    INPUT_TENSOR --> ENSURE_TORCH["ensure_torch_tensor()"]
    INPUT_TENSOR --> ENSURE_NUMPY["ensure_numpy_array()"]
    
    TENSOR_LIST["List[Tensor | np.ndarray]"] --> CAT["cat_tensors()"]
    
    DICT_LISTS["Dict[Any, List | Tensor]"] --> DICT_CAT["dict_of_lists_cat()"]
```

**Key Functions:**
- `clone_tensor(t)` - Clone tensors or numpy arrays [sample_factory/algo/utils/tensor_utils.py:10-14]()
- `cat_tensors(lt)` - Concatenate list of tensors [sample_factory/algo/utils/tensor_utils.py:24-28]()
- `ensure_torch_tensor(t)` - Convert to PyTorch tensor [sample_factory/algo/utils/tensor_utils.py:36-40]()
- `ensure_numpy_array(t)` - Convert to numpy array [sample_factory/algo/utils/tensor_utils.py:43-47]()

### Statistics Handlers

The statistics system uses a message-passing pattern for collecting training and evaluation metrics:

| Handler Function | Purpose | Message Key |
|-----------------|---------|-------------|
| `timing_msg_handler` | Process timing statistics | `"timing"` |
| `stats_msg_handler` | Process general statistics | `"stats"` |
| `samples_stats_handler` | Track sample collection | `SAMPLES_COLLECTED` |

**Usage Pattern:**
```python
# Handlers expect objects with specific attributes
# timing_msg_handler requires: obj.avg_stats (dict)
# stats_msg_handler requires: obj.stats (dict)
# samples_stats_handler requires: obj.samples_collected (list)
```

### Configuration Utilities

**Key Functions:**
- `cfg_dict(cfg)` - Convert config to AttrDict [sample_factory/cfg/arguments.py:204-208]()
- `cfg_str(cfg)` - Convert config to string representation [sample_factory/cfg/arguments.py:211-216]()
- `default_cfg(algo, env, experiment)` - Create default configuration [sample_factory/cfg/arguments.py:219-224]()

Sources: [sample_factory/algo/utils/tensor_utils.py:1-48](), [sample_factory/algo/sampling/stats.py:1-32](), [sample_factory/cfg/arguments.py:204-296]()

---

