<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Launching Experiments · fetched 2026-11-19 -->

# Launching Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/launcher.sh](tasks/AutoTSF/launcher.sh)

</details>



## Purpose and Scope

This document explains how to launch AutoTSF experiments using the `launcher.sh` script. It covers the script's structure, execution flow, directory setup, parameter configuration, and integration with the experiment runner. For details about the `experiment.py` script that launcher.sh invokes, see [Experiment Runner](#5.4.1). For comprehensive parameter documentation, see [Configuration Parameters](#5.4.4). For training loop internals, see [Training Loop (Exp_Main)](#5.4.2).

---

## Overview

The `launcher.sh` script serves as the primary entry point for executing AutoTSF experiments. It automates directory creation, parameter configuration, and experiment invocation with logging.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Directory Setup | Creates `./logs` and `./logs/LongForecasting` if missing |
| Parameter Management | Sets default values and accepts runtime arguments |
| Experiment Invocation | Calls `experiment.py` with configured parameters |
| Log Redirection | Routes stdout/stderr to organized log files |

**Sources:** [tasks/AutoTSF/launcher.sh:1-24]()

---

## Launcher Execution Flow

The following diagram shows how `launcher.sh` orchestrates experiment execution:

```mermaid
graph TB
    Start["launcher.sh invoked<br/>with out_dir argument"]
    
    CheckLogs["Check if ./logs exists"]
    CreateLogs["mkdir ./logs"]
    CheckLF["Check if ./logs/LongForecasting exists"]
    CreateLF["mkdir ./logs/LongForecasting"]
    
    SetParams["Set parameters:<br/>seq_len=336<br/>model_name=DLinear<br/>out_dir=$1"]
    
    InvokeExp["python -u experiment.py<br/>with 13 arguments"]
    
    Redirect["Redirect output to<br/>logs/LongForecasting/$model_name'_'Etth1.log"]
    
    ExpMain["experiment.py main()<br/>parses arguments"]
    
    MultiHorizon["Multi-horizon evaluation loop<br/>for pred_len in [96, 192, 336, 720]"]
    
    ExpMainClass["Exp_Main(args)<br/>instance created"]
    
    TrainTest["train() and test()<br/>methods executed"]
    
    FinalInfo["final_info.json<br/>written to out_dir"]
    
    Start --> CheckLogs
    CheckLogs -->|"not exists"| CreateLogs
    CheckLogs -->|"exists"| CheckLF
    CreateLogs --> CheckLF
    CheckLF -->|"not exists"| CreateLF
    CheckLF -->|"exists"| SetParams
    CreateLF --> SetParams
    
    SetParams --> InvokeExp
    InvokeExp --> Redirect
    Redirect --> ExpMain
    ExpMain --> MultiHorizon
    MultiHorizon --> ExpMainClass
    ExpMainClass --> TrainTest
    TrainTest --> FinalInfo
```

**Sources:** [tasks/AutoTSF/launcher.sh:2-22]()

---

## Script Structure

### Directory Initialization

The script ensures log directories exist before execution:

[tasks/AutoTSF/launcher.sh:2-8]()

```bash
if [ ! -d "./logs" ]; then
    mkdir ./logs
fi

if [ ! -d "./logs/LongForecasting" ]; then
    mkdir ./logs/LongForecasting
fi
```

This creates a two-level directory hierarchy:
- `./logs/` - Root log directory
- `./logs/LongForecasting/` - Task-specific logs

**Sources:** [tasks/AutoTSF/launcher.sh:2-8]()

---

### Parameter Configuration

The script sets default experiment parameters:

[tasks/AutoTSF/launcher.sh:9-11]()

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `seq_len` | 336 | Input sequence length (lookback window) |
| `model_name` | DLinear | Model identifier for logging |
| `out_dir` | `$1` | Output directory (passed as first argument) |

**Sources:** [tasks/AutoTSF/launcher.sh:9-11]()

---

### Experiment Invocation

The core invocation calls `experiment.py` with 13 command-line arguments:

[tasks/AutoTSF/launcher.sh:12-22]()

```bash
python -u experiment.py \
  --out_dir ${out_dir} \
  --is_training 1 \
  --root_path {data_path} \
  --data_path ETTh1.csv \
  --data ETTh1 \
  --features M \
  --seq_len $seq_len \
  --enc_in 7 \
  --des 'Exp' \
  --itr 1 --batch_size 32 --learning_rate 0.005 >logs/LongForecasting/$model_name'_'Etth1.log
```

#### Key Arguments

| Argument | Value | Meaning |
|----------|-------|---------|
| `--out_dir` | `${out_dir}` | Results output directory |
| `--is_training` | `1` | Enable training mode |
| `--root_path` | `{data_path}` | Dataset root directory (template variable) |
| `--data_path` | `ETTh1.csv` | Specific dataset file |
| `--data` | `ETTh1` | Dataset identifier for `data_factory` |
| `--features` | `M` | Multivariate forecasting mode |
| `--seq_len` | `336` | Lookback window size |
| `--enc_in` | `7` | Number of input channels (ETTh1 has 7 features) |
| `--des` | `'Exp'` | Experiment description |
| `--itr` | `1` | Number of iterations per configuration |
| `--batch_size` | `32` | Training batch size |
| `--learning_rate` | `0.005` | Initial learning rate |

The `-u` flag ensures unbuffered Python output for real-time logging.

**Sources:** [tasks/AutoTSF/launcher.sh:12-22]()

---

## Launcher-to-Experiment Integration

The following diagram shows how `launcher.sh` integrates with the experiment execution pipeline:

```mermaid
graph LR
    subgraph "Entry Point"
        Launcher["launcher.sh"]
    end
    
    subgraph "Argument Flow"
        ArgParse["argparse.ArgumentParser<br/>in experiment.py"]
        ArgsObj["args namespace object"]
    end
    
    subgraph "Execution Components"
        ExperimentPy["experiment.py main()"]
        ExpMainPy["exp/exp_main.py<br/>Exp_Main class"]
        DataFactory["data_provider/data_factory.py<br/>data_provider()"]
        Model["models/DLinear.py<br/>Model class"]
    end
    
    subgraph "Outputs"
        LogFile["logs/LongForecasting/<br/>DLinear_Etth1.log"]
        FinalInfo["out_dir/final_info.json"]
        Checkpoints["checkpoints/<br/>best_model.pth"]
    end
    
    Launcher -->|"python -u experiment.py<br/>--arg1 --arg2 ..."| ExperimentPy
    ExperimentPy --> ArgParse
    ArgParse --> ArgsObj
    ArgsObj --> ExpMainPy
    ArgsObj --> DataFactory
    ArgsObj --> Model
    
    ExperimentPy -->|"stdout/stderr redirect"| LogFile
    ExpMainPy --> FinalInfo
    ExpMainPy --> Checkpoints
```

**Sources:** [tasks/AutoTSF/launcher.sh:12-22]()

---

## Usage Guide

### Basic Execution

To launch an experiment with the default configuration:

```bash
bash launcher.sh /path/to/output/directory
```

The script expects one positional argument: the output directory path.

### What Happens During Execution

1. **Pre-flight checks:** Creates log directories if missing
2. **Parameter setup:** Configures `seq_len=336`, `model_name=DLinear`, `out_dir=$1`
3. **Experiment launch:** Invokes `experiment.py` with 13 arguments
4. **Multi-horizon evaluation:** Experiment.py iterates over prediction horizons `[96, 192, 336, 720]`
5. **Per-horizon training:** For each horizon, creates `Exp_Main` instance, trains, validates, and tests
6. **Result aggregation:** Writes `final_info.json` with metrics across all horizons
7. **Log capture:** All output streams to `logs/LongForecasting/DLinear_Etth1.log`

**Sources:** [tasks/AutoTSF/launcher.sh:1-24]()

---

## Customization

### Modifying Dataset

To run on a different ETT dataset, edit these lines:

[tasks/AutoTSF/launcher.sh:16-17]()

```bash
--data_path ETTh1.csv \   # Change to ETTh2.csv, ETTm1.csv, etc.
--data ETTh1 \            # Change to ETTh2, ETTm1, etc.
```

For custom datasets, also modify:
```bash
--enc_in 7 \              # Change to match your feature count
```

### Adjusting Sequence Length

The `seq_len` variable controls the lookback window:

[tasks/AutoTSF/launcher.sh:9]()

```bash
seq_len=336   # Try 96, 192, 336, 720 based on temporal resolution
```

### Changing Training Hyperparameters

Modify the training configuration arguments:

[tasks/AutoTSF/launcher.sh:22]()

```bash
--itr 1 --batch_size 32 --learning_rate 0.005
```

Common modifications:
| Parameter | Default | Recommendations |
|-----------|---------|-----------------|
| `--itr` | 1 | Increase to 3-5 for robust results |
| `--batch_size` | 32 | Increase to 64-128 for faster training (if GPU memory allows) |
| `--learning_rate` | 0.005 | Try 0.001-0.01 range; lower for stability |

### Adding Additional Arguments

To pass more configuration options, extend the invocation:

```bash
python -u experiment.py \
  --out_dir ${out_dir} \
  --is_training 1 \
  # ... existing args ...
  --learning_rate 0.005 \
  --train_epochs 10 \
  --patience 3 \
  --use_gpu \
  >logs/LongForecasting/$model_name'_'Etth1.log
```

For complete argument reference, see [Configuration Parameters](#5.4.4).

**Sources:** [tasks/AutoTSF/launcher.sh:12-22]()

---

## Log File Organization

The launcher creates this log structure:

```
./logs/
└── LongForecasting/
    └── DLinear_Etth1.log    # Concatenated stdout/stderr
```

The log file naming convention is `${model_name}_${dataset_name}.log`, making it easy to identify experiments.

### Log Contents

The log file captures:
- Parsed argument values
- Dataset loading messages
- Per-epoch training/validation metrics
- Early stopping triggers
- Test set evaluation results
- Final aggregated metrics
- Exception tracebacks (if errors occur)

**Sources:** [tasks/AutoTSF/launcher.sh:2-8](), [tasks/AutoTSF/launcher.sh:22]()

---

## Integration with InternAgent Pipeline

When InternAgent executes AutoTSF through the full research pipeline, it can invoke `launcher.sh` after the idea-to-methodology construction phase. The system-level entry points are:

| Entry Script | Purpose | Uses launcher.sh? |
|-------------|---------|-------------------|
| `run_pipeline.sh` | Full research cycle (idea → methodology → execution) | Potentially, as execution method |
| `run_skip-idea.sh` | Direct execution with predefined methodology | Potentially, as execution method |
| `launcher.sh` | Direct AutoTSF execution with fixed parameters | N/A (this is launcher.sh) |

The `out_dir` argument enables InternAgent to organize results from multiple experimental iterations in separate directories.

**Sources:** [tasks/AutoTSF/launcher.sh:11]()

---

## Comparison: launcher.sh vs Direct experiment.py

| Approach | Use Case | Advantages | Disadvantages |
|----------|----------|------------|---------------|
| `launcher.sh` | Standard experiments with common configurations | Pre-configured defaults, automatic logging setup | Less flexible, requires editing for parameter changes |
| Direct `experiment.py` | Custom experiments, parameter sweeps, automated pipelines | Full control over all arguments | Manual log directory setup, no parameter templates |

For one-off experiments or parameter exploration, directly invoking `experiment.py` may be more convenient. For reproducible baselines or integration with InternAgent, `launcher.sh` provides consistent execution patterns.

**Sources:** [tasks/AutoTSF/launcher.sh:1-24]()

---

## Template Variable: {data_path}

The script contains a template variable `{data_path}` at line 15:

[tasks/AutoTSF/launcher.sh:15]()

```bash
--root_path {data_path} \
```

This suggests the launcher is designed for template substitution by InternAgent or another orchestration system. Before execution, this placeholder should be replaced with the actual dataset root path:

```bash
--root_path ./dataset \    # or /absolute/path/to/datasets
```

If running manually, edit line 15 to specify the correct path to your dataset directory.

**Sources:** [tasks/AutoTSF/launcher.sh:15]()

---

## Summary

The `launcher.sh` script provides a standardized interface for launching AutoTSF experiments with these characteristics:

| Feature | Implementation |
|---------|----------------|
| **Entry point** | Single shell script invocation |
| **Directory management** | Automatic log directory creation |
| **Parameter defaults** | Pre-configured for ETTh1 with seq_len=336 |
| **Logging** | Output redirection to organized log files |
| **Integration** | Compatible with InternAgent orchestration through `out_dir` argument |
| **Customization** | Edit script directly for different configurations |

For batch experiments or parameter sweeps, consider creating multiple launcher scripts or directly invoking `experiment.py` with different argument sets. For integration with automated research pipelines, the `out_dir` argument and template variables enable dynamic configuration.

**Sources:** [tasks/AutoTSF/launcher.sh:1-24]()

---

