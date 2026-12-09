<!-- source: DeepWiki mcp.deepwiki.com · repo unitaryai/detoxify · page 5 Command Line Interface · fetched 2026-11-28 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [run_prediction.py](run_prediction.py)

</details>



## Purpose and Scope

This document covers the command-line interface tools and utilities provided by the Detoxify library for running toxicity predictions and data processing operations from the terminal. The CLI provides an alternative access method to the core Detoxify functionality without requiring Python programming knowledge.

For detailed information about the prediction CLI script, see [Prediction CLI](#5.1). For documentation of additional utility scripts, see [Utility Scripts](#5.2). For information about accessing Detoxify through Python code, see [Core Library](#2).

## CLI Architecture Overview

The command-line interface serves as one of three primary access methods to the Detoxify system, alongside the Python package API and PyTorch Hub integration. The CLI tools provide direct access to the core `Detoxify` class functionality through terminal commands.

### CLI System Integration

```mermaid
graph TD
    subgraph "External Access"
        User["CLI User"]
        Terminal["Terminal/Shell"]
    end
    
    subgraph "CLI Layer"
        RunPred["run_prediction.py"]
        ArgParser["argparse.ArgumentParser"]
        Utils["Utility Scripts"]
    end
    
    subgraph "Core Integration"
        DetoxifyClass["Detoxify Class"]
        ModelLoad["Model Loading"]
        Prediction["predict() method"]
    end
    
    subgraph "Input/Output"
        TextInput["Text Input"]
        FileInput[".txt File Input"]
        PandasDF["pandas.DataFrame"]
        CSVOutput[".csv Output"]
    end
    
    User --> Terminal
    Terminal --> RunPred
    RunPred --> ArgParser
    ArgParser --> DetoxifyClass
    DetoxifyClass --> ModelLoad
    DetoxifyClass --> Prediction
    
    TextInput --> RunPred
    FileInput --> RunPred
    RunPred --> PandasDF
    PandasDF --> CSVOutput
    
    Utils --> DetoxifyClass
```

The CLI architecture provides a streamlined interface where command-line arguments are parsed and passed directly to the core `Detoxify` class, maintaining consistency with the library's Python API while offering terminal-based accessibility.

**Sources:** [run_prediction.py:1-105]()

## Command-Line Prediction Workflow

The primary CLI workflow centers around the `run_prediction.py` script, which handles the complete prediction pipeline from input processing to output generation.

### Prediction Pipeline Components

```mermaid
graph TD
    subgraph "Input Processing"
        LoadInputText["load_input_text()"]
        FileCheck["os.path.isfile()"]
        TextValidation["Input Type Validation"]
    end
    
    subgraph "Model Loading"
        ModelNamePath["model_name vs from_ckpt"]
        DetoxifyInit["Detoxify(model_name, device)"]
        CheckpointLoad["Detoxify(checkpoint=from_ckpt)"]
    end
    
    subgraph "Inference Execution"
        PredictMethod["model.predict(text)"]
        ResultsProcessing["Results Processing"]
    end
    
    subgraph "Output Generation"
        PandasDataFrame["pd.DataFrame()"]
        DisplayResults["print(res_df)"]
        CSVSave["res_df.to_csv()"]
    end
    
    LoadInputText --> FileCheck
    FileCheck --> TextValidation
    TextValidation --> ModelNamePath
    
    ModelNamePath --> DetoxifyInit
    ModelNamePath --> CheckpointLoad
    
    DetoxifyInit --> PredictMethod
    CheckpointLoad --> PredictMethod
    
    PredictMethod --> ResultsProcessing
    ResultsProcessing --> PandasDataFrame
    PandasDataFrame --> DisplayResults
    PandasDataFrame --> CSVSave
```

The workflow implements a clear separation of concerns, with dedicated functions for input validation, model loading, inference execution, and output formatting.

**Sources:** [run_prediction.py:8-44]()

## Available CLI Tools

The command-line interface provides several tools for different aspects of toxicity detection and model management:

| Tool | Purpose | Primary Function | Input Types |
|------|---------|------------------|-------------|
| `run_prediction.py` | Toxicity classification | Text analysis and scoring | Text strings, .txt files |
| Utility Scripts | Data processing and conversion | Various preprocessing tasks | Dataset-specific formats |

### Supported Model Loading Methods

The CLI supports two distinct model loading approaches:

| Method | Parameter | Description | Use Case |
|--------|-----------|-------------|----------|
| Pre-trained Models | `--model_name` | Load from available model variants | Standard toxicity detection |
| Custom Checkpoints | `--from_ckpt_path` | Load from checkpoint file | Custom trained models |

**Available Model Names:**
- `original`: Basic toxicity classification
- `unbiased`: Bias-aware toxicity detection  
- `multilingual`: Multi-language support

**Sources:** [run_prediction.py:47-104]()

## Command-Line Arguments Structure

The primary CLI script implements a comprehensive argument parsing system using Python's `argparse` module:

### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--input` | `str` | Required | Text input or path to .txt file |
| `--model_name` | `str` | `"unbiased"` | Pre-trained model variant |
| `--device` | `str` | `"cpu"` | Computation device (cpu/cuda) |
| `--from_ckpt_path` | `str` | `None` | Path to model checkpoint |
| `--save_to` | `str` | `None` | Output file destination |

### Argument Validation Logic

The CLI implements strict validation rules to ensure proper usage:

- Mutual exclusivity between `model_name` and `from_ckpt_path`
- Model name validation against supported variants
- File existence verification for checkpoint paths
- Input type validation for text or file inputs

**Sources:** [run_prediction.py:49-96]()

## Integration Points

The CLI tools integrate seamlessly with the broader Detoxify ecosystem through several key connection points:

### Core Library Integration

- Direct instantiation of `Detoxify` class instances
- Access to all model variants available through the Python API
- Consistent prediction output format with library methods

### Device Management

- Support for CPU and GPU device placement
- Automatic device detection and configuration
- Compatible with PyTorch device management conventions

### Output Compatibility

- Results formatted as `pandas.DataFrame` objects
- CSV export functionality for further analysis
- Consistent precision formatting (5 decimal places)

**Sources:** [run_prediction.py:23-44]()

---

