<!-- source: DeepWiki mcp.deepwiki.com · repo Agent-RL/ReCall · page 8 Utilities and Logging · fetched 2026-12-07 -->

# Utilities and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/utils/logger/__init__.py](src/verl/utils/logger/__init__.py)
- [src/verl/utils/logger/aggregate_logger.py](src/verl/utils/logger/aggregate_logger.py)

</details>



This document covers the utility modules and logging infrastructure within the ReCall system. The logging framework is designed to support distributed training environments where multiple processes need to aggregate and report metrics, with integration for external tracking services like Weights & Biases (WandB).

For information about the broader training framework that utilizes this logging infrastructure, see [Training Framework](#4). For details about the evaluation system that generates metrics logged by these utilities, see [Evaluation System](#6).

## Core Logging Components

The ReCall system implements a centralized logging architecture built around the VERL framework's logging utilities. The primary logging components are designed to handle metrics aggregation across distributed training processes.

### LocalLogger Class

The `LocalLogger` class serves as the primary interface for logging within the system. It provides a simple API for recording training metrics and can optionally output to console for debugging purposes.

```mermaid
graph TB
    subgraph "Logging Architecture"
        LL["LocalLogger"]
        CDS["concat_dict_to_str()"]
        WB["WandB Integration"]
        RC["Remote Logger"]
    end
    
    subgraph "Training Components"
        PPO["PPO Training Engine"]
        ME["Megatron Engine"]
        TP["Training Pipeline"]
    end
    
    subgraph "Output Destinations"
        CON["Console Output"]
        WBD["WandB Dashboard"]
        LOG["Log Files"]
    end
    
    PPO --> LL
    ME --> LL
    TP --> LL
    
    LL --> CDS
    LL --> WB
    LL --> RC
    
    CDS --> CON
    WB --> WBD
    RC --> LOG
```

**Distributed Logging Flow**

Sources: [src/verl/utils/logger/aggregate_logger.py:30-42]()

The `LocalLogger` constructor accepts parameters for remote logging capabilities and WandB integration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `remote_logger` | Optional | Enables distributed logging across processes |
| `enable_wandb` | bool | Activates Weights & Biases tracking |
| `print_to_console` | bool | Enables console output for debugging |

### Metric Formatting Utilities

The system includes utility functions for formatting metrics data into human-readable strings. The `concat_dict_to_str` function handles the conversion of metric dictionaries into formatted log entries.

```mermaid
graph LR
    subgraph "Metric Processing Pipeline"
        MD["Metrics Dict"]
        CDS["concat_dict_to_str()"]
        FS["Formatted String"]
    end
    
    subgraph "Input Validation"
        NK["Number Check"]
        FT["Float Formatting"]
    end
    
    subgraph "Output Format"
        ST["step:X"]
        KV["key:value.3f"]
        JS["Join with ' - '"]
    end
    
    MD --> CDS
    CDS --> NK
    NK --> FT
    FT --> ST
    ST --> KV
    KV --> JS
    JS --> FS
```

**Metric Formatting Process**

Sources: [src/verl/utils/logger/aggregate_logger.py:21-27]()

The formatting function processes metrics dictionaries by:
1. Adding a step identifier as the first element
2. Filtering for numeric values using `isinstance(v, numbers.Number)`
3. Formatting floats to 3 decimal places with `f'{k}:{v:.3f}'`
4. Joining all components with `' - '` separator

## Distributed Training Integration

The logging system is specifically designed to support the distributed training architecture used in ReCall's reinforcement learning pipeline. The system handles metrics collection from multiple training processes and provides centralized aggregation.

### Ray-based Logging Architecture

The system implements a Ray-based distributed logging pattern where a central logger process receives metrics from multiple training workers. This architecture supports the multi-process nature of the PPO training pipeline.

```mermaid
graph TB
    subgraph "Training Processes"
        TP1["Training Process 1"]
        TP2["Training Process 2"]
        TP3["Training Process N"]
    end
    
    subgraph "Central Logging System"
        AL["Aggregate Logger"]
        LL1["LocalLogger Instance 1"]
        LL2["LocalLogger Instance 2"]
        LL3["LocalLogger Instance N"]
    end
    
    subgraph "External Services"
        WB["WandB Service"]
        FS["File System"]
    end
    
    TP1 --> LL1
    TP2 --> LL2
    TP3 --> LL3
    
    LL1 --> AL
    LL2 --> AL
    LL3 --> AL
    
    AL --> WB
    AL --> FS
```

**Multi-Process Logging Architecture**

Sources: [src/verl/utils/logger/aggregate_logger.py:14-16]()

### Logging API Interface

The logging interface provides a simple two-method API for metric recording:

| Method | Parameters | Purpose |
|--------|------------|---------|
| `log()` | `data: Dict, step: int` | Record metrics for a specific training step |
| `flush()` | None | Ensure all pending log entries are written |

The `log` method accepts a dictionary of metrics and an integer step counter, while `flush` ensures all buffered log data is written to configured destinations.

## Integration with Training Pipeline

The logging utilities integrate seamlessly with the broader ReCall training infrastructure, providing metrics tracking for various components of the reinforcement learning pipeline.

### WandB Integration

The system provides built-in support for Weights & Biases tracking, enabling comprehensive experiment monitoring and visualization. The WandB integration is controlled through the `enable_wandb` parameter during logger initialization.

### Deprecation Notices

The current `LocalLogger` implementation includes deprecation warnings for console printing functionality, indicating that the constructor API is subject to change in future versions.

Sources: [src/verl/utils/logger/aggregate_logger.py:35]()

## Utility Functions

The logging module provides several utility functions for common logging operations:

### String Concatenation Utilities

The `concat_dict_to_str` function serves as the primary utility for converting metric dictionaries into formatted log strings. It handles numeric value formatting and creates consistent log output across the system.

### Error Handling and Validation

The logging utilities include basic type checking to ensure only numeric values are formatted as metrics, using the `numbers.Number` type check to validate input data.

Sources: [src/verl/utils/logger/aggregate_logger.py:17-27]()