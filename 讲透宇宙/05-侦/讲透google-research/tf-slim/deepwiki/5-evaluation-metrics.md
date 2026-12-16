<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tf-slim · page 5 Evaluation & Metrics · fetched 2026-11-24 -->

# Evaluation & Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_slim/__init__.py](tf_slim/__init__.py)
- [tf_slim/data/parallel_reader.py](tf_slim/data/parallel_reader.py)
- [tf_slim/data/parallel_reader_test.py](tf_slim/data/parallel_reader_test.py)
- [tf_slim/evaluation.py](tf_slim/evaluation.py)
- [tf_slim/evaluation_test.py](tf_slim/evaluation_test.py)
- [tf_slim/summaries_test.py](tf_slim/summaries_test.py)
- [tf_slim/training/__init__.py](tf_slim/training/__init__.py)

</details>



This document covers tf-slim's evaluation and metrics system, which provides tools for evaluating trained models and computing performance metrics. The evaluation system supports both single-shot evaluation of specific checkpoints and continuous evaluation loops that monitor checkpoint directories for new models.

For specific evaluation functions and checkpoint management, see [Model Evaluation](#5.1). For detailed information about metric computation and streaming metrics, see [Streaming Metrics](#5.2).

## System Overview

The tf-slim evaluation system provides a high-level interface for model evaluation built on top of TensorFlow's lower-level evaluation primitives. The system is designed to work seamlessly with tf-slim's training pipeline and supports both automated continuous evaluation and manual one-time evaluation scenarios.

```mermaid
graph TB
    subgraph "User Interface Layer"
        EO["evaluate_once()"]
        EL["evaluation_loop()"]
    end
    
    subgraph "Evaluation Control"
        CI["checkpoints_iterator()"]
        WFC["wait_for_new_checkpoint()"]
        GCES["get_or_create_eval_step()"]
    end
    
    subgraph "Session Hooks"
        SANH["StopAfterNEvalsHook"]
        SAH["SummaryAtEndHook"]
    end
    
    subgraph "Backend Implementation"
        TEO["training.evaluation.evaluate_once()"]
        TER["training.evaluation.evaluate_repeatedly()"]
    end
    
    subgraph "External Dependencies"
        MS["tf.summary.merge_all()"]
        CKPT["Model Checkpoints"]
        LOGDIR["Log Directory"]
    end
    
    EO --> TEO
    EL --> TER
    EO --> SANH
    EL --> SANH
    EO --> SAH
    EL --> SAH
    
    EL --> CI
    CI --> WFC
    
    TEO --> MS
    TER --> MS
    
    TEO --> CKPT
    TER --> CKPT
    SAH --> LOGDIR
    
    style EO fill:#f9f9f9
    style EL fill:#f9f9f9
    style CKPT fill:#e8f5e8
    style LOGDIR fill:#e8f5e8
```

Sources: [tf_slim/evaluation.py:139-147](), [tf_slim/evaluation.py:160-235](), [tf_slim/evaluation.py:237-335]()

## Core Evaluation Functions

The evaluation module provides two primary functions for model evaluation, each serving different use cases:

| Function | Purpose | Use Case |
|----------|---------|----------|
| `evaluate_once` | Single evaluation of a specific checkpoint | Manual evaluation, debugging, final model assessment |
| `evaluation_loop` | Continuous monitoring of checkpoint directory | Automated evaluation during training, model monitoring |

### Function Signatures and Parameters

The evaluation functions accept a comprehensive set of parameters for flexible evaluation scenarios:

```mermaid
graph TB
    subgraph "evaluate_once Parameters"
        EO_CP["checkpoint_path"]
        EO_LD["logdir"] 
        EO_NE["num_evals"]
        EO_EO["eval_op"]
        EO_FO["final_op"]
        EO_SO["summary_op"]
    end
    
    subgraph "evaluation_loop Parameters"
        EL_CD["checkpoint_dir"]
        EL_LD["logdir"]
        EL_EIS["eval_interval_secs"]
        EL_MNE["max_number_of_evaluations"]
        EL_TO["timeout"]
        EL_TF["timeout_fn"]
    end
    
    subgraph "Common Parameters"
        CM_IO["initial_op"]
        CM_EO["eval_op"]
        CM_FO["final_op"]
        CM_SO["summary_op"]
        CM_VTR["variables_to_restore"]
        CM_SC["session_config"]
        CM_H["hooks"]
    end
    
    EO_CP --> CM_EO
    EO_LD --> CM_SO
    EO_NE --> CM_H
    EO_EO --> CM_EO
    EO_FO --> CM_FO
    EO_SO --> CM_SO
    
    EL_CD --> CM_EO
    EL_LD --> CM_SO
    EL_EIS --> CM_H
    EL_MNE --> CM_H
    EL_TO --> CM_H
    EL_TF --> CM_H
    
    style CM_EO fill:#f0f8ff
    style CM_SO fill:#f0f8ff
    style CM_H fill:#f0f8ff
```

Sources: [tf_slim/evaluation.py:160-174](), [tf_slim/evaluation.py:237-256]()

## Session Hooks System

The evaluation system uses TensorFlow's `SessionRunHook` mechanism to provide modular evaluation control. tf-slim provides several built-in hooks and supports custom hook integration:

| Hook Class | Purpose | Key Parameters |
|------------|---------|----------------|
| `StopAfterNEvalsHook` | Controls evaluation duration | `num_evals` |
| `SummaryAtEndHook` | Writes summaries after evaluation | `log_dir`, `summary_op`, `feed_dict` |

### Hook Integration Pattern

```mermaid
flowchart TD
    START["Evaluation Function Called"]
    SETUP["Setup Built-in Hooks"]
    CUSTOM["Add Custom Hooks"]
    SCAFFOLD["Create Scaffold"]
    BACKEND["Call Backend Evaluation"]
    
    SETUP --> SANH["StopAfterNEvalsHook(num_evals)"]
    SETUP --> SAH_COND{"summary_op is not None?"}
    SAH_COND -->|Yes| SAH["SummaryAtEndHook(log_dir, summary_op)"]
    SAH_COND -->|No| CUSTOM
    SAH --> CUSTOM
    SANH --> CUSTOM
    
    CUSTOM --> EXTEND["all_hooks.extend(hooks)"]
    EXTEND --> SCAFFOLD
    SCAFFOLD --> BACKEND
    
    START --> SETUP
    BACKEND --> END["Return Evaluation Results"]
    
    style SANH fill:#fff2e6
    style SAH fill:#fff2e6
    style EXTEND fill:#e6f7ff
```

Sources: [tf_slim/evaluation.py:207-218](), [tf_slim/evaluation.py:299-312](), [tf_slim/evaluation_test.py:122-143]()

## Checkpoint Management

The evaluation system provides utilities for working with model checkpoints, supporting both single checkpoint evaluation and continuous monitoring scenarios:

### Checkpoint Iteration Functions

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `checkpoints_iterator` | Iterator | Yields checkpoint paths as they become available |
| `wait_for_new_checkpoint` | String or None | Blocks until new checkpoint appears or timeout |
| `get_or_create_eval_step` | Variable | Manages evaluation step counter |

The checkpoint management system handles timeout scenarios and provides configurable waiting behavior for production evaluation pipelines.

Sources: [tf_slim/evaluation.py:142-147](), [tf_slim/evaluation.py:153-155](), [tf_slim/evaluation_test.py:177-186]()

## Summary Integration

The evaluation system automatically integrates with TensorFlow's summary system for logging and monitoring. By default, it uses `tf.summary.merge_all()` to collect all available summaries, but supports custom summary operations:

```mermaid
graph LR
    EVAL_FN["Evaluation Function"]
    SUMMARY_CHECK{"summary_op parameter"}
    DEFAULT["tf.summary.merge_all()"]
    CUSTOM["Custom summary_op"]
    HOOK["SummaryAtEndHook"]
    LOGDIR["Log Directory"]
    
    EVAL_FN --> SUMMARY_CHECK
    SUMMARY_CHECK -->|"_USE_DEFAULT"| DEFAULT
    SUMMARY_CHECK -->|"Provided"| CUSTOM
    SUMMARY_CHECK -->|"None"| NO_SUMMARY["No Summary Hook"]
    
    DEFAULT --> HOOK
    CUSTOM --> HOOK
    HOOK --> LOGDIR
    
    style DEFAULT fill:#e6f7ff
    style CUSTOM fill:#e6f7ff
    style LOGDIR fill:#e8f5e8
```

Sources: [tf_slim/evaluation.py:204-205](), [tf_slim/evaluation.py:296-297](), [tf_slim/evaluation.py:211-216]()

## Example Usage Patterns

The evaluation module supports multiple common evaluation patterns through its comprehensive parameter set and hook system:

### Basic Evaluation Workflow

1. **Setup Phase**: Define evaluation operations, metrics, and summary operations
2. **Checkpoint Loading**: Specify checkpoint path or directory for monitoring
3. **Hook Configuration**: Configure built-in hooks and add any custom hooks
4. **Execution**: Run evaluation through `evaluate_once` or `evaluation_loop`
5. **Results Processing**: Handle returned values and summary outputs

### Integration with Metrics

The evaluation system is designed to work seamlessly with tf-slim's metrics system. Typical usage involves creating streaming metrics with update operations that serve as the `eval_op` parameter, and value operations that serve as the `final_op` parameter.

Sources: [tf_slim/evaluation.py:26-98](), [tf_slim/evaluation_test.py:145-153](), [tf_slim/evaluation_test.py:271-277]()

---

