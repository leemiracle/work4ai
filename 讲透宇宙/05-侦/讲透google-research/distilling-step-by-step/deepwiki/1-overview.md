<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/distilling-step-by-step · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Distilling Step-by-Step system, explaining its research objectives, core methodology, and system capabilities. It covers the system's purpose as a machine learning framework for training smaller, more efficient language models that can outperform larger models using less training data through step-by-step reasoning distillation.

For detailed setup instructions, see [Installation and Setup](#2). For in-depth methodology explanation, see [Core Methodology](#3). For technical architecture details, see [System Architecture](#4). For usage examples and command-line options, see [Usage Guide](#5).

## What is Distilling Step-by-Step

The Distilling Step-by-Step system is a research implementation that introduces a novel training methodology for language models. Unlike standard fine-tuning or distillation approaches that only train models to produce final answers, this system simultaneously trains models to generate both task predictions and intermediate reasoning steps (rationales).

The key innovation is a multi-task learning framework that uses task prefixes (`"predict: "` and `"explain: "`) to train a single model to perform dual functions:
- **Prediction Generation**: Producing the final answer to a given task
- **Rationale Generation**: Explaining the step-by-step reasoning process

This approach enables smaller models (e.g., T5-Base) to achieve performance comparable to much larger language models while requiring significantly less training data.

**Sources:** [README.md:1-73]()

## System Capabilities

The system supports multiple training paradigms across various natural language processing tasks:

| Training Mode | Description | Label Source | Rationale Source |
|---------------|-------------|--------------|------------------|
| Standard Finetuning | Traditional supervised learning | Ground Truth | None |
| Standard Distillation | Learning from LLM predictions | LLM (PaLM/GPT) | None |
| Step-by-Step Distillation | Multi-task learning with rationales | GT or LLM | LLM (PaLM/GPT) |

### Supported Datasets
- **CQA**: Commonsense Question Answering
- **SVAMP**: Simple Math Word Problems  
- **ESNLI**: Explanatory Stanford Natural Language Inference
- **ANLI1**: Adversarial Natural Language Inference

### Supported Models
- T5-v1.1 variants: `small`, `base`, `large`, `xxl`
- Integration with HuggingFace Transformers ecosystem

**Sources:** [README.md:20-36]()

## High-Level System Architecture

### Core System Components

```mermaid
graph TB
    subgraph "Main Execution Pipeline"
        runpy["run.py"]
    end
    
    subgraph "Data Management Layer"
        datautils["data_utils.py"]
        datasetszip["datasets.zip"]
        llmpreds["LLM Predictions"]
    end
    
    subgraph "Training Infrastructure"
        trainutils["train_utils.py"]
        modelutils["model_utils.py"] 
        metricsmodule["metrics.py"]
    end
    
    subgraph "External Dependencies"
        transformers["HuggingFace Transformers"]
        t5models["T5 Models"]
    end
    
    runpy --> datautils
    runpy --> trainutils
    runpy --> metricsmodule
    datautils --> datasetszip
    datautils --> llmpreds
    trainutils --> modelutils
    modelutils --> transformers
    transformers --> t5models
    
    style runpy fill:#e1f5fe
    style datautils fill:#f3e5f5
    style trainutils fill:#e8f5e8
    style modelutils fill:#fff3e0
```

**Execution Flow Diagram**

```mermaid
flowchart LR
    cmdargs["Command Line Arguments"] --> runpy["run.py"]
    runpy --> dataselection["Dataset Selection"]
    dataselection --> llmintegration["LLM Integration Decision"] 
    llmintegration --> modeltype["Model Type Selection"]
    modeltype --> training["Training Orchestration"]
    training --> evaluation["Evaluation & Metrics"]
    
    subgraph "Data Processing"
        dataselection --> cqaloader["CQADatasetLoader"]
        dataselection --> svamploader["SVAMPDatasetLoader"]
        dataselection --> esnliloader["ESNLIDatasetLoader"]
        dataselection --> anli1loader["ANLI1DatasetLoader"]
    end
    
    subgraph "Training Modes"
        modeltype --> standardmode["standard"]
        modeltype --> taskprefixmode["task_prefix"]
    end
    
    subgraph "LLM Options"
        llmintegration --> palmpreds["PaLM Predictions"]
        llmintegration --> gptpreds["GPT Predictions"]  
        llmintegration --> nollm["No LLM"]
    end
```

**Sources:** [README.md:1-73](), system architecture diagrams

## Training Mode Architecture

The system implements three distinct training approaches through the `model_type` parameter:

### Standard Training (`model_type: standard`)
- Uses conventional single-task learning
- Supports both ground truth labels (`label_type: gt`) and LLM-generated labels (`label_type: llm`)
- Implemented via standard HuggingFace training pipeline

### Step-by-Step Training (`model_type: task_prefix`)
- Implements multi-task learning with task prefixes
- Trains model to handle both `"predict: "` and `"explain: "` prefixes
- Uses `TaskPrefixTrainer` and `TaskPrefixDataCollator` components
- Balances prediction and rationale losses via `alpha` parameter

```mermaid
graph TB
    subgraph "Multi-Task Training Architecture"
        input["Input Text"] --> taskprefix["Task Prefix Processing"]
        taskprefix --> predictprefix["predict: + input"]
        taskprefix --> explainprefix["explain: + input"]
        
        predictprefix --> t5model["T5 Encoder-Decoder"]
        explainprefix --> t5model
        
        t5model --> predictionhead["Prediction Output"]
        t5model --> rationablehead["Rationale Output"]
        
        predictionhead --> predloss["Prediction Loss"]
        rationablehead --> ratloss["Rationale Loss"]
        
        predloss --> combinedloss["α × pred_loss + (1-α) × rationale_loss"]
        ratloss --> combinedloss
        alphaparam["Alpha Parameter"] --> combinedloss
    end
    
    subgraph "Key Components"
        TaskPrefixTrainer["TaskPrefixTrainer"]
        TaskPrefixDataCollator["TaskPrefixDataCollator"]
        Seq2SeqTrainer["Seq2SeqTrainer"]
    end
    
    TaskPrefixTrainer --> t5model
    TaskPrefixDataCollator --> TaskPrefixTrainer
    Seq2SeqTrainer --> t5model
```

**Sources:** [README.md:25-26](), [README.md:33-36]()

## Key System Components

### Core Modules Overview

| Module | Primary Function | Key Classes/Functions |
|--------|------------------|----------------------|
| `run.py` | Main execution controller and argument parsing | Main execution flow |
| `data_utils.py` | Dataset loading and LLM integration | Dataset loaders for each task type |
| `train_utils.py` | Training orchestration and model setup | Training pipeline management |
| `model_utils.py` | Multi-task model components | `TaskPrefixTrainer`, `TaskPrefixDataCollator` |
| `metrics.py` | Evaluation and accuracy computation | Text accuracy, equation accuracy metrics |

### Configuration Parameters

The system uses command-line arguments for configuration:

- **Model Selection**: `--from_pretrained` (T5 model variants)
- **Dataset Selection**: `--dataset` (cqa, svamp, esnli, anli1)  
- **Training Mode**: `--model_type` (standard, task_prefix)
- **Label Source**: `--label_type` (gt, llm)
- **LLM Integration**: `--llm` (palm, gpt)
- **Multi-task Balance**: `--alpha` (0.0-1.0)

**Sources:** [README.md:18-37]()

## Research Context

This system implements the methodology described in the paper "Distilling Step-by-Step! Outperforming Larger Language Models with Less Training Data and Smaller Model Sizes" (arXiv:2305.02301). The research demonstrates that smaller models trained with step-by-step reasoning can achieve superior performance compared to larger models trained with conventional approaches, while requiring substantially less training data.

The implementation provides a complete framework for reproducing the paper's experimental results and extending the methodology to new tasks and datasets.

**Sources:** [README.md:3](), [README.md:63-72]()

---

