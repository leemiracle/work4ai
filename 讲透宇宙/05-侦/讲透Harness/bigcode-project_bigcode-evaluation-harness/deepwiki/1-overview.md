<!-- source: DeepWiki mcp.deepwiki.com · repo bigcode-project/bigcode-evaluation-harness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bigcode_eval/tasks/humanevalplus.py](bigcode_eval/tasks/humanevalplus.py)
- [bigcode_eval/tasks/mbppplus.py](bigcode_eval/tasks/mbppplus.py)
- [bigcode_eval/tasks/santacoder_fim.py](bigcode_eval/tasks/santacoder_fim.py)
- [docs/README.md](docs/README.md)
- [main.py](main.py)

</details>



The BigCode Evaluation Harness is a comprehensive framework for evaluating code generation language models across various tasks and programming languages. It provides standardized benchmarks, metrics, and evaluation methodologies to assess the performance of code generation models.

This document provides a high-level overview of the system architecture, core components, and workflow of the evaluation harness. For detailed information about installation and usage, see [Installation and Setup](#1.1) and [Quick Start Guide](#1.2).

## Purpose and Scope

The evaluation harness serves several key purposes:

- Providing standardized benchmarks for code generation model evaluation
- Supporting multiple programming languages and diverse task types
- Enabling secure and reproducible code execution for testing generated solutions
- Facilitating model comparison through consistent metrics and evaluation methods
- Supporting both research and development of code generation models

The framework includes support for popular benchmarks such as HumanEval, MBPP, MultiPL-E, and others, with evaluation methodologies ranging from functional correctness testing to BLEU score computation.

Sources: [README.md:18-43](), [docs/README.md:11-19]()

## System Architecture

The evaluation harness follows a modular architecture centered around the evaluation of code generation models on specific tasks. The following diagram illustrates the high-level system components and their relationships:

### High-Level System Overview

```mermaid
graph TD
    User([User]) --> Main["main.py"]
    Main --> |uses| Eval["Evaluator"]
    Main --> |loads| Model["LM Models"]
    Main --> |loads| Tokenizer["Tokenizers"]
    
    Eval --> |loads| Tasks["Task Registry"]
    Eval --> |executes| Gen["Code Generation"]
    Eval --> |calculates| Metrics["Evaluation Metrics"]
    
    Tasks --> |contains| HumanEval["HumanEval"]
    Tasks --> |contains| MBPP["MBPP"]
    Tasks --> |contains| MultiPL["MultiPL-E"]
    Tasks --> |contains| Mercury["Mercury"]
    Tasks --> |contains| OtherTasks["Other Tasks..."]
    
    Model --> |generates| Gen
    Gen --> |produces| Code["Generated Code"]
    Code --> |evaluated by| Metrics
    
    subgraph Execution["Execution Environment"]
        Sandbox["Sandbox Environment"]
    end
    
    Code --> Sandbox
    Sandbox --> |results to| Metrics
```

Sources: [main.py:1-414](), [README.md:18-43](), [docs/README.md:11-19]()

## Core Components

The evaluation harness consists of several core components that work together to provide a comprehensive evaluation framework:

### Main Script (main.py)

The entry point for the evaluation harness that processes command-line arguments, initializes the model and tokenizer, and orchestrates the evaluation process. It supports various modes including:

- Combined generation and evaluation
- Generation-only (for later evaluation)
- Evaluation-only (using pre-generated solutions)

Sources: [main.py:39-213](), [main.py:232-410]()

### Task System

The task system defines the interface and implementation for evaluation tasks. Each task implements methods for:

- Loading datasets
- Generating prompts
- Processing model outputs
- Evaluating generated solutions

Tasks are registered in the system and can be accessed by name when running evaluations.

```mermaid
classDiagram
    class Task {
        +DATASET_PATH: str
        +DATASET_NAME: str
        +__init__(stop_words, requires_execution)
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    Task <|-- HumanEval
    Task <|-- MBPP
    Task <|-- MultiPLTask
    Task <|-- SantaCoderFIM
    Task <|-- MercuryTask
    
    HumanEval <|-- HumanEvalPlus
    MBPP <|-- MBPPPlus
```

Sources: [bigcode_eval/tasks/humanevalplus.py:25-39](), [bigcode_eval/tasks/mbppplus.py:29-74](), [bigcode_eval/tasks/santacoder_fim.py:54-136]()

### Evaluator

The Evaluator class manages the evaluation process, interacting with models, tasks, and execution environments to generate code and compute evaluation metrics.

Sources: [main.py:17-18]()

### Code Execution System

A secure code execution environment for testing the functionality of generated code, with support for various programming languages and sandboxing for security.

Sources: [README.md:132-188](), [docs/README.md:260-298]()

## Evaluation Workflow

The evaluation workflow illustrates how the system processes tasks from model initialization to results calculation:

```mermaid
sequenceDiagram
    participant User
    participant MainScript as "main.py"
    participant Evaluator
    participant Task
    participant Model
    participant Sandbox as "Sandbox Execution"
    
    User->>MainScript: Run with arguments
    MainScript->>Model: Load model & tokenizer
    MainScript->>Evaluator: Initialize
    
    alt Generation & Evaluation
        Evaluator->>Task: Get task definition
        Task-->>Evaluator: Dataset, prompt format
        loop For each problem
            Evaluator->>Task: get_prompt(doc)
            Task-->>Evaluator: Prompt
            Evaluator->>Model: Generate code
            Model-->>Evaluator: Generated code
            Evaluator->>Task: postprocess_generation()
            
            opt If code execution allowed
                Evaluator->>Sandbox: Execute code
                Sandbox-->>Evaluator: Execution results
            end
        end
        Evaluator->>Task: process_results()
        Task-->>Evaluator: Evaluation metrics
        Evaluator->>MainScript: Return results
    end
    
    MainScript->>User: Display results
```

Sources: [main.py:232-410](), [README.md:88-104]()

## Data Flow

The following diagram illustrates the data flow through the system, from prompt creation to final metrics calculation:

```mermaid
flowchart TD
    RawPrompt["Task Prompt"] --> |"Tokenization"| TokenizedInput["Tokenized Input"]
    
    TokenizedInput --> |"Model Processing"| RawGeneration["Raw Generation"]
    
    RawGeneration --> |"postprocess_generation"| CleanGeneration["Clean Generation"]
    
    CleanGeneration --> |"allow_code_execution?"| ExecutionPath{"Code Execution"}
    CleanGeneration --> |"generation_only?"| SavePath["Save Generation"]
    
    ExecutionPath -->|"Yes"| Sandbox["Sandboxed Execution"]
    ExecutionPath -->|"No"| MetricsCalc["Calculate Metrics"]
    
    Sandbox --> |"Execution Results"| MetricsCalc
    
    Reference["Reference Solution"] --> MetricsCalc
    
    MetricsCalc --> FinalMetrics["Computed Metrics"]
```

Sources: [main.py:232-410](), [README.md:88-104]()

## Supported Tasks

The evaluation harness supports a wide range of tasks across different categories:

### Code Generation Tasks with Unit Tests

These tasks evaluate functional correctness by executing generated code against test cases:

- **HumanEval**: Python programming problems with function signatures and unit tests
- **HumanEval+**: HumanEval with additional unit tests
- **MBPP**: Crowd-sourced Python programming problems
- **MBPP+**: MBPP with additional unit tests
- **MultiPL-E**: HumanEval translated into 18 programming languages
- **HumanEvalPack**: Extends HumanEval to 3 scenarios across 6 languages
- **Mercury**: For evaluating computational efficiency of Python code generation

### Code Generation Tasks without Unit Tests

These tasks use metric-based evaluation methods like BLEU score:

- **CoNaLa**: Natural language to Python code generation
- **Concode**: Natural language to Java code generation
- **SantaCoder-FIM**: Fill-in-the-middle tasks for Python code

### Other Task Types

- **Code-to-Text**: Documentation generation from code
- **Math and Reasoning**: Tasks like GSM8K and PAL that involve reasoning with code

Sources: [README.md:28-42](), [docs/README.md:29-472]()

## Operational Modes

The evaluation harness supports three main operational modes:

1. **Combined Generation and Evaluation**: Generate code solutions and evaluate them in a single run
2. **Generation-Only**: Generate code solutions without evaluation (useful for security or distributed evaluation)
3. **Evaluation-Only**: Evaluate pre-generated solutions (useful for separating GPU and CPU workloads)

This flexibility allows for efficient resource utilization and secure evaluation environments.

Sources: [README.md:88-129](), [main.py:246-400]()

---

