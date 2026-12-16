# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bigcode_eval/tasks/humanevalplus.py](bigcode_eval/tasks/humanevalplus.py)
- [bigcode_eval/tasks/mbppplus.py](bigcode_eval/tasks/mbppplus.py)
- [bigcode_eval/tasks/santacoder_fim.py](bigcode_eval/tasks/santacoder_fim.py)
- [docs/README.md](docs/README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page guides you through the process of installing and configuring the bigcode-evaluation-harness framework, which is used for evaluating code generation language models across various benchmarks and programming languages. For information on how to use the framework after installation, refer to the [Quick Start Guide](#1.2).

## System Overview

The bigcode-evaluation-harness is a comprehensive evaluation framework that requires proper installation and configuration to function correctly. Here's how the installation components relate to the runtime components:

```mermaid
graph TD
    subgraph "Installation Components"
        Clone["Repository Clone"]
        CoreDeps["Core Dependencies"]
        TaskDeps["Task-Specific Dependencies"]
        Config["Environment Configuration"]
        Docker["Docker Setup (Optional)"]
    end

    subgraph "Runtime Components"
        Evaluator["Evaluator"]
        Tasks["Task Registry"]
        Models["Model Loading"]
        CodeExec["Code Execution"]
    end
    
    Clone --> CoreDeps
    CoreDeps --> TaskDeps
    CoreDeps --> Config
    CoreDeps --> Docker
    
    CoreDeps --> Evaluator
    TaskDeps --> Tasks
    Config --> Models
    Docker --> CodeExec
```

Sources: [README.md:44-81](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/README.md)

## Basic Installation

### System Requirements

Before installing the framework, ensure your system meets these requirements:

- Python 3.7 or newer
- Git and git-lfs
- PyTorch (version depends on your hardware)
- Hugging Face Hub account (for accessing models and datasets)

### Installation Steps

1. Clone the repository:

```bash
git clone https://github.com/bigcode-project/bigcode-evaluation-harness.git
cd bigcode-evaluation-harness
```

2. Install PyTorch based on your device type (CPU, CUDA, etc.) following the instructions on the PyTorch website.

3. Install the evaluation harness and its dependencies:

```bash
pip install -e .
```

4. Authenticate with Hugging Face Hub:

```bash
huggingface-cli login
```

Sources: [README.md:44-71](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/README.md), [setup.py:30-39](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/setup.py)

### Core Dependencies

The evaluation harness relies on several Python packages:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| transformers | 4.25.1 | Loading and running language models |
| accelerate | 0.13.2 | Distributed model execution |
| datasets | 2.6.1 | Loading benchmark datasets |
| evaluate | 0.3.0 | Evaluation metrics |
| huggingface_hub | 0.11.1 | Accessing Hugging Face models and datasets |
| pyext | 0.5 | Python extensions |
| mosestokenizer | 1.0.0 | Tokenization utilities |
| fsspec | 2023.12.2 | Filesystem access |

Sources: [requirements.txt:1-8](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/requirements.txt)

## Environment Configuration

### Accelerate Configuration

The framework uses `accelerate` for distributed execution across multiple GPUs. Configure your environment with:

```bash
accelerate config
```

This interactive command will guide you through setting up your hardware configuration.

### Model Loading Options

You can load models with different precision settings based on your hardware capabilities and memory constraints:

- Default: Full precision (FP32)
- Half precision: Use the `--precision fp16` flag
- 8-bit quantization: Use the `--load_in_8bit` flag 
- 4-bit quantization: Use the `--load_in_4bit` flag

The last two options require the `bitsandbytes` library with compatible versions of `transformers` and `accelerate`.

Sources: [README.md:73-81](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/README.md)

## Task-Specific Dependencies

Different evaluation tasks may require additional dependencies. Here's a breakdown of task-specific requirements:

### DS-1000 Requirements

The DS-1000 benchmark requires specific dependencies:

1. Python version 3.7.10
2. Install task-specific dependencies:

```bash
pip install -e ".[ds1000]"
```

3. Install the required PyTorch version:

```bash
pip install torch==1.12.1+cu116 --extra-index-url https://download.pytorch.org/whl/cu116
```

4. Set environment variables to handle TensorFlow warnings and memory allocation:

```bash
# Suppress TensorFlow optimization warnings
export TF_CPP_MIN_LOG_LEVEL=3

# Prevent TensorFlow from allocating all GPU memory
export TF_FORCE_GPU_ALLOW_GROWTH=true
```

Sources: [README.md:54-67](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/README.md), [setup.py:9-28](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/setup.py)

### Mercury Requirements

To run the Mercury benchmark for computational efficiency evaluation:

```bash
pip install lctk sortedcontainers
```

Sources: [docs/README.md:410-414](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/docs/README.md)

## Installation Process Flow

```mermaid
flowchart TD
    Start["Start Installation"] --> Clone["git clone repository"]
    Clone --> PyTorch["Install PyTorch"]
    PyTorch --> CoreDeps["pip install -e ."]
    CoreDeps --> HFLogin["huggingface-cli login"]
    HFLogin --> AccConfig["accelerate config"]
    
    AccConfig --> TaskChoice{"Specialized Task?"}
    
    TaskChoice -->|"No"| Ready["Ready for Basic Tasks"]
    
    TaskChoice -->|"DS-1000"| DS1000["Python 3.7.10 + 
                                    pip install -e .[ds1000] +
                                    PyTorch 1.12.1"]
    
    TaskChoice -->|"Mercury"| Mercury["pip install lctk sortedcontainers"]
    
    TaskChoice -->|"MultiPL-E"| Docker["Use Docker Container"]
    
    DS1000 --> Ready
    Mercury --> Ready
    Docker --> DockerSetup["Docker Setup"]
```

Sources: [README.md:44-71](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/README.md)

## Docker Setup

Docker containers provide isolation and security, especially when executing untrusted generated code. The framework offers two Docker images:

1. `evaluation-harness`: For general evaluation tasks
2. `evaluation-harness-multiple`: For MultiPL-E tasks (includes runtimes for multiple programming languages)

### Using Pre-built Docker Images

```bash
# For general tasks
docker pull ghcr.io/bigcode-project/evaluation-harness
docker tag ghcr.io/bigcode-project/evaluation-harness evaluation-harness

# For MultiPL-E
docker pull ghcr.io/bigcode-project/evaluation-harness-multiple
docker tag ghcr.io/bigcode-project/evaluation-harness-multiple evaluation-harness-multiple
```

### Building Custom Docker Images

If you need to modify the framework:

```bash
# For general tasks
sudo make DOCKERFILE=Dockerfile all

# For MultiPL-E
sudo make DOCKERFILE=Dockerfile-multiple all
```

Sources: [README.md:131-160](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/README.md)

### Docker Evaluation Workflow

```mermaid
sequenceDiagram
    participant User
    participant HostMachine as "Host Machine (main.py)"
    participant DockerContainer as "Docker Container (main.py)"
    participant TaskRegistry as "Task Registry"
    participant Evaluator as "Evaluator"
    
    User->>HostMachine: Run with --generation_only
    HostMachine->>TaskRegistry: Load task
    TaskRegistry->>HostMachine: Task specification
    HostMachine->>Evaluator: Generate code
    Evaluator->>HostMachine: Return generations
    HostMachine->>User: Save generations.json
    
    User->>DockerContainer: Mount generations.json
    DockerContainer->>TaskRegistry: Load task
    TaskRegistry->>DockerContainer: Task specification
    DockerContainer->>Evaluator: Execute code with --allow_code_execution
    Evaluator->>DockerContainer: Return evaluation results
    DockerContainer->>User: Display results
```

### Running Evaluations in Docker

1. Generate solutions on your host machine without executing them:

```bash
accelerate launch main.py \
    --model bigcode/santacoder \
    --tasks multiple-py \
    --max_length_generation 650 \
    --temperature 0.8 \
    --do_sample True \
    --n_samples 200 \
    --batch_size 200 \
    --generation_only \
    --save_generations \
    --save_generations_path generations_py.json
```

2. Run the evaluation inside a Docker container:

```bash
docker run -v $(pwd)/generations_py.json:/app/generations_py.json:ro -it evaluation-harness-multiple python3 main.py \
    --model bigcode/santacoder \
    --tasks multiple-py \
    --load_generations_path /app/generations_py.json \
    --allow_code_execution \
    --temperature 0.8 \
    --n_samples 200
```

Sources: [README.md:131-188](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/README.md), [docs/README.md:262-296](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/docs/README.md)

## Verifying Installation

After installation, you can verify that everything is set up correctly by running a simple evaluation on a small task:

```bash
accelerate launch main.py \
  --model bigcode/santacoder \
  --tasks humaneval \
  --limit 5 \
  --max_length_generation 512 \
  --temperature 0.2 \
  --n_samples 5 \
  --batch_size 5 \
  --save_generations
```

If this command runs without errors and generates solutions for the first 5 HumanEval problems, your installation is working correctly.

Sources: [README.md:82-109](https://github.com/bigcode-project/bigcode-evaluation-harness/blob/main/README.md)

---

# Page: Quick Start Guide

# Quick Start Guide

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



This guide provides a practical introduction to using the bigcode-evaluation-harness, a framework for evaluating code generation language models. It covers basic setup and common usage patterns to help you quickly begin evaluating models against various code benchmarks. For a general introduction to the framework, see [Overview](#1), and for a detailed explanation of the core architecture, see [Core Architecture](#2).

## Installation and Setup

To get started with the bigcode-evaluation-harness, follow these steps:

```bash
git clone https://github.com/bigcode-project/bigcode-evaluation-harness.git
cd bigcode-evaluation-harness
```

Install PyTorch appropriate for your environment, then install the other dependencies:

```bash
pip install -e .
```

The framework uses `accelerate` for multi-GPU support. Configure it with:

```bash
accelerate config
```

For evaluating models that require code execution, make sure you understand the security implications before enabling code execution with the `--allow_code_execution` flag.

Sources: [README.md:45-80]()

## Basic Usage Patterns

The evaluation harness supports three primary usage patterns: combined generation and evaluation, generation-only, and evaluation-only. Below is a diagram showing these workflows:

#### Evaluation Workflow Diagram

```mermaid
flowchart TD
    User["User"] --> |"1. Run main.py"| Main["main.py"]
    
    subgraph "Combined Generation & Evaluation"
        Main --> |"2a. Load model"| Model["Model"]
        Main --> |"2a. Initialize"| Evaluator["Evaluator"]
        Evaluator --> |"3a. Get task prompt"| Task["Task"]
        Evaluator --> |"4a. Generate code"| Model
        Model --> |"5a. Return generations"| Evaluator
        Evaluator --> |"6a. Execute code"| Sandbox["Sandbox"]
        Sandbox --> |"7a. Return results"| Evaluator
        Evaluator --> |"8a. Calculate metrics"| Metrics["Metrics"]
        Metrics --> |"9a. Return results"| Main
    end
    
    subgraph "Generation Only"
        Main --> |"2b. Load model"| Model2["Model"]
        Main --> |"2b. Initialize"| Evaluator2["Evaluator"]
        Evaluator2 --> |"3b. Get task prompt"| Task2["Task"]
        Evaluator2 --> |"4b. Generate code"| Model2
        Model2 --> |"5b. Return generations"| Evaluator2
        Evaluator2 --> |"6b. Save generations"| Disk["Disk"]
    end
    
    subgraph "Evaluation Only"
        Main --> |"2c. Initialize"| Evaluator3["Evaluator"]
        Evaluator3 --> |"3c. Load generations"| Disk2["Disk"]
        Evaluator3 --> |"4c. Execute code"| Sandbox2["Sandbox"]
        Sandbox2 --> |"5c. Return results"| Evaluator3
        Evaluator3 --> |"6c. Calculate metrics"| Metrics2["Metrics"]
        Metrics2 --> |"7c. Return results"| Main
    end
    
    Main --> |"Return results"| User
```

Sources: [main.py:215-411](), [README.md:83-129]()

### 1. Generation and Evaluation

This is the most common usage pattern, where the framework generates code from a model and evaluates it in a single run:

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --tasks <TASK_NAME> \
  --temperature 0.2 \
  --n_samples 100 \
  --batch_size 10 \
  --precision fp16 \
  --allow_code_execution \
  --save_generations
```

Key parameters:
- `--model`: The model to evaluate (HuggingFace model ID or local path)
- `--tasks`: The benchmark task(s) to run (e.g., "humaneval", "mbpp")
- `--n_samples`: Number of solutions to generate per problem
- `--allow_code_execution`: Enable execution of generated code
- `--save_generations`: Save the generated code to a file

Sources: [main.py:39-213](), [README.md:88-104]()

### 2. Generation Only

If you want to generate code but evaluate it later or elsewhere (e.g., in a secure Docker container):

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --tasks <TASK_NAME> \
  --temperature 0.2 \
  --n_samples 100 \
  --batch_size 10 \
  --generation_only \
  --save_generations \
  --save_generations_path generations.json
```

This creates a JSON file with the generated solutions that can be evaluated later.

Sources: [main.py:382-396](), [README.md:115-119]()

### 3. Evaluation Only

To evaluate previously generated solutions:

```bash
accelerate launch main.py \
  --tasks <TASK_NAME> \
  --allow_code_execution \
  --load_generations_path generations.json \
  --n_samples 100
```

This is useful when you want to do generation on a GPU machine and evaluation on a different machine, or when using Docker containers for secure execution.

Sources: [main.py:247-254](), [README.md:121-129]()

## Task Selection and Configuration

The framework supports various code generation benchmarks. The task is specified via the `--tasks` parameter. Here's an overview of the main categories:

#### Task Ecosystem Diagram

```mermaid
graph TD
    classDef taskNode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef categoryNode fill:#f9f9f9,stroke:#333,stroke-width:2px;
    
    MainTask["TaskRegistry"] --> |"registers tasks"| CategoryA["Code Generation with Unit Tests"]
    MainTask --> |"registers tasks"| CategoryB["Code Generation without Unit Tests"]
    MainTask --> |"registers tasks"| CategoryC["Documentation Generation"]
    MainTask --> |"registers tasks"| CategoryD["Math and Reasoning"]
    
    CategoryA:::categoryNode --> HumanEval["humaneval"]
    CategoryA --> HumanEvalPlus["humanevalplus"]
    CategoryA --> InstructHumanEval["instruct-humaneval"]
    CategoryA --> MBPP["mbpp"]
    CategoryA --> MBPPPlus["mbppplus"]
    CategoryA --> MultiPL["multiple-{lang}"]
    CategoryA --> Mercury["mercury"]
    
    CategoryB:::categoryNode --> SantaCoderFIM["santacoder_fim"]
    CategoryB --> StarCoderFIM["starcoder_fim"]
    CategoryB --> CoNaLa["conala"]
    CategoryB --> Concode["concode"]
    
    CategoryC:::categoryNode --> CodeToText["codexglue_code_to_text-{lang}"]
    
    CategoryD:::categoryNode --> GSM["pal-gsm8k-greedy"]
    CategoryD --> GSMHard["pal-gsmhard-majority_voting"]
    
    HumanEval:::taskNode
    HumanEvalPlus:::taskNode
    InstructHumanEval:::taskNode
    MBPP:::taskNode
    MBPPPlus:::taskNode
    MultiPL:::taskNode
    Mercury:::taskNode
    SantaCoderFIM:::taskNode
    StarCoderFIM:::taskNode
    CoNaLa:::taskNode
    Concode:::taskNode
    CodeToText:::taskNode
    GSM:::taskNode
    GSMHard:::taskNode
```

Sources: [docs/README.md:28-156](), [bigcode_eval/tasks/santacoder_fim.py:17-27](), [bigcode_eval/tasks/mbppplus.py:1-75](), [bigcode_eval/tasks/humanevalplus.py:1-58]()

### Common Task Types

1. **Code Generation with Unit Tests** - Tasks test functional correctness of generated code against test cases:
   - `humaneval`: 164 hand-written Python programming problems
   - `mbpp`: ~500 Python programming problems from MBPP test set
   - `multiple-py`: Python tasks from MultiPL-E (also supports other languages)

2. **Code Generation without Unit Tests** - Tasks evaluate using metrics like BLEU or exact match:
   - `conala`: Python code generation with BLEU evaluation
   - `santacoder_fim`: Fill-in-the-middle task for code completion

3. **Documentation Generation** - Tasks generate documentation from code:
   - `codexglue_code_to_text-python`: Generate Python docstrings from code

4. **Math and Reasoning** - Tasks for mathematical reasoning through code:
   - `pal-gsm8k-greedy`: Grade school math problems solved through code

Sources: [docs/README.md:28-156]()

## Additional Configuration Options

The framework provides many configuration options to customize the evaluation process:

#### Model Loading Options
- `--modeltype`: "causal" (default) or "seq2seq" for different model architectures
- `--load_in_8bit` or `--load_in_4bit`: Load model in quantized precision
- `--precision`: Model precision (fp32, fp16, bf16)
- `--trust_remote_code`: Required for some models like SantaCoder

#### Generation Options
- `--temperature`: Controls randomness in generation (higher = more diverse)
- `--max_length_generation`: Maximum generated sequence length
- `--do_sample`: Enable sampling-based generation (vs greedy)
- `--top_p`: Top-p (nucleus) sampling parameter

#### Output Options
- `--metric_output_path`: Where to save evaluation results
- `--save_generations_path`: Where to save generations
- `--save_references`: Whether to save reference solutions

Sources: [main.py:39-213]()

## Docker for Secure Execution

For secure code execution, especially with multiple programming languages, use the provided Docker containers:

```bash
# Pull the Docker image
docker pull ghcr.io/bigcode-project/evaluation-harness

# Run evaluation inside container
docker run -v $(pwd)/generations.json:/app/generations.json:ro -it evaluation-harness python3 main.py \
    --model <MODEL_NAME> \
    --tasks <TASK_NAME> \
    --load_generations_path /app/generations.json \
    --allow_code_execution \
    --n_samples 100
```

For MultiPL-E tasks that support multiple programming languages, use the `evaluation-harness-multiple` image.

Sources: [README.md:131-188]()

## System Architecture

The following diagram shows the key components of the evaluation harness and how they interact:

```mermaid
classDiagram
    class main{
        +parse_args()
        +main()
    }
    
    class Evaluator{
        -model
        -tokenizer
        -args
        +generate_text(task_name)
        +evaluate(task_name)
        +save_json_files(generations, references, paths)
    }
    
    class Task{
        +DATASET_PATH
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    class CodeExecutor{
        +check_correctness(code, timeout)
        +compute_code_eval(predictions, references)
    }
    
    class Model{
        +generate(...)
    }
    
    class TaskRegistry{
        +ALL_TASKS
    }
    
    main --> Evaluator: creates
    main --> Model: loads
    main --> TaskRegistry: uses
    Evaluator --> Task: loads from registry
    Evaluator --> Model: uses for generation
    Evaluator --> CodeExecutor: uses for evaluation
    Task --> CodeExecutor: defines execution rules
```

Sources: [main.py:215-411](), [bigcode_eval/tasks/mbppplus.py:28-75](), [bigcode_eval/tasks/humanevalplus.py:24-58](), [bigcode_eval/tasks/santacoder_fim.py:53-135]()

## Example: Evaluating HumanEval

Here's a complete example for evaluating a model on HumanEval, one of the most common benchmarks:

```bash
accelerate launch main.py \
  --model "bigcode/santacoder" \
  --tasks humaneval \
  --temperature 0.2 \
  --n_samples 200 \
  --batch_size 10 \
  --max_length_generation 512 \
  --precision fp16 \
  --allow_code_execution \
  --trust_remote_code \
  --save_generations \
  --metric_output_path "humaneval_results.json"
```

This will:
1. Load the SantaCoder model
2. Generate 200 solutions per HumanEval problem
3. Execute and evaluate the solutions
4. Save the results to "humaneval_results.json"
5. Save the generated code for later analysis

Sources: [docs/README.md:38-48]()

## Next Steps

After getting familiar with the basic usage, you might want to explore:

- [Task System](#2.2): Learn about how tasks are defined and implemented
- [Code Execution and Sandbox](#2.3): Details on how code is securely executed
- [Custom Task Creation](#4.3): How to create and integrate your own evaluation tasks

This quick start guide covers the essential functionality of the evaluation harness. For more detailed information on specific tasks or advanced features, refer to the other sections of the documentation.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigcode_eval/evaluator.py](bigcode_eval/evaluator.py)
- [bigcode_eval/generation.py](bigcode_eval/generation.py)
- [bigcode_eval/tasks/__init__.py](bigcode_eval/tasks/__init__.py)
- [bigcode_eval/tasks/studenteval.py](bigcode_eval/tasks/studenteval.py)
- [bigcode_eval/utils.py](bigcode_eval/utils.py)
- [main.py](main.py)

</details>



This document explains the fundamental architecture and design principles of the bigcode-evaluation-harness. It provides an overview of the main components, their responsibilities, and how they interact to enable code model evaluation.

For information on the complete evaluation pipeline, see [Evaluation Pipeline](#2.1). For details on how tasks are defined and organized, see [Task System](#2.2).

## System Overview

The bigcode-evaluation-harness follows a modular design with several key components working together to evaluate code generation models across various tasks.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Entry Point"
        Main["main.py"]
    end

    subgraph "Core Components"
        Evaluator["Evaluator"]
        Generation["Generation System"]
        TaskRegistry["Task Registry"]
    end

    subgraph "Data Processing"
        Tokenizer["Tokenizer"]
        TokenizedDataset["TokenizedDataset"]
    end

    subgraph "Execution"
        CodeExecution["Code Execution"]
    end

    Main --> |"creates"| Evaluator
    Main --> |"loads"| Model["HF Model"]
    Main --> |"loads"| Tokenizer
    
    Evaluator --> |"uses"| Generation
    Evaluator --> |"loads tasks from"| TaskRegistry
    Evaluator --> |"evaluates results"| CodeExecution
    
    Generation --> |"creates"| TokenizedDataset
    Generation --> |"uses"| Tokenizer
    Generation --> |"generates code"| GeneratedCode["Generated Code"]
    
    GeneratedCode --> |"tested by"| CodeExecution
    
    TaskRegistry --> |"provides"| Tasks["Task Implementations"]
    Tasks --> |"define"| Prompts["Task Prompts"]
    Tasks --> |"define"| References["Reference Solutions"]
    Tasks --> |"define"| Metrics["Evaluation Metrics"]
```

The architecture consists of several key components:

1. **Entry Point (`main.py`)**: Handles argument parsing, model loading, and orchestrates the evaluation process
2. **Evaluator**: Central component that manages the evaluation workflow
3. **Generation System**: Handles code generation with appropriate stopping criteria
4. **Task Registry**: Provides access to various evaluation tasks
5. **TokenizedDataset**: Manages prompt preparation and tokenization
6. **Code Execution**: Executes and evaluates generated code when needed

Sources: [main.py:1-414](), [bigcode_eval/evaluator.py:1-124](), [bigcode_eval/generation.py:1-159](), [bigcode_eval/tasks/__init__.py:1-50]()

### Component Interactions

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant Evaluator as "Evaluator"
    participant Task as "Task"
    participant Generation as "Generation System"
    participant Dataset as "TokenizedDataset"
    participant Model as "HF Model"
    participant Execution as "Code Execution"

    User->>Main: Run evaluation command
    Main->>Main: Parse arguments
    Main->>Model: Load model & tokenizer
    Main->>Evaluator: Create evaluator

    alt Generation & Evaluation Mode
        Evaluator->>Task: get_task(task_name)
        Task->>Evaluator: Return task instance
        Evaluator->>Generation: generate_text(task)
        Generation->>Dataset: Create tokenized dataset
        Generation->>Model: Generate code samples
        Model->>Generation: Return generated code
        Generation->>Evaluator: Return generated code
        Evaluator->>Task: process_results(generations, references)
        Task->>Execution: Execute code (if required)
        Execution->>Task: Return execution results
        Task->>Evaluator: Return evaluation metrics
        Evaluator->>Main: Return results
        Main->>User: Display and save results
    else Generation-Only Mode
        Evaluator->>Task: get_task(task_name)
        Task->>Evaluator: Return task instance
        Evaluator->>Generation: generate_text(task)
        Generation->>Dataset: Create tokenized dataset
        Generation->>Model: Generate code samples
        Model->>Generation: Return generated code
        Generation->>Evaluator: Return generated code
        Evaluator->>Main: Save generations
        Main->>User: Save generation files
    end
```

This sequence diagram illustrates the typical flow of execution through the system, showing how the components interact during the evaluation process.

Sources: [main.py:232-414](), [bigcode_eval/evaluator.py:43-108]()

## Key Components

### Evaluator

The `Evaluator` class is the central component that manages the evaluation workflow. It's responsible for:

1. Generating code based on task prompts
2. Evaluating generated code against reference solutions
3. Managing the execution environment for running code
4. Saving results to files

```mermaid
classDiagram
    class Evaluator {
        +model
        +tokenizer
        +args
        +allow_code_execution
        +__init__(accelerator, model, tokenizer, args)
        +generate_text(task_name, intermediate_generations)
        +evaluate(task_name, intermediate_generations)
        +save_json_files(generations, references, save_generations_path, save_references_path)
    }

    class Task {
        +requires_execution
        +stop_words
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }

    Evaluator --> Task: uses
```

The `Evaluator` initializes with a model, tokenizer, and configuration arguments. It uses these to generate code for tasks and evaluate the results. If code execution is required, it checks for explicit permission via the `allow_code_execution` flag due to security concerns.

Sources: [bigcode_eval/evaluator.py:30-124]()

### Generation System

The generation system is responsible for generating code from task prompts. It includes:

1. Functions for parallel generation of code
2. Custom stopping criteria for code generation
3. Tokenized dataset management

```mermaid
graph TD
    subgraph "Generation System"
        ParallelGenerations["parallel_generations()"]
        CompleteCode["complete_code()"]
        StoppingCriteria["StoppingCriteria"]
    end

    subgraph "Stopping Criteria"
        EndOfFunction["EndOfFunctionCriteria"]
        TooLongFunction["TooLongFunctionCriteria"]
    end

    subgraph "Data Processing"
        TokenizedDS["TokenizedDataset"]
        UpdateCodeGens["update_code_gens()"]
    end

    ParallelGenerations --> |"calls"| CompleteCode
    ParallelGenerations --> |"creates"| StoppingCriteria
    ParallelGenerations --> |"creates"| TokenizedDS
    
    StoppingCriteria --> EndOfFunction
    StoppingCriteria --> TooLongFunction
    
    CompleteCode --> |"updates"| UpdateCodeGens
    CompleteCode --> |"produces"| Generations["Code Generations"]
```

The generation system uses custom stopping criteria to determine when to stop generating code, such as when a function is complete or when the generation becomes too long.

Sources: [bigcode_eval/generation.py:13-159](), [bigcode_eval/utils.py:16-141](), [bigcode_eval/utils.py:224-418]()

### Task System

The task system defines the various evaluation tasks and their implementations. Each task provides:

1. Dataset loading and management
2. Prompt formatting
3. Reference solution handling
4. Evaluation metrics calculation

```mermaid
graph TD
    subgraph "Task Registry"
        TaskRegistry["TASK_REGISTRY"]
        GetTask["get_task()"]
    end

    subgraph "Task Categories"
        CodeGeneration["Code Generation Tasks"]
        CodeTranslation["Code Translation Tasks"]
        MathReasoning["Math & Reasoning Tasks"]
    end

    subgraph "Task Implementations"
        HumanEval["HumanEval"]
        MBPP["MBPP"]
        MultiPLE["MultiPL-E"]
        GSM["GSM"]
        Mercury["Mercury"]
        StudentEval["StudentEval"]
        OtherTasks["Other Tasks..."]
    end

    TaskRegistry --> |"contains"| GetTask
    TaskRegistry --> |"manages"| CodeGeneration
    TaskRegistry --> |"manages"| CodeTranslation
    TaskRegistry --> |"manages"| MathReasoning
    
    CodeGeneration --> HumanEval
    CodeGeneration --> MBPP
    CodeGeneration --> MultiPLE
    CodeGeneration --> Mercury
    CodeGeneration --> StudentEval
    
    MathReasoning --> GSM
    
    CodeTranslation --> OtherTasks
```

Tasks are registered in the `TASK_REGISTRY` and retrieved using the `get_task()` function, which instantiates the appropriate task class based on the task name.

Sources: [bigcode_eval/tasks/__init__.py:10-50](), [bigcode_eval/tasks/studenteval.py:89-177]()

## Data Flow

```mermaid
flowchart TD
    subgraph "Input Processing"
        Arguments["Command-line Arguments"]
        TaskSelection["Task Selection"]
        ModelLoading["Model & Tokenizer Loading"]
    end

    subgraph "Generation Phase"
        TaskPrompt["Task Prompt"]
        TokenizedPrompt["Tokenized Prompt"]
        ModelGeneration["Model Generation"]
        RawOutput["Raw Output"]
        PostprocessedOutput["Postprocessed Output"]
    end

    subgraph "Evaluation Phase"
        ReferenceCode["Reference Code/Tests"]
        CodeExecution["Code Execution"]
        ResultsCalculation["Results Calculation"]
        Metrics["Evaluation Metrics"]
    end

    subgraph "Output Phase"
        GenerationsSaving["Save Generations"]
        MetricsSaving["Save Metrics"]
        ResultsDisplay["Display Results"]
    end

    Arguments --> TaskSelection
    Arguments --> ModelLoading
    
    TaskSelection --> TaskPrompt
    TaskPrompt --> TokenizedPrompt
    TokenizedPrompt --> ModelGeneration
    ModelGeneration --> RawOutput
    RawOutput --> PostprocessedOutput
    
    TaskSelection --> ReferenceCode
    PostprocessedOutput --> CodeExecution
    ReferenceCode --> CodeExecution
    CodeExecution --> ResultsCalculation
    ResultsCalculation --> Metrics
    
    PostprocessedOutput --> GenerationsSaving
    Metrics --> MetricsSaving
    Metrics --> ResultsDisplay
```

This diagram illustrates the flow of data through the evaluation system, from input arguments to final results.

Sources: [main.py:232-414](), [bigcode_eval/evaluator.py:43-108](), [bigcode_eval/utils.py:224-418]()

## Key Design Principles

1. **Modularity**: The system is designed with clear separation of concerns, making it easy to extend with new tasks and models.

2. **Flexibility**: Supports multiple evaluation modes (generation-only, evaluation-only, or both) and various task types.

3. **Distributed Computation**: Uses the Accelerator framework for distributed model inference across multiple GPUs.

4. **Safety First**: Code execution is opt-in and requires explicit permission due to security concerns when executing generated code.

5. **Extensibility**: New tasks can be added by implementing the Task interface and registering in the task registry.

```mermaid
classDiagram
    class Task {
        <<interface>>
        +requires_execution: bool
        +stop_words: List[str]
        +get_dataset() Dataset
        +get_prompt(doc) str
        +get_reference(doc) Any
        +postprocess_generation(generation, idx) str
        +process_results(generations, references) Dict
    }

    class HumanEval {
        +DATASET_PATH: str
        +requires_execution: bool
        +stop_words: List[str]
        +get_dataset() Dataset
        +get_prompt(doc) str
        +get_reference(doc) Any
        +postprocess_generation(generation, idx) str
        +process_results(generations, references) Dict
    }

    class MBPP {
        +DATASET_PATH: str
        +requires_execution: bool
        +stop_words: List[str]
        +get_dataset() Dataset
        +get_prompt(doc) str
        +get_reference(doc) Any
        +postprocess_generation(generation, idx) str
        +process_results(generations, references) Dict
    }

    class StudentEval {
        +DATASET_PATH: str
        +requires_execution: bool
        +stop_words: List[str]
        +get_dataset() Dataset
        +get_prompt(doc) str
        +get_reference(doc) Any
        +postprocess_generation(generation, idx) str
        +process_results(generations, references) Dict
    }

    Task <|-- HumanEval
    Task <|-- MBPP
    Task <|-- StudentEval
```

This class diagram shows how specific tasks implement the common Task interface, providing task-specific implementations of the required methods.

Sources: [bigcode_eval/tasks/__init__.py:10-50](), [bigcode_eval/tasks/studenteval.py:89-177]()

## Configuration and Customization

The system is highly configurable through command-line arguments, with options for:

| Configuration Category | Description | Key Parameters |
|------------------------|-------------|---------------|
| Model Configuration | Control which model is loaded and how | `--model`, `--modeltype`, `--revision`, `--precision`, `--load_in_8bit`, `--load_in_4bit` |
| Task Selection | Specify which tasks to run | `--tasks`, `--limit`, `--limit_start` |
| Generation Settings | Control how code is generated | `--temperature`, `--top_p`, `--top_k`, `--max_length_generation` |
| Execution Control | Manage code execution | `--allow_code_execution`, `--generation_only` |
| Output Management | Control where results are saved | `--metric_output_path`, `--save_generations_path` |
| Performance Optimization | Optimize resource usage | `--batch_size`, `--max_memory_per_gpu` |

These configurations are parsed in the `parse_args()` function in `main.py` and passed to the `Evaluator` to control its behavior.

Sources: [main.py:39-213]()

## Conclusion

The bigcode-evaluation-harness follows a modular and extensible architecture designed to evaluate code generation models across a variety of tasks. The system separates concerns into distinct components: the entry point orchestrates the process, the evaluator manages the workflow, the generation system produces code, and tasks define the evaluation criteria.

This architecture allows for easy extension with new tasks and models while providing flexibility in how evaluations are performed. The system also prioritizes safety by requiring explicit permission for code execution.

---

# Page: Evaluation Pipeline

# Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigcode_eval/evaluator.py](bigcode_eval/evaluator.py)
- [bigcode_eval/generation.py](bigcode_eval/generation.py)
- [bigcode_eval/utils.py](bigcode_eval/utils.py)
- [main.py](main.py)

</details>



The evaluation pipeline is the core workflow for assessing code generation models within the bigcode-evaluation-harness framework. This document details the end-to-end process from model loading and task selection through code generation to metrics calculation and results handling.

For information about specific tasks and benchmarks, see [Supported Tasks](#3). For information about the sandbox that enables secure code execution, see [Code Execution and Sandbox](#2.3).

## Pipeline Overview

The evaluation pipeline supports three primary modes of operation:
1. **Combined Generation and Evaluation**: Generate code using a model and evaluate it
2. **Generation-Only**: Generate code using a model but don't evaluate it
3. **Evaluation-Only**: Evaluate previously generated code without running a model

```mermaid
graph TD
    User(["User"]) --> |"Command Line Arguments"| Main["main.py"]
    Main --> |"creates"| Evaluator["Evaluator"]
    Main --> |"loads"| ModelAndTokenizer["Model & Tokenizer"]
    ModelAndTokenizer --> |"used by"| Evaluator
    
    Evaluator --> |"loads"| Task["Task"]
    Task --> |"provides"| Dataset["Dataset"]
    Dataset --> |"converted to"| TokenizedDS["TokenizedDataset"]
    
    Evaluator --> |"calls"| GenerateCode["generate_text()"]
    Evaluator --> |"calls"| EvaluateCode["evaluate()"]
    
    GenerateCode --> |"uses"| ParallelGen["parallel_generations()"]
    ParallelGen --> |"uses"| CompleteCode["complete_code()"]
    
    CompleteCode --> |"produces"| Generations["Code Generations"]
    Generations --> |"processed by"| Task
    Task --> |"calculates"| Metrics["Evaluation Metrics"]
    Metrics --> |"returned to"| Main
    Main --> |"saves"| Results["Results JSON"]
```

Sources: [main.py:232-414](), [bigcode_eval/evaluator.py:30-36](), [bigcode_eval/evaluator.py:90-108]()

## Pipeline Execution Flow

The diagram below illustrates the detailed execution flow of the evaluation pipeline, showing how user arguments control the operation mode and how data flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant Main as main.py
    participant Evaluator
    participant Task
    participant Model
    participant GenerationUtils as generation.py/utils.py
    
    User->>Main: Execute with arguments
    Main->>Main: Parse arguments
    
    alt No load_generations_path (Generate + Evaluate)
        Main->>Main: Load model & tokenizer
        Main->>Evaluator: Create evaluator with model
        loop For each task
            alt generation_only = True
                Evaluator->>Task: get_task(task_name)
                Evaluator->>Task: get_dataset()
                Evaluator->>GenerationUtils: generate_text()
                GenerationUtils->>GenerationUtils: parallel_generations()
                GenerationUtils->>GenerationUtils: TokenizedDataset creation
                GenerationUtils->>GenerationUtils: complete_code()
                GenerationUtils-->>Evaluator: Return generations
                Evaluator->>Main: Return generations only
                Main->>Main: Save generations to file
            else generation_only = False
                Evaluator->>Evaluator: evaluate()
                Evaluator->>GenerationUtils: generate_text()
                GenerationUtils-->>Evaluator: Return generations and references
                alt allow_code_execution = True and requires_execution = True
                    Evaluator->>Evaluator: Enable code execution
                end
                Evaluator->>Task: process_results(generations, references)
                Task-->>Evaluator: Return metrics
                Evaluator->>Main: Return evaluation results
            end
        end
        
    else With load_generations_path (Evaluate Only)
        Main->>Evaluator: Create evaluator without model
        loop For each task
            Evaluator->>Task: get_task(task_name)
            Evaluator->>Evaluator: evaluate() with loaded generations
            Evaluator->>Task: process_results(generations, references)
            Task-->>Evaluator: Return metrics
            Evaluator->>Main: Return evaluation results
        end
    end
    
    Main->>Main: Save results to metric_output_path
    Main->>User: Return evaluation results
```

Sources: [main.py:232-414](), [bigcode_eval/evaluator.py:43-88](), [bigcode_eval/evaluator.py:90-108]()

## Component Architecture

The evaluation pipeline consists of several key components that work together:

```mermaid
classDiagram
    class Evaluator {
        -model
        -tokenizer
        -args
        -metric_output_path
        -allow_code_execution
        +generate_text(task_name)
        +evaluate(task_name)
        +save_json_files(generations, references, paths)
    }
    
    class TokenizedDataset {
        -task
        -dataset
        -tokenizer
        -max_length
        -instruction_tokens
        +__iter__()
    }
    
    class ParallelGenerations {
        <<function>>
        +setup generation parameters
        +create TokenizedDataset
        +call complete_code()
    }
    
    class CompleteCode {
        <<function>>
        +process batches
        +generate tokens
        +decode and postprocess
    }
    
    class Task {
        +requires_execution
        +get_dataset()
        +get_prompt()
        +postprocess_generation()
        +process_results()
    }
    
    class StoppingCriteria {
        +EndOfFunctionCriteria
        +TooLongFunctionCriteria
    }
    
    Evaluator --> ParallelGenerations: calls
    Evaluator --> Task: loads
    ParallelGenerations --> TokenizedDataset: creates
    ParallelGenerations --> CompleteCode: calls
    CompleteCode --> StoppingCriteria: uses
```

Sources: [bigcode_eval/evaluator.py:30-36](), [bigcode_eval/utils.py:16-174](), [bigcode_eval/generation.py:42-159]()

## Configuration Parameters

The evaluation pipeline accepts numerous configuration parameters that control its behavior:

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| Model Configuration | `--model`, `--modeltype`, `--revision`, `--precision` | Control which model to load and how |
| Task Selection | `--tasks` | Specify which tasks to evaluate on |
| Generation Control | `--batch_size`, `--max_length_generation`, `--temperature`, `--top_p`, `--top_k` | Control the generation process |
| Data Handling | `--limit`, `--limit_start` | Control how many samples to evaluate |
| Operation Mode | `--generation_only`, `--load_generations_path`, `--allow_code_execution` | Determine the operation mode |
| Output Control | `--save_generations`, `--metric_output_path` | Control where outputs are saved |

Sources: [main.py:39-213]()

## Data Flow

The following diagram illustrates how data flows through the evaluation pipeline:

```mermaid
flowchart TD
    A["User Input\n(CLI Args)"] --> B["Task Selection"]
    
    B --> C["Dataset Loading"]
    C --> D["Prompt Creation"]
    D --> E["Tokenization"]
    
    E --> F["Model Input\nPreparation"]
    F --> G["Model Inference"]
    G --> H["Generated Tokens"]
    
    H --> I["Token Decoding"]
    I --> J["Postprocessing"]
    
    subgraph "Mode-Dependent Steps"
        J --> K{"Evaluation\nRequired?"}
        K -->|"Yes"| L["Code Execution"]
        K -->|"No"| N["Save Generations"]
        L --> M["Metric\nCalculation"]
        M --> O["Results JSON"]
    end
```

Sources: [bigcode_eval/utils.py:224-418](), [bigcode_eval/evaluator.py:43-88](), [bigcode_eval/evaluator.py:90-108]()

## Generation Process

Code generation is handled by the `generate_text` method in the `Evaluator` class, which calls the `parallel_generations` function to efficiently generate code across multiple devices:

```mermaid
flowchart TD
    A["generate_text(task_name)"] --> B["Get task and dataset"]
    B --> C["Set n_tasks based on limit/limit_start"]
    C --> D{"Check for intermediate_generations"}
    D -->|"Present"| E["Use existing generations"]
    D -->|"Not present"| F["Start from scratch"]
    
    E --> G["parallel_generations()"]
    F --> G
    
    G --> H["Configure generation parameters"]
    H --> I["Set up stopping criteria"]
    I --> J["Create TokenizedDataset"]
    J --> K["DataLoader preparation"]
    
    K --> L["complete_code()"]
    L --> M["Process batches"]
    M --> N["Generate tokens"]
    N --> O["Decode tokens"]
    O --> P["Postprocess generations"]
    P --> Q["Return generations and references"]
```

Sources: [bigcode_eval/evaluator.py:43-88](), [bigcode_eval/generation.py:42-159](), [bigcode_eval/utils.py:224-368]()

### Generation Parameters and Stopping Criteria

The generation process uses the following configurable stopping criteria:

1. **EndOfFunctionCriteria**: Stops generation when stop words are detected in the output
2. **TooLongFunctionCriteria**: Stops generation when the output exceeds a certain length multiplier

These criteria help ensure that generations are complete and reasonable in length.

Sources: [bigcode_eval/generation.py:13-40]()

## Evaluation Process

The evaluation process is handled by the `evaluate` method in the `Evaluator` class:

```mermaid
flowchart TD
    A["evaluate(task_name)"] --> B["Get task"]
    B --> C{"Task requires execution?"}
    C -->|"Yes"| D{"allow_code_execution?"}
    D -->|"No"| E["Raise warning"]
    D -->|"Yes"| F["Enable execution"]
    C -->|"No"| F
    
    F --> G["generate_text() or load generations"]
    G --> H["Save generations if needed"]
    
    H --> I["Process results"]
    I --> J["Return metrics"]
```

Sources: [bigcode_eval/evaluator.py:90-108]()

## Key Implementation Details

### TokenizedDataset

The `TokenizedDataset` class is responsible for:
1. Tokenizing prompts from the task dataset
2. Handling different prompt formats (normal, infill, instruction)
3. Providing batched data to the model

Sources: [bigcode_eval/utils.py:16-174]()

### Complete Code Function

The `complete_code` function:
1. Manages the generation loop across batches
2. Handles token generation and decoding
3. Processes generated code
4. Supports intermediate saving of generations

Sources: [bigcode_eval/utils.py:224-368]()

### Result Processing

After generation, the task's `process_results` method is called to:
1. Evaluate generated solutions
2. Calculate metrics (e.g., Pass@k)
3. Return structured results

The final results are saved to the path specified by `metric_output_path`.

Sources: [bigcode_eval/evaluator.py:90-108](), [main.py:402-410]()

## Example Workflow

A typical evaluation workflow follows these steps:

1. User invokes `main.py` with arguments like:
   ```
   python main.py --model "bigcode/model" --tasks "humaneval" --allow_code_execution --n_samples 200
   ```

2. The script loads the model and tokenizer, creates an `Evaluator` instance

3. For each task:
   - The evaluator loads the task and dataset
   - Prompts are created and tokenized
   - The model generates code samples
   - Generated code is post-processed
   - If allowed, the code is executed and evaluated

4. Results are saved to the specified output path

Sources: [main.py:232-414]()

## Advanced Features

### Intermediate Saving

The pipeline supports saving intermediate generations during the evaluation process using the `save_every_k_tasks` parameter, which is useful for long-running evaluations.

Sources: [bigcode_eval/generation.py:50-52](), [bigcode_eval/utils.py:237-354]()

### Multi-GPU Support

The evaluation pipeline leverages the Accelerate library for distributed evaluation across multiple GPUs:

```mermaid
flowchart TD
    A["Accelerator Setup"] --> B["Model Distribution"]
    B --> C["DataLoader Preparation"]
    C --> D["Parallel Generation"]
    D --> E["Gather Results"]
```

Sources: [main.py:242](), [bigcode_eval/generation.py:127-139]()

---

# Page: Task System

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigcode_eval/tasks/__init__.py](bigcode_eval/tasks/__init__.py)
- [bigcode_eval/tasks/codexglue_text_to_text.py](bigcode_eval/tasks/codexglue_text_to_text.py)
- [bigcode_eval/tasks/conala.py](bigcode_eval/tasks/conala.py)
- [bigcode_eval/tasks/concode.py](bigcode_eval/tasks/concode.py)
- [bigcode_eval/tasks/gsm.py](bigcode_eval/tasks/gsm.py)
- [bigcode_eval/tasks/studenteval.py](bigcode_eval/tasks/studenteval.py)
- [docs/guide.md](docs/guide.md)
- [templates/new_task.py](templates/new_task.py)

</details>



The Task System is the core component of the bigcode-evaluation-harness that defines how code generation benchmarks are implemented, registered, and executed within the framework. It provides a standardized interface for implementing evaluation tasks through a common abstraction layer while allowing flexibility in how each task processes prompts, generates code, and evaluates results.

For information about how tasks are integrated into the complete evaluation workflow, see [Evaluation Pipeline](#2.1).

## Task Architecture Overview

The Task System is built around a class hierarchy with a base `Task` class and various task implementations that extend it. Each task implements specific methods to handle dataset loading, prompt generation, reference solution extraction, and results processing.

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
    Task <|-- Conala
    Task <|-- Concode
    Task <|-- Gsm8k
    Task <|-- CodexglueTextToText
    Task <|-- StudentEval
    Task <|-- Mercury
    
    class HumanEval {
        +DATASET_PATH = "openai_humaneval"
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +process_results(generations, references)
    }
    
    class Conala {
        +DATASET_PATH = "neulab/conala"
        +fewshot_examples()
        +two_shot_prompt(entry, text, examples)
        +process_results(generations, references)
    }
    
    class Gsm8k {
        +DATASET_PATH = "gsm8k"
        +DATASET_NAME = "main"
        +POST_SCRIPT = "print(solution())"
        +few_shot_prompt(entry, text, examples)
    }
```

Sources: [bigcode_eval/tasks/__init__.py:4-34](), [templates/new_task.py:10-89]()

## The Base Task Class

The `Task` class defines the interface that all tasks must implement. It serves as the backbone of the evaluation system, providing a consistent structure for task implementation.

### Core Methods

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `__init__` | Initialize task with configuration | `stop_words`, `requires_execution` | Task instance |
| `get_dataset` | Retrieve evaluation dataset | None | Dataset or iterable |
| `get_prompt` | Format input into model prompt | Document from dataset | String prompt |
| `get_reference` | Extract reference solution | Document from dataset | Reference string or object |
| `postprocess_generation` | Clean up model generation | Generation string, index | Processed string |
| `process_results` | Evaluate generated solutions | List of generations, list of references | Dictionary of metrics |

Sources: [templates/new_task.py:17-89]()

## Task Registry and Lookup System

The Task Registry is a centralized dictionary in `bigcode_eval/tasks/__init__.py` that maps task names to their corresponding task classes. This registry enables tasks to be retrieved by name when running evaluations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User"] -->|"requests 'humaneval'"| CLI["Command Line Interface"]
        CLI -->|"passes task_name='humaneval'"| Main["main.py"]
    end
    
    subgraph "Code Entity Space"
        Main -->|"get_task('humaneval')"| GetTask["get_task() function"]
        GetTask -->|"lookup"| Registry["TASK_REGISTRY dictionary"]
        Registry -->|"returns class"| HumanEvalClass["HumanEval class"]
        GetTask -->|"instantiates"| HumanEvalInstance["HumanEval instance"]
        HumanEvalInstance -->|"returned to"| Main
    end
```

The registry contains entries for all available tasks, created through direct class references or through `create_all_tasks()` functions that generate families of related tasks:

```python
TASK_REGISTRY = {
    **apps.create_all_tasks(),
    **codexglue_code_to_text.create_all_tasks(),
    # ... more task families
    "conala": conala.Conala,
    "mbpp": mbpp.MBPP,
    # ... more individual tasks
}
```

Sources: [bigcode_eval/tasks/__init__.py:10-34](), [bigcode_eval/tasks/__init__.py:39-50]()

## Task Data Flow

The data flow through a task follows a consistent pattern, from dataset loading to metric calculation:

```mermaid
flowchart TD
    LoadData["get_dataset()"] -->|"returns dataset"| Dataset["Task Dataset"]
    Dataset -->|"iterate through"| Doc["Document"]
    Doc -->|"formatted by"| GetPrompt["get_prompt(doc)"]
    GetPrompt -->|"creates"| Prompt["Prompt for LM"]
    Prompt -->|"sent to"| Model["Language Model"]
    Model -->|"produces"| RawGeneration["Raw Generation"]
    RawGeneration -->|"cleaned by"| PostProcess["postprocess_generation()"]
    PostProcess -->|"yields"| CleanGeneration["Clean Generation"]
    
    Doc -->|"reference extracted by"| GetRef["get_reference(doc)"]
    GetRef -->|"produces"| Reference["Reference Solution"]
    
    CleanGeneration -->|"collected into"| Generations["List of Generations"]
    Reference -->|"collected into"| References["List of References"]
    
    Generations -->|"evaluated by"| ProcessResults["process_results()"]
    References -->|"compared in"| ProcessResults
    ProcessResults -->|"calculates"| Metrics["Evaluation Metrics"]
```

Sources: [templates/new_task.py:34-89](), [bigcode_eval/tasks/gsm.py:99-186]()

## Task Categories and Examples

The Task System supports various types of code-related evaluation tasks:

### Code Generation Tasks

Tasks like HumanEval and MBPP focus on generating code that solves a given problem and passes unit tests.

Example from MBPP task:
```python
def get_prompt(self, doc):
    return doc["text"]

def get_reference(self, doc):
    return {"body": doc["code"], "test": doc["test"]}

def process_results(self, generations, references):
    code_metric = load("code_eval")
    results = code_metric.compute(references=references, predictions=generations)
    return results
```

### Text-to-Code Tasks

Tasks like Conala and Concode transform natural language descriptions into executable code.

```mermaid
sequenceDiagram
    participant UserRequest as "Natural Language Request"
    participant Task as "Text-to-Code Task"
    participant Model as "Language Model"
    participant Evaluation as "BLEU Evaluation"
    
    UserRequest->>Task: "Sort a list in descending order"
    Task->>Task: Format into prompt with examples
    Task->>Model: Send formatted prompt
    Model->>Task: Generate code: "sorted(lst, reverse=True)"
    Task->>Task: Clean generation
    Task->>Evaluation: Compare with reference
    Evaluation->>Task: Calculate BLEU score
    Task->>UserRequest: Return evaluation metrics
```

Sources: [bigcode_eval/tasks/conala.py:30-108](), [bigcode_eval/tasks/concode.py:29-109]()

### Math Reasoning Tasks

Tasks like GSM8k use code as an intermediate representation for solving math problems:

```python
def get_prompt(self, doc):
    text = doc["question"]
    entry = f""
    examples = self.fewshot_examples()
    prompt = self.few_shot_prompt(entry, text, examples)
    return prompt

def process_results(self, generations, references):
    results = compute(
        references=references,
        predictions=generations,
        majority_voting=self.majority_voting,
    )
    return results
```

Sources: [bigcode_eval/tasks/gsm.py:74-186]()

## Task Creation Process

Adding a new task to the framework involves the following steps:

```mermaid
flowchart LR
    subgraph "Development Process"
        Create["Create new .py file\nin bigcode_eval/tasks/"]
        Implement["Implement Task class\nand required methods"]
        Import["Import task in\n__init__.py"]
        Register["Register in\nTASK_REGISTRY"]
    end
    
    subgraph "Execution Process"
        Register -->|"enables"| GetTask["get_task() function\ncan retrieve task"]
        GetTask -->|"creates"| Instance["Task instance"]
        Instance -->|"used by"| Evaluator["Evaluator"]
    end
    
    Create --> Implement --> Import --> Register
```

1. Copy the template from `templates/new_task.py` to `bigcode_eval/tasks/<task_name>.py`
2. Define your task class extending `Task`
3. Implement all required methods
4. Import the task in `bigcode_eval/tasks/__init__.py`
5. Add the task to the `TASK_REGISTRY` dictionary

Sources: [docs/guide.md:1-149](), [templates/new_task.py:1-89]()

## Task Execution Requirements

Tasks can specify whether they require code execution for evaluation through the `requires_execution` parameter in their constructor. This informs the evaluator whether it needs to set up a secure execution environment for the generated code.

```python
def __init__(self):
    super().__init__(
        stop_words=["\n"],
        requires_execution=True,  # This task requires code execution
    )
```

For details on how code execution is handled, see [Code Execution and Sandbox](#2.3).

Sources: [bigcode_eval/tasks/gsm.py:81-97](), [templates/new_task.py:26-32]()

## Few-Shot Examples in Tasks

Many tasks in the framework leverage few-shot learning by including example problems and solutions in the prompts. The framework provides a standardized approach for loading and incorporating few-shot examples:

```mermaid
flowchart TD
    Task["Task Implementation"] -->|"calls"| FewShot["fewshot_examples()"]
    FewShot -->|"loads from"| JSON["JSON file in\nfew_shot_examples/"]
    FewShot -->|"returns"| Examples["Few-shot Examples"]
    Examples -->|"used in"| Prompt["get_prompt(doc)"]
    Prompt -->|"creates"| FormattedPrompt["Formatted Prompt\nwith Examples"]
```

Example implementation:
```python
def fewshot_examples(self):
    with open(
        "bigcode_eval/tasks/few_shot_examples/conala_few_shot_prompts.json", "r"
    ) as file:
        examples = json.load(file)
    return examples

def get_prompt(self, doc):
    examples = self.fewshot_examples()
    text = doc["nl"].split("concode_field_sep")[0].strip()
    prompt = self.two_shot_prompt(entry, text, examples)
    return prompt
```

Sources: [bigcode_eval/tasks/conala.py:49-78](), [bigcode_eval/tasks/gsm.py:105-131]()

## Conclusion

The Task System provides a flexible yet standardized framework for implementing and running code evaluation benchmarks. By abstracting common functionality through the base `Task` class while allowing task-specific implementations, the system supports a wide range of evaluation scenarios, from straightforward code generation to complex reasoning tasks.

For information on implementing custom tasks, see [Custom Task Creation](#4.3).

---

# Page: Code Execution and Sandbox

# Code Execution and Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigcode_eval/tasks/custom_metrics/beyond_eval.py](bigcode_eval/tasks/custom_metrics/beyond_eval.py)
- [bigcode_eval/tasks/custom_metrics/code_eval.py](bigcode_eval/tasks/custom_metrics/code_eval.py)
- [bigcode_eval/tasks/custom_metrics/execute.py](bigcode_eval/tasks/custom_metrics/execute.py)
- [bigcode_eval/tasks/instruct_wizard_humaneval.py](bigcode_eval/tasks/instruct_wizard_humaneval.py)
- [bigcode_eval/tasks/parity.py](bigcode_eval/tasks/parity.py)
- [bigcode_eval/tasks/quixbugs.py](bigcode_eval/tasks/quixbugs.py)

</details>



## Purpose and Scope

This document details the code execution and sandboxing system within the bigcode-evaluation-harness framework. The system provides secure and controlled environments for executing model-generated code during evaluation, ensuring that potentially unsafe code doesn't harm the host system while still allowing for proper assessment of code functionality.

For information about the overall evaluation pipeline, see [Evaluation Pipeline](#2.1). For details on how specific tasks implement their evaluations, see [Supported Tasks](#3).

Sources: [bigcode_eval/tasks/custom_metrics/execute.py:15-17](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:3-5]()

## Sandbox Architecture

The evaluation harness includes multiple sandboxing implementations optimized for different use cases, all sharing a common approach to secure code execution.

```mermaid
classDiagram
    class "Sandbox Core Components" {
        +time_limit()
        +swallow_io()
        +create_tempdir()
        +chdir()
        +reliability_guard()
        +unsafe_execute()
    }
    
    class "ExecuteSandbox" {
        +check_correctness()
        +unsafe_execute()
    }
    
    class "BeyondEvalSandbox" {
        +run_sample()
        +run_samples()
        +unsafe_execute()
    }
    
    class "SecurityFeatures" {
        -TimeoutManagement
        -IORedirection
        -TempDirIsolation
        -ResourceLimitation
        -SystemCallDisabling
    }
    
    class "MetricsCalculation" {
        +compute_code_eval()
        +estimate_pass_at_k()
        +compute_beyond_eval()
    }
    
    "Sandbox Core Components" --> "SecurityFeatures" : implements
    "ExecuteSandbox" --|> "Sandbox Core Components" : extends
    "BeyondEvalSandbox" --|> "Sandbox Core Components" : extends
    "ExecuteSandbox" --> "MetricsCalculation" : provides results to
    "BeyondEvalSandbox" --> "MetricsCalculation" : provides results to
```

Sources: [bigcode_eval/tasks/custom_metrics/execute.py:28-56](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:59-299]()

## Code Execution Workflow

The following sequence diagram illustrates how code is executed and evaluated within the sandbox environment:

```mermaid
sequenceDiagram
    participant "Task" as T
    participant "Evaluator" as E
    participant "CodeExecutor" as C
    participant "Sandbox" as S
    participant "GeneratedCode" as G
    
    T->>E: process_results(generations, references)
    E->>C: compute_code_eval(predictions, references)
    
    loop For each test case
        C->>S: check_correctness(code, timeout)
        S->>S: Create isolated environment
        S->>S: Apply reliability_guard()
        S->>G: Execute with swallow_io()
        S->>S: Apply time_limit()
        G-->>S: Execution result
        S-->>C: Return status (passed/failed/timeout)
    end
    
    C->>C: Calculate metrics (pass@k)
    C-->>E: Return evaluation results
    E-->>T: Return processed results
```

Sources: [bigcode_eval/tasks/custom_metrics/code_eval.py:129-171](), [bigcode_eval/tasks/custom_metrics/execute.py:28-56]()

## Sandbox Security Features

The sandbox implements several security measures to prevent potentially malicious code from harming the host system:

### 1. Resource Limitations

```mermaid
flowchart TD
    Start["Sandbox Execution Start"] --> ResourceGuard["reliability_guard()"]
    ResourceGuard --> MemLimit["Memory Limits\n(RLIMIT_AS, RLIMIT_DATA)"]
    ResourceGuard --> DisableBuiltins["Disable Builtins\n(exit, quit)"]
    ResourceGuard --> DisableSysCalls["Disable System Calls\n(os.kill, os.system, etc.)"]
    ResourceGuard --> DisableModules["Block Dangerous Modules\n(resource, psutil, etc.)"]
    ResourceGuard --> SetEnv["Set Environment Variables\n(OMP_NUM_THREADS=1)"]
    
    MemLimit --> ExecuteCode["Execute Code in\nControlled Environment"]
    DisableBuiltins --> ExecuteCode
    DisableSysCalls --> ExecuteCode
    DisableModules --> ExecuteCode
    SetEnv --> ExecuteCode
    
    ExecuteCode --> RestoreEnv["Restore Environment\n(Cleanup)"]
    RestoreEnv --> End["End Execution"]
```

Sources: [bigcode_eval/tasks/custom_metrics/execute.py:158-236](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:105-178]()

### 2. Execution Control Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Time Limit | Context manager with signal handling | Prevents infinite loops |
| I/O Redirection | Redirects stdin/stdout/stderr | Prevents direct user interaction |
| Temporary Directory | Creates isolated directory for execution | Prevents filesystem access outside sandbox |
| Exception Handling | Catches and processes all exceptions | Ensures graceful failure and reporting |
| Process Isolation | Runs in separate process | Allows forceful termination if needed |

Sources: [bigcode_eval/tasks/custom_metrics/execute.py:89-100](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:61-72](), [bigcode_eval/tasks/custom_metrics/execute.py:103-108]()

## Key Implementation Details

### The Core Sandbox Pattern

Both sandbox implementations follow a similar pattern:

1. Create a temporary isolated directory
2. Apply security restrictions through `reliability_guard()`
3. Execute the code with controlled I/O and resource limits
4. Catch and handle exceptions appropriately
5. Clean up the environment

The most critical component is the `reliability_guard()` function which disables potentially harmful system calls:

```mermaid
classDiagram
    class "reliability_guard" {
        +Disable destructive system calls
        +Block dangerous modules
        +Set resource limits
        +Disable help functions
    }
    
    class "DisabledBuiltins" {
        exit = None
        quit = None
        help = None
    }
    
    class "DisabledSystemCalls" {
        os.kill = None
        os.system = None
        os.remove = None
        subprocess.Popen = None
        shutil.rmtree = None
        [Many others...]
    }
    
    class "BlockedModules" {
        sys.modules['ipdb'] = None
        sys.modules['joblib'] = None
        sys.modules['resource'] = None
        sys.modules['psutil'] = None
    }
    
    "reliability_guard" --> "DisabledBuiltins" : disables
    "reliability_guard" --> "DisabledSystemCalls" : nullifies
    "reliability_guard" --> "BlockedModules" : blocks
```

Sources: [bigcode_eval/tasks/custom_metrics/execute.py:158-236](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:105-178]()

### Running Code and Collecting Results

The system provides multiple methods for running code samples based on the evaluation needs:

1. `check_correctness()` - For basic pass/fail evaluation
2. `run_sample()` - For performance-focused evaluations (Mercury benchmark)
3. `run_samples()` - For parallel execution of multiple samples

### Warning System

The sandbox includes explicit warnings about the risks of executing untrusted code:

```
WARNING
This function is NOT a security sandbox. Untrusted code, including, model-
generated code, should not be blindly executed outside of one. See the
Codex paper for more information about OpenAI's code sandbox, and proceed
with caution.
```

Sources: [bigcode_eval/tasks/custom_metrics/code_eval.py:84-105](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:107-112]()

## Integration with the Task System

The sandbox integrates with the task system through the `process_results()` method implemented by each task:

```mermaid
flowchart TD
    subgraph "Task System"
        HumanEval["HumanEvalWizardCoder Task"]
        QuixBugs["QuixBugs Task"]
        Parity["Parity Task"]
        Mercury["Mercury Task"]
        ProcessResults["process_results()"]
    end
    
    subgraph "Sandbox System"
        ComputeMetrics["compute_code_eval()/compute_beyond_eval()"]
        CheckCorrectness["check_correctness()"]
        RunSample["run_sample()"]
        UnsafeExecute["unsafe_execute()"]
    end
    
    HumanEval --> ProcessResults
    QuixBugs --> ProcessResults
    Parity --> ProcessResults
    Mercury --> ProcessResults
    
    ProcessResults --> ComputeMetrics
    ComputeMetrics --> CheckCorrectness
    ComputeMetrics --> RunSample
    CheckCorrectness --> UnsafeExecute
    RunSample --> UnsafeExecute
    
    UnsafeExecute --> Results["Evaluation Results"]
```

Sources: [bigcode_eval/tasks/instruct_wizard_humaneval.py:109-121](), [bigcode_eval/tasks/quixbugs.py:121-133](), [bigcode_eval/tasks/parity.py:134-139]()

## Metrics Calculation

The sandbox execution results are used to calculate various metrics:

### 1. Pass@k

The standard metric for code correctness, calculated using the `estimate_pass_at_k()` function:

```mermaid
flowchart LR
    Results["Execution Results"] --> Count["Count correct solutions"]
    Count --> Estimate["estimate_pass_at_k(num_samples, num_correct, k)"]
    Estimate --> PassAtK["Pass@k Metric"]
```

Sources: [bigcode_eval/tasks/custom_metrics/code_eval.py:174-189]()

### 2. Beyond@k (Mercury Benchmark)

A specialized metric for code efficiency evaluation used in the Mercury benchmark:

```mermaid
flowchart LR
    Results["Execution Results"] --> Runtime["Measure runtimes"]
    Runtime --> Beyond["calculate beyond@k\n(efficiency metric)"]
    Beyond --> BeyondAtK["Beyond@k Metric"]
```

Sources: [bigcode_eval/tasks/custom_metrics/beyond_eval.py:317-338]()

## Usage Considerations

### Security Warning

The sandboxing mechanisms provided in this codebase are not meant to be fully secure against determined attackers. They are designed to prevent accidental harm and provide isolation for evaluation purposes. The system requires explicit user consent (via environment variable) to execute code:

```
HF_ALLOW_CODE_EVAL="1"
```

Sources: [bigcode_eval/tasks/custom_metrics/code_eval.py:84-105]()

### Operating System Compatibility

Some sandbox features rely on Unix-specific functionality and may not work on all platforms:

```python
if os.name == "nt":  # Windows
    raise NotImplementedError("This metric is currently not supported on Windows.")
```

Sources: [bigcode_eval/tasks/custom_metrics/code_eval.py:135-136]()

## Conclusion

The Code Execution and Sandbox system provides a critical component of the bigcode-evaluation-harness, enabling secure evaluation of model-generated code. While inspired by OpenAI's implementation for the HumanEval benchmark, it has been extended to support various evaluation tasks and metrics, particularly for efficiency evaluation in the Mercury benchmark.

The system balances the need for a controlled execution environment with the flexibility required for diverse evaluation scenarios, while maintaining appropriate security warnings for users.

---

# Page: Supported Tasks

# Supported Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bigcode_eval/tasks/__init__.py](bigcode_eval/tasks/__init__.py)
- [bigcode_eval/tasks/humanevalplus.py](bigcode_eval/tasks/humanevalplus.py)
- [bigcode_eval/tasks/mbppplus.py](bigcode_eval/tasks/mbppplus.py)
- [bigcode_eval/tasks/santacoder_fim.py](bigcode_eval/tasks/santacoder_fim.py)
- [bigcode_eval/tasks/studenteval.py](bigcode_eval/tasks/studenteval.py)
- [docs/README.md](docs/README.md)

</details>



This page provides a comprehensive overview of the evaluation tasks and benchmarks included in the bigcode-evaluation-harness framework. It covers the different types of tasks supported, their characteristics, and evaluation methodologies. For information about how to implement new tasks, please see [Custom Task Creation](#4.3).

## Task Ecosystem Overview

The evaluation harness supports a diverse set of tasks for assessing code generation models across various dimensions:

```mermaid
graph TD
    TaskRegistry["Task Registry"] --> |"defines interface"| BaseTask{"Task Base Class"}
    
    BaseTask --> HumanEval
    BaseTask --> MultiPLE
    BaseTask --> MBPP
    BaseTask --> Mercury
    BaseTask --> SantaCoderFIM
    BaseTask --> GSM
    BaseTask --> PAL
    BaseTask --> CodeToText
    BaseTask --> TextToCode
    
    subgraph "Code Generation with Unit Tests"
        HumanEval --> HumanEvalPlus
        HumanEval --> InstructHumanEval
        MBPP --> MBPPPlus
        MultiPLE["MultiPL-E"]
        Mercury
        APPS
        DS1000["DS-1000"]
        StudentEval
    end
    
    subgraph "Code Generation without Unit Tests"
        SantaCoderFIM
        CoNaLa
        Concode
    end
    
    subgraph "Math and Reasoning"
        GSM["GSM8K"]
        PAL["Program-aided Language Models"]
        GSM --> GSMHard
    end
    
    subgraph "Translation Tasks"
        CodeToText
        TextToCode
    end
    
    subgraph "Evaluation Metrics"
        PassK["Pass@k"]
        BLEU
        ExactMatch
        Efficiency
    end
    
    HumanEval -.-> PassK
    MBPP -.-> PassK
    MultiPLE -.-> PassK
    Mercury -.-> Efficiency
    SantaCoderFIM -.-> ExactMatch
    CoNaLa -.-> BLEU
    Concode -.-> BLEU
    CodeToText -.-> BLEU
```

Sources: [README.md:18-42](), [docs/README.md:29-405]()

## Task Implementation and Registration

All tasks in the evaluation harness are implemented as classes that inherit from a base `Task` class. This class defines the interface that all tasks must implement:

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
    
    class HumanEval {
        +DATASET_PATH: str
        +strip_prompt: bool
        +k: list
        +get_prompt(doc)
        +get_reference(doc)
        +process_results(generations, references)
    }
    
    class MBPP {
        +DATASET_PATH: str
        +prompt_type: str
        +include_solution: bool
        +get_prompt(doc)
        +get_reference(doc)
        +process_results(generations, references)
    }
    
    class SantaCoderFIM {
        +DATASET_PATH: str
        +fim_prefix: str
        +fim_middle: str
        +fim_suffix: str
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    Task <|-- HumanEval
    Task <|-- MBPP
    Task <|-- SantaCoderFIM
```

Tasks are registered in a central registry to make them available for evaluation:

```python
TASK_REGISTRY = {
    **apps.create_all_tasks(),
    **humaneval.create_all_tasks(),
    **humanevalplus.create_all_tasks(),
    **humanevalpack.create_all_tasks(),
    **multiple.create_all_tasks(),
    **santacoder_fim.create_all_tasks(),
    "mbpp": mbpp.MBPP,
    "mbppplus": mbppplus.MBPPPlus,
    "mercury": mercury.Mercury,
    # ... and many more
}
```

Sources: [bigcode_eval/tasks/__init__.py:10-34](), [bigcode_eval/tasks/santacoder_fim.py:23-27](), [bigcode_eval/tasks/humanevalplus.py:49-57]()

## Task Categories

The evaluation tasks can be grouped into the following categories:

### Code Generation Tasks with Unit Tests

These benchmarks evaluate functional correctness by executing generated code against test cases:

| Task | Description | Languages | Evaluation Metric |
|------|-------------|-----------|------------------|
| [HumanEval](https://huggingface.co/datasets/openai_humaneval) | 164 handwritten programming problems | Python | Pass@k |
| [HumanEval+](https://huggingface.co/datasets/evalplus/humanevalplus) | HumanEval with 80x more tests | Python | Pass@k |
| [HumanEvalPack](https://huggingface.co/datasets/bigcode/humanevalpack) | Extends HumanEval to 3 scenarios across 6 languages | Python, JavaScript, Java, Go, C++, Rust | Pass@k |
| [MBPP](https://huggingface.co/datasets/mbpp) | 1,000 crowd-sourced programming problems | Python | Pass@k |
| [MBPP+](https://huggingface.co/datasets/evalplus/mbppplus) | 399 MBPP problems with 35x more tests | Python | Pass@k |
| [MultiPL-E](https://github.com/nuprl/MultiPL-E) | HumanEval translated to multiple languages | 18 programming languages | Pass@k |
| [APPS](https://huggingface.co/datasets/codeparrot/apps) | 10,000 programming problems at varying difficulty | Python | Pass@k, Average Accuracy |
| [DS-1000](https://ds1000-code-gen.github.io/) | 1,000 data science questions | Python (7 libraries) | Pass@k |
| [Mercury](https://huggingface.co/datasets/Elfsong/Mercury) | 1,889 tasks evaluating computational efficiency | Python | Efficiency metrics |
| [StudentEval](https://huggingface.co/datasets/wellesley-easel/StudentEval) | 1,749 prompts by novice programmers | Python | Pass@k |

Sources: [README.md:28-33](), [docs/README.md:29-428]()

### Code Generation Tasks without Unit Tests

These benchmarks evaluate generated code using text-based metrics:

| Task | Description | Languages | Evaluation Metric |
|------|-------------|-----------|------------------|
| [SantaCoder-FIM](https://huggingface.co/datasets/bigcode/santacoder-fim-task) | 4,792 tasks for Fill-in-the-Middle capability | Python, JavaScript, Java | Exact Match |
| [CoNaLa](https://huggingface.co/datasets/neulab/conala) | Natural language to code generation | Python | BLEU |
| [Concode](https://huggingface.co/datasets/code_x_glue_tc_text_to_code) | Natural language to code generation | Java | BLEU |
| [Spider](https://huggingface.co/datasets/spider) | Text to SQL generation | SQL | BLEU |

Sources: [README.md:35-41](), [docs/README.md:429-472]()

### Documentation and Translation Tasks

These tasks involve generating documentation from code or vice versa:

| Task | Description | Languages | Evaluation Metric |
|------|-------------|-----------|------------------|
| [CodeXGLUE Code-to-Text](https://huggingface.co/datasets/code_x_glue_ct_code_to_text) | Generate documentation from code | Python, Go, Ruby, Java, JavaScript, PHP | BLEU |
| [CodeXGLUE Text-to-Text](https://huggingface.co/datasets/code_x_glue_tt_text_to_text) | Documentation translation | - | BLEU |

Sources: [README.md:34](), [docs/README.md:473-493]()

### Math and Reasoning Tasks

These tasks evaluate a model's ability to solve mathematical and reasoning problems:

| Task | Description | Evaluation Approach | Evaluation Metric |
|------|-------------|---------------------|------------------|
| [GSM8K](https://huggingface.co/datasets/gsm8k) | Grade school math problems | Code generation for solving math | Accuracy |
| [GSM-HARD](https://huggingface.co/datasets/reasoning-machines/gsm-hard) | GSM8K with larger numbers | Code generation for solving math | Accuracy |
| [PAL](https://github.com/reasoning-machines/pal) | Program-aided language models | Generate reasoning chains as code | Accuracy |

Sources: [README.md:33](), [docs/README.md:503-552]()

### Downstream Classification Tasks

These tasks evaluate code understanding through classification:

| Task | Description | Languages |
|------|-------------|-----------|
| [Java Complexity Prediction](https://huggingface.co/datasets/codeparrot/codecomplex) | Predict code complexity | Java |
| [Java Code Equivalence](https://huggingface.co/datasets/code_x_glue_cc_clone_detection_big_clone_bench) | Predict if two code snippets are equivalent | Java |
| [C Code Defect Prediction](https://huggingface.co/datasets/code_x_glue_cc_defect_detection) | Predict if code contains defects | C |

Sources: [README.md:37](), [docs/README.md:495-501]()

## Task Evaluation Flow

The evaluation process follows a standard flow for all tasks, with task-specific variations:

```mermaid
sequenceDiagram
    participant User
    participant Evaluator
    participant Task
    participant Model
    participant Sandbox
    
    User->>Evaluator: Specify task and model
    Evaluator->>Task: Load task
    Task-->>Evaluator: Task instance
    
    loop For each problem in dataset
        Evaluator->>Task: get_prompt(doc)
        Task-->>Evaluator: Prompt
        Evaluator->>Model: Generate code
        Model-->>Evaluator: Generated code
        Evaluator->>Task: postprocess_generation(generation, idx)
        Task-->>Evaluator: Processed generation
        
        alt Task requires execution
            Evaluator->>Sandbox: Execute code
            Sandbox-->>Evaluator: Execution results
        end
    end
    
    Evaluator->>Task: process_results(generations, references)
    Task-->>Evaluator: Evaluation metrics
    Evaluator->>User: Return results
```

Sources: [docs/README.md:20-27]()

## Example Usage

Here are examples of how to evaluate different task types:

### For HumanEval (Code generation with unit tests):

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --tasks humaneval \
  --temperature 0.2 \
  --n_samples 200 \
  --batch_size 10 \
  --allow_code_execution
```

### For SantaCoder-FIM (Code generation without unit tests):

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --tasks santacoder_fim \
  --temperature 0.2 \
  --n_samples 1 \
  --batch_size 1
```

### For PAL on GSM8K (Math reasoning):

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --tasks pal-gsm8k-greedy \
  --max_length_generation 2048 \
  --do_sample False \
  --n_samples 1 \
  --allow_code_execution
```

### For MultiPL-E (Multiple languages):

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --tasks multiple-py \
  --temperature 0.8 \
  --n_samples 200 \
  --batch_size 200 \
  --allow_code_execution
```

Sources: [README.md:88-104](), [docs/README.md:39-48](), [docs/README.md:525-536](), [docs/README.md:273-286]()

## Special Considerations

- Tasks that require code execution should be used with caution. Always use the `--allow_code_execution` flag explicitly.
- For secure code execution, especially for languages like bash in MultiPL-E, using Docker containers is recommended.
- Some models with custom code on the HF hub (like SantaCoder) require the `--trust_remote_code` flag.
- For math and reasoning tasks like GSM8K, a larger `max_length_generation` value (e.g., 2048) is recommended due to longer prompts.
- Some libraries (like DS-1000) have specific dependency requirements that must be installed separately.

Sources: [README.md:72-81](), [docs/README.md:20-27](), [docs/README.md:133-146](), [docs/README.md:552]()

---

# Page: HumanEval and MBPP

# HumanEval and MBPP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bigcode_eval/tasks/humaneval.py](bigcode_eval/tasks/humaneval.py)
- [bigcode_eval/tasks/humanevalplus.py](bigcode_eval/tasks/humanevalplus.py)
- [bigcode_eval/tasks/instruct_humaneval.py](bigcode_eval/tasks/instruct_humaneval.py)
- [bigcode_eval/tasks/mbpp.py](bigcode_eval/tasks/mbpp.py)
- [bigcode_eval/tasks/mbppplus.py](bigcode_eval/tasks/mbppplus.py)
- [bigcode_eval/tasks/santacoder_fim.py](bigcode_eval/tasks/santacoder_fim.py)
- [docs/README.md](docs/README.md)

</details>



This document provides detailed information about the HumanEval and MBPP benchmarks implemented in the bigcode-evaluation-harness, including their extended versions (HumanEval+ and MBPP+). These are fundamental Python code generation benchmarks that evaluate model performance using functional correctness through unit tests. For information about MultiPL-E (which extends HumanEval to other programming languages), see [MultiPL-E: Multiple Languages](#3.2).

## Benchmark Overview

HumanEval and MBPP are two of the most widely used benchmarks for evaluating code generation models. Both contain Python programming problems with accompanying unit tests that verify functional correctness of solutions.

```mermaid
graph LR
    subgraph "Code Generation Benchmarks"
        subgraph "Python Benchmarks"
            HumanEval["HumanEval - 164 handwritten problems"]
            MBPP["MBPP - 500 crowd-sourced problems"]
            HumanEvalPlus["HumanEval+ - Extended tests (80x)"]
            MBPPPlus["MBPP+ - Extended tests (35x)"]
            
            HumanEval --> HumanEvalPlus
            MBPP --> MBPPPlus
        end
    end
    
    subgraph "Evaluation Methodology"
        Pass@k["Pass@k Metric"]
    end
    
    HumanEval --> Pass@k
    MBPP --> Pass@k
    HumanEvalPlus --> Pass@k
    MBPPPlus --> Pass@k
```

Sources: [README.md:28-36](), [docs/README.md:30-38](), [docs/README.md:183-209]()

### Key Characteristics

| Benchmark | Size | Problem Type | Problem Source | Test Cases | Evaluation |
|-----------|------|--------------|----------------|------------|------------|
| HumanEval | 164 problems | Function implementation | Handwritten | Variable number | pass@k (k=1,10,100) |
| MBPP | 500 problems (test) | Function implementation | Crowd-sourced | 3 per problem | pass@k (k=1) |
| HumanEval+ | 164 problems | Same as HumanEval | Same as HumanEval | 80x more tests | pass@k (k=1,10,100) |
| MBPP+ | 399 problems | Same as MBPP | Subset of MBPP | 35x more tests | pass@k (k=1) |

Sources: [docs/README.md:32-38](), [docs/README.md:183-192](), [docs/README.md:209-217]()

## HumanEval Benchmark

HumanEval consists of 164 handwritten Python programming problems with a function signature, docstring, body, and several unit tests. It was created by OpenAI to ensure the problems were not included in the training data of code generation models.

```mermaid
classDiagram
    class HumanEvalProblem {
        prompt: str
        entry_point: str
        test: str
    }
    
    class GeneralHumanEval {
        +DATASET_PATH: str
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    HumanEvalProblem -- GeneralHumanEval : used by
```

Sources: [bigcode_eval/tasks/humaneval.py:42-105]()

### Dataset Structure

Each problem in HumanEval contains:
- A function signature with docstring (used as the prompt)
- The correct implementation (ground truth solution)
- Unit tests to verify the solution's correctness

Example of a HumanEval problem structure:

```mermaid
graph TD
    subgraph "HumanEval Problem"
        Prompt["Prompt: Function signature + docstring"]
        Solution["Solution: Correct implementation"]
        Tests["Tests: Unit tests"]
    end
    
    subgraph "Evaluation Harness Processing"
        GetPrompt["get_prompt()"]
        GetReference["get_reference()"]
        PostProcess["postprocess_generation()"]
        ProcessResults["process_results()"]
    end
    
    Prompt --> GetPrompt
    Tests --> GetReference
    GetPrompt --> |"Generate solutions"| PostProcess
    PostProcess --> |"Execute test cases"| ProcessResults
    GetReference --> ProcessResults
```

Sources: [bigcode_eval/tasks/humaneval.py:60-70](), [bigcode_eval/tasks/humaneval.py:71-75]()

### Prompting and Generation

For HumanEval, the model is given the function signature and docstring as a prompt in a zero-shot setting. The implementation uses the following approach:

1. The prompt is stripped of trailing whitespace (if `strip_prompt=True`)
2. The model generates completions for the function body
3. Generation stops when encountering specific stop words like "\nclass", "\ndef", etc.
4. Multiple solutions are generated per problem (typically n=200) for pass@k estimation

Sources: [bigcode_eval/tasks/humaneval.py:64-69](), [docs/README.md:34-37]()

### Evaluation Methodology

HumanEval uses the pass@k metric to evaluate model performance:

```mermaid
flowchart TD
    GenerateN["Generate n=200 solutions per problem"]
    ExecuteTest["Execute solutions with unit tests"]
    CountC["Count solutions that pass all tests (c)"]
    EstimatePass["Estimate pass@k = 1 - (1-c/n)^k"]
    
    GenerateN --> ExecuteTest
    ExecuteTest --> CountC
    CountC --> EstimatePass
    
    subgraph "Test Execution Environment"
        Timeout["Timeout: 3.0 seconds"]
        Sandbox["Sandboxed Execution"]
    end
    
    ExecuteTest --> Sandbox
```

Sources: [bigcode_eval/tasks/humaneval.py:90-105](), [docs/README.md:36-37]()

The evaluation process:
1. Generated code is post-processed to extract the solution
2. Solutions are executed with unit tests in a sandboxed environment
3. A solution passes if all tests complete successfully within the timeout
4. pass@k is calculated using the unbiased estimator from Chen et al.

### HumanEval+ Extension

HumanEval+ extends HumanEval with additional unit tests (80x more than the original) for each of the 164 problems. This provides a more rigorous evaluation of solution correctness.

Key differences from the original HumanEval:
- Uses the same problems but with many more test cases
- Recommended timeout is 20 seconds instead of 3 seconds due to the larger number of tests

Sources: [bigcode_eval/tasks/humanevalplus.py:25-39](), [docs/README.md:52-66]()

## MBPP Benchmark

MBPP (Mostly Basic Python Problems) consists of around 1,000 crowd-sourced Python programming problems designed to be solvable by entry-level programmers. The evaluation harness uses the test set which contains 500 problems (indices 11-511).

```mermaid
classDiagram
    class MBPPProblem {
        text: str
        test_list: list
    }
    
    class MBPP {
        +DATASET_PATH: str
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    MBPPProblem -- MBPP : used by
```

Sources: [bigcode_eval/tasks/mbpp.py:26-86]()

### Dataset Structure

Each problem in MBPP contains:
- A task description in English
- A code solution
- 3 automated test cases

Example of MBPP problem structure:

```mermaid
graph TD
    subgraph "MBPP Problem"
        Description["Description: Task in English"]
        Tests["Tests: 3 test cases"]
        Solution["Solution: Correct implementation"]
    end
    
    subgraph "Evaluation Harness Processing"
        GetPrompt["get_prompt()"]
        GetReference["get_reference()"]
        PostProcess["postprocess_generation()"]
        ProcessResults["process_results()"]
    end
    
    Description --> GetPrompt
    Tests --> GetPrompt
    Tests --> GetReference
    GetPrompt --> |"Generate solutions"| PostProcess
    PostProcess --> |"Execute test cases"| ProcessResults
    GetReference --> ProcessResults
```

Sources: [bigcode_eval/tasks/mbpp.py:39-60]()

### Prompting and Generation

For MBPP, the model is prompted using an InCoder-style format:

1. The prompt consists of the task description and one test example wrapped in triple quotes:
   ```
   """
   {description}
   {test_example}
   """
   ```
2. The model is expected to generate a solution that passes all test cases
3. Generation stops when encountering specific stop words
4. Multiple solutions are generated per problem (typically n=15) for pass@k estimation

Sources: [bigcode_eval/tasks/mbpp.py:48-56](), [docs/README.md:186-193]()

### Evaluation Methodology

MBPP uses the pass@k metric to evaluate model performance, but typically focuses on pass@1:

```mermaid
flowchart TD
    GenerateN["Generate n=15 solutions per problem"]
    ExecuteTest["Execute solutions with test cases"]
    CountC["Count solutions that pass all tests (c)"]
    EstimatePass["Calculate pass@1"]
    
    GenerateN --> ExecuteTest
    ExecuteTest --> CountC
    CountC --> EstimatePass
    
    subgraph "Test Execution Environment"
        Timeout["Default Timeout"]
        Sandbox["Sandboxed Execution"]
    end
    
    ExecuteTest --> Sandbox
```

Sources: [bigcode_eval/tasks/mbpp.py:74-86](), [docs/README.md:192-193]()

The evaluation process is similar to HumanEval:
1. Generated code is post-processed to extract the solution
2. Solutions are executed with unit tests in a sandboxed environment
3. A solution passes if all test cases complete successfully

### MBPP+ Extension

MBPP+ extends a subset of MBPP with additional unit tests (35x more than the original). It includes 399 tasks selected from the sanitized MBPP dataset.

Key differences from the original MBPP:
- Only includes 399 tasks (subset of the original 500 evaluation tasks)
- Has significantly more test cases for each problem
- Selected for benchmark quality control by removing low-quality and ill-formed tasks

Sources: [bigcode_eval/tasks/mbppplus.py:4-9](), [bigcode_eval/tasks/mbppplus.py:29-61](), [docs/README.md:209-217]()

## Implementation Details

Both HumanEval and MBPP are implemented as subclasses of the `Task` base class in the evaluation harness, following the same pattern for other tasks in the framework.

```mermaid
graph TD
    Task["Task Base Class"] --> |extends| GeneralHumanEval["GeneralHumanEval"]
    Task --> |extends| MBPP["MBPP"]
    
    GeneralHumanEval --> |extends| HumanEval["HumanEval"]
    GeneralHumanEval --> |extends| GeneralHumanEvalPlus["GeneralHumanEvalPlus"]
    GeneralHumanEvalPlus --> |extends| HumanEvalPlus["HumanEvalPlus"]
    
    MBPP --> |extends| MBPPPlus["MBPPPlus"]
    
    subgraph "Code Execution"
        CodeExec["compute_code_eval()"]
    end
    
    HumanEval -.-> |uses| CodeExec
    HumanEvalPlus -.-> |uses| CodeExec
    MBPP -.-> |uses| CodeExec
    MBPPPlus -.-> |uses| CodeExec
```

Sources: [bigcode_eval/tasks/humaneval.py:42-105](), [bigcode_eval/tasks/humanevalplus.py:25-39](), [bigcode_eval/tasks/mbpp.py:26-86](), [bigcode_eval/tasks/mbppplus.py:29-74]()

### Task Class Methods

Each task class implements these key methods:

1. `get_dataset()` - Returns the dataset for the task
2. `get_prompt(doc)` - Builds the prompt for the model to generate from
3. `get_reference(doc)` - Builds the reference solution with test cases
4. `postprocess_generation(generation, idx)` - Post-processes model generation
5. `process_results(generations, references)` - Evaluates solutions and computes metrics

Sources: [bigcode_eval/tasks/humaneval.py:60-105](), [bigcode_eval/tasks/mbpp.py:39-86]()

### Generation and Evaluation Process

The evaluation process for both benchmarks follows this flow:

```mermaid
sequenceDiagram
    participant User
    participant Evaluator
    participant Task as HumanEval/MBPP Task
    participant CodeExecutor as Code Executor
    participant Sandbox as Sandbox Environment
    
    User->>Evaluator: Run evaluation
    Evaluator->>Task: Get task dataset
    Task-->>Evaluator: Dataset
    
    loop For each problem
        Evaluator->>Task: get_prompt(doc)
        Task-->>Evaluator: Prompt
        Evaluator->>Evaluator: Generate n solutions
        Evaluator->>Task: postprocess_generation(generation, idx)
        Task-->>Evaluator: Processed solution
    end
    
    Evaluator->>Task: get_reference(doc)
    Task-->>Evaluator: Reference with tests
    
    Evaluator->>CodeExecutor: Execute solutions
    CodeExecutor->>Sandbox: Run in sandboxed environment
    Sandbox-->>CodeExecutor: Execution results
    CodeExecutor-->>Evaluator: Pass/fail results
    
    Evaluator->>Task: process_results(generations, references)
    Task-->>Evaluator: Calculated metrics
    Evaluator->>User: Return evaluation results
```

Sources: [docs/README.md:36-48](), [docs/README.md:196-205]()

## Usage Examples

### Running HumanEval Evaluation

To evaluate a model on HumanEval:

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --max_length_generation <MAX_LENGTH> \
  --tasks humaneval \
  --temperature 0.2 \
  --n_samples 200 \
  --batch_size 10 \
  --allow_code_execution
```

Sources: [docs/README.md:39-48]()

### Running MBPP Evaluation

To evaluate a model on MBPP:

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --max_length_generation <MAX_LENGTH> \
  --tasks mbpp \
  --temperature 0.1 \
  --n_samples 15 \
  --batch_size 10 \
  --allow_code_execution
```

Sources: [docs/README.md:197-205]()

### Running HumanEval+ and MBPP+ Evaluations

To evaluate on HumanEval+:

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --max_length_generation <MAX_LENGTH> \
  --tasks humanevalplus \
  --temperature 0.2 \
  --n_samples 200 \
  --batch_size 10 \
  --allow_code_execution
```

To evaluate on MBPP+:

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --max_length_generation <MAX_LENGTH> \
  --tasks mbppplus \
  --temperature 0.1 \
  --n_samples 15 \
  --batch_size 10 \
  --allow_code_execution
```

Sources: [docs/README.md:58-66](), [docs/README.md:220-228]()

### Interpreting Results

The evaluation returns a dictionary of metrics for the generation:

- For HumanEval and HumanEval+: pass@1, pass@10, and pass@100 scores
- For MBPP and MBPP+: primarily pass@1 scores

These metrics represent the probability that at least 1 correct solution is found in k randomly sampled model generations.

Sources: [docs/README.md:36-37](), [docs/README.md:192-193]()

---

# Page: MultiPL-E: Multiple Languages

# MultiPL-E: Multiple Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile-multiple](Dockerfile-multiple)
- [README.md](README.md)
- [bigcode_eval/tasks/humanevalplus.py](bigcode_eval/tasks/humanevalplus.py)
- [bigcode_eval/tasks/mbppplus.py](bigcode_eval/tasks/mbppplus.py)
- [bigcode_eval/tasks/multiple.py](bigcode_eval/tasks/multiple.py)
- [bigcode_eval/tasks/santacoder_fim.py](bigcode_eval/tasks/santacoder_fim.py)
- [docs/README.md](docs/README.md)
- [makefile](makefile)

</details>



This page documents the MultiPL-E benchmark in the bigcode-evaluation-harness, explaining how the framework evaluates models across different programming languages. MultiPL-E extends the original HumanEval benchmark from Python to 18 programming languages, allowing for consistent cross-language evaluation of code generation models.

For information about the core evaluation pipeline used by all tasks, see [Core Architecture](#2) and [Evaluation Pipeline](#2.1).

## What is MultiPL-E?

MultiPL-E (Multiple Programming Languages Evaluation) is a benchmark that translates the OpenAI HumanEval Python problems into other programming languages. This allows researchers to evaluate language models' code generation capabilities across multiple programming languages using the same underlying problems.

Key features of MultiPL-E:
- Supports 18 programming languages (listed below)
- Uses the same problem definitions as HumanEval
- Evaluates functional correctness through unit tests
- Uses pass@k metrics for evaluation (same as HumanEval)

Sources: [bigcode_eval/tasks/multiple.py:1-8](), [README.md:31-32]()

## Supported Languages

MultiPL-E currently supports the following 18 programming languages:

| Language ID | Programming Language | 
|-------------|---------------------|
| py          | Python              |
| sh          | Bash                |
| cpp         | C++                 |
| cs          | C#                  |
| d           | D                   |
| dart        | Dart                |
| elixir      | Elixir              |
| go          | Go                  |
| hs          | Haskell             |
| java        | Java                |
| js          | JavaScript          |
| jl          | Julia               |
| lua         | Lua                 |
| pl          | Perl                |
| php         | PHP                 |
| r           | R                   |
| rb          | Ruby                |
| rs          | Rust                |
| scala       | Scala               |
| swift       | Swift               |
| ts          | TypeScript          |

Sources: [bigcode_eval/tasks/multiple.py:41-66]()

## Architecture and Implementation

### MultiPL-E Task Class Structure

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
    
    class GeneralMultiPLE {
        +DATASET_PATH: str = "nuprl/MultiPL-E"
        +DATASET_NAME: str = null
        +DATASET_REVISION: str
        +language: str
        +__init__(language)
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
        +remove_last_block(string, stop_words)
    }
    
    class MultiPLE_Python {
        +__init__()
    }
    
    class MultiPLE_JavaScript {
        +__init__()
    }
    
    class MultiPLE_Java {
        +__init__()
    }
    
    class MultiPLE_LanguageN {
        +__init__()
    }
    
    Task <|-- GeneralMultiPLE
    GeneralMultiPLE <|-- MultiPLE_Python
    GeneralMultiPLE <|-- MultiPLE_JavaScript
    GeneralMultiPLE <|-- MultiPLE_Java
    GeneralMultiPLE <|-- MultiPLE_LanguageN
    
    note for GeneralMultiPLE "Base class for all language-specific implementations"
    note for MultiPLE_Python "Created dynamically via create_task('py')"
    note for MultiPLE_JavaScript "Created dynamically via create_task('js')"
```

The MultiPL-E implementation follows the task registry pattern used throughout the evaluation harness. The `create_all_tasks()` function dynamically creates a task class for each supported language by calling `create_task(language)`. This creates a language-specific `MultiPLE` class that inherits from `GeneralMultiPLE`, which in turn inherits from the base `Task` class.

Each language-specific task is registered with the name `multiple-{language}` (e.g., `multiple-py` for Python, `multiple-js` for JavaScript).

Sources: [bigcode_eval/tasks/multiple.py:69-82](), [bigcode_eval/tasks/multiple.py:85-196]()

### Data Flow

```mermaid
flowchart TD
    A["Language Model"] --> |"Generate Solutions"| B["Generated Code"]
    B --> |"Postprocess"| C["Processed Code"]
    C --> D["Code Executor"]
    E["Test Cases"] --> D
    D --> |"Execution Results"| F["Metrics Calculator"]
    F --> G["Pass@k Metrics"]

    subgraph "MultiPL-E Task"
        H["get_prompt()"] --> I["Problem Prompt"]
        J["get_reference()"] --> E
        K["postprocess_generation()"] --> C
        L["process_results()"] --> G
    end

    I --> A
```

The MultiPL-E evaluation flow follows these steps:
1. Get the problem prompt using `get_prompt()`
2. Feed the prompt to the language model to generate solutions
3. Process the generated code using `postprocess_generation()`
4. Get the test cases using `get_reference()`
5. Execute the code and run the test cases
6. Calculate pass@k metrics using `process_results()`

Sources: [bigcode_eval/tasks/multiple.py:112-139](), [bigcode_eval/tasks/multiple.py:140-196]()

## Execution Environment

MultiPL-E requires specific dependencies for each programming language it supports. To ensure consistent evaluation across languages, the framework uses a Docker container with all necessary language-specific dependencies installed.

```mermaid
flowchart TD
    A["Model Generation"] --> |"Generations JSON"| B["Docker Container"]
    
    subgraph "Docker Container (evaluation-harness-multiple)"
        B --> C["MultiPL-E Task"]
        C --> D["Language-Specific Execution"]
        D --> E["Pass@k Calculation"]
    end
    
    E --> F["Evaluation Results"]
    
    subgraph "Language Environments"
        G["Python Interpreter"]
        H["JavaScript Runtime"]
        I["Java Compiler/JVM"]
        J["Other Language Environments..."]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
```

The Docker container encapsulates all the language-specific environments required for executing the generated code, providing a consistent and secure evaluation environment.

Sources: [Dockerfile-multiple:1-10](), [makefile:1-19](), [README.md:131-143]()

## Usage

### Generation and Evaluation Workflow

The typical workflow for evaluating a model on MultiPL-E involves two steps:
1. Generate code solutions using the model
2. Evaluate the generated solutions in the Docker container

This separation of concerns allows for efficient use of resources - generation can be done on GPU machines while evaluation can be done on CPU machines with the required language environments.

```mermaid
sequenceDiagram
    participant User
    participant GenerationScript as "main.py (Generation)"
    participant Model as "LM Model"
    participant Docker as "Docker Container"
    participant Evaluator as "MultiPL-E Evaluator"
    
    User->>GenerationScript: Run with task=multiple-{lang}
    GenerationScript->>Model: Load model
    GenerationScript->>Model: Generate solutions
    Model-->>GenerationScript: Generated code
    GenerationScript->>User: Save to generations_{lang}.json
    
    User->>Docker: Run container with generations_{lang}.json
    Docker->>Evaluator: Load generations
    Evaluator->>Evaluator: Execute code in each language
    Evaluator->>Evaluator: Calculate pass@k metrics
    Evaluator-->>Docker: Evaluation results
    Docker-->>User: Display results
```

### Generation Command

To generate solutions for MultiPL-E in Python, you can use a command like this:

```bash
accelerate launch main.py \
    --model bigcode/santacoder \
    --tasks multiple-py \
    --max_length_generation 650 \
    --temperature 0.8 \
    --do_sample True \
    --n_samples 200 \
    --batch_size 200 \
    --generation_only \
    --save_generations \
    --save_generations_path generations_py.json
```

### Evaluation Command

To evaluate the generated solutions in the Docker container:

```bash
sudo docker run -v $(pwd)/generations_py.json:/app/generations_py.json:ro -it evaluation-harness-multiple python3 main.py \
    --model bigcode/santacoder \
    --tasks multiple-py \
    --load_generations_path /app/generations_py.json \
    --allow_code_execution \
    --temperature 0.8 \
    --n_samples 200
```

Sources: [docs/README.md:264-297](), [README.md:82-188]()

## Docker Container Setup

MultiPL-E requires a dedicated Docker container due to its dependencies on various programming language environments. Here's how to build and run the container:

1. Build the container using the provided Dockerfile:
   ```bash
   sudo make DOCKERFILE=Dockerfile-multiple all
   ```

2. This creates an image called `evaluation-harness-multiple`

3. You can also pull a pre-built image:
   ```bash
   docker pull ghcr.io/bigcode-project/evaluation-harness-multiple
   docker tag ghcr.io/bigcode-project/evaluation-harness-multiple evaluation-harness-multiple
   ```

Sources: [README.md:131-143](), [docs/README.md:268-270]()

## Implementation Details

The core implementation of MultiPL-E is in the `GeneralMultiPLE` class, which extends the base `Task` class. This class handles:

1. Loading the dataset from the Hugging Face Hub
2. Extracting prompts and references
3. Postprocessing generated code
4. Evaluating the code against test cases
5. Calculating pass@k metrics

Each problem is saved in a JSON file in a temporary directory for evaluation, and the evaluation results are aggregated to compute the final pass@k metrics.

The most important methods are:
- `get_prompt(doc)`: Extracts the problem prompt from the dataset
- `get_reference(doc)`: Gets the test cases for the problem
- `postprocess_generation(generation, idx)`: Processes the generated code
- `process_results(generations, references)`: Evaluates the code and calculates metrics

Sources: [bigcode_eval/tasks/multiple.py:85-196]()

---

# Page: Mercury Efficiency Benchmark

# Mercury Efficiency Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigcode_eval/tasks/custom_metrics/beyond_eval.py](bigcode_eval/tasks/custom_metrics/beyond_eval.py)
- [bigcode_eval/tasks/mercury.py](bigcode_eval/tasks/mercury.py)

</details>



This document provides a comprehensive overview of the Mercury Efficiency Benchmark within the BigCode Evaluation Harness. The Mercury benchmark is designed specifically to assess not just the functional correctness of code generated by large language models (LLMs), but also their efficiency characteristics. For information about other code generation benchmarks like HumanEval and MBPP, see [HumanEval and MBPP](#3.1).

## Overview

Mercury is the first benchmark specifically designed to evaluate code efficiency in LLM-generated solutions. Introduced in the paper "Mercury: An Efficiency Benchmark for LLM Code Synthesis" (2024), it consists of 1,889 programming tasks covering various difficulty levels along with test case generators that can produce unlimited test cases for comprehensive evaluation.

The benchmark extends traditional functional correctness metrics (Pass@k) with a novel efficiency metric called Beyond@k, which measures how efficiently the code solves problems compared to a distribution of known solutions.

Sources: [bigcode_eval/tasks/mercury.py:1-8](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:23-29]()

## Architecture and Components

Mercury is implemented as a specialized Task within the BigCode Evaluation Harness framework, connecting to the core architecture as shown below:

### Mercury in the Evaluation Harness

```mermaid
graph TD
    subgraph "Task Registry"
        BaseTask["Task Base Class"]
        BaseTask --> Mercury["Mercury Task"]
    end
    
    subgraph "Evaluation Pipeline"
        Evaluator["Evaluator"]
        CodeExecution["Code Execution"]
        Metrics["Metrics Calculation"]
    end
    
    subgraph "Custom Metrics"
        BeyondEval["beyond_eval.py"]
    end
    
    Mercury --> |"defines prompts"| PromptGeneration["prompt_generate()"]
    Mercury --> |"uses"| BeyondEval
    Evaluator --> |"loads"| Mercury
    Mercury --> |"requires"| CodeExecution
    BeyondEval --> |"computes"| Metrics
    
    Dataset["Elfsong/Mercury Dataset"] --> Mercury
```

Sources: [bigcode_eval/tasks/mercury.py:24-30](), [bigcode_eval/tasks/mercury.py:104]()

## Mercury Evaluation Workflow

The Mercury benchmark follows a specific workflow to evaluate both correctness and efficiency:

```mermaid
sequenceDiagram
    participant User
    participant Evaluator
    participant MercuryTask as "Mercury Task"
    participant BeyondEval as "BeyondEval Metric"
    participant Sandbox

    User->>Evaluator: Request Mercury evaluation
    Evaluator->>MercuryTask: Load Mercury task
    MercuryTask->>MercuryTask: Load dataset from "Elfsong/Mercury"
    
    loop For each problem
        Evaluator->>MercuryTask: get_prompt(doc)
        MercuryTask->>MercuryTask: prompt_generate()
        MercuryTask-->>Evaluator: Formatted prompt
        
        Evaluator->>Evaluator: Generate code with LLM
        Evaluator->>MercuryTask: postprocess_generation()
        MercuryTask-->>Evaluator: Processed code
    end
    
    Evaluator->>MercuryTask: process_results(generations, references)
    
    MercuryTask->>BeyondEval: compute_beyond_eval(generations, references)
    
    BeyondEval->>BeyondEval: Establish runtime distribution
    loop For each reference solution
        BeyondEval->>Sandbox: run_sample(solution)
        Sandbox-->>BeyondEval: Results with runtimes
    end
    
    loop For each generated solution
        BeyondEval->>Sandbox: run_sample(solution)
        Sandbox-->>BeyondEval: Results with runtimes
    end
    
    BeyondEval->>BeyondEval: Calculate Beyond@k metrics
    BeyondEval-->>MercuryTask: Results
    MercuryTask-->>Evaluator: Final metrics
    Evaluator-->>User: Mercury evaluation results
```

Sources: [bigcode_eval/tasks/mercury.py:74-106](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:339-435]()

## Key Components

### Mercury Task Class

The `Mercury` class is implemented as a subclass of the base `Task` class in the evaluation harness. It configures task-specific parameters and implements the required interface methods:

- `get_dataset()`: Retrieves the evaluation dataset
- `get_prompt()`: Builds prompts for the language model
- `get_reference()`: Retrieves reference solutions
- `postprocess_generation()`: Cleans up model generations
- `process_results()`: Evaluates generations using the Beyond metric

The Mercury task uses the dataset hosted at "Elfsong/Mercury" and provides a one-shot prompt format that includes example problems and solutions.

Sources: [bigcode_eval/tasks/mercury.py:24-106]()

### Beyond Metric

The Beyond metric extends traditional correctness evaluation to include efficiency assessment. It's implemented in the `beyond_eval.py` module and provides the `compute_beyond_eval()` function.

```mermaid
flowchart TD
    subgraph "Beyond Metric Calculation"
        A["Generated Solutions"] --> B["Sandbox Execution"]
        C["Reference Solutions"] --> B
        
        B --> D["Runtime Distribution"]
        D --> E["Calculate Metrics"]
        
        E --> F1["Pass@k (Correctness)"]
        E --> F2["Beyond@k (Efficiency)"]
    end
    
    subgraph "Runtime Normalization"
        G["Execution Time"] --> H["Min-Max Normalization"]
        H --> I["(max_runtime - actual_runtime) / (max_runtime - min_runtime)"]
        I --> J["Beyond Score"]
    end
```

The Beyond metric works by:
1. Running reference solutions to establish a runtime distribution
2. Running generated solutions and measuring their execution time
3. Normalizing runtimes relative to the min/max range
4. Computing Beyond@k as the average normalized score across k samples

Sources: [bigcode_eval/tasks/custom_metrics/beyond_eval.py:317-337](), [bigcode_eval/tasks/custom_metrics/beyond_eval.py:339-435]()

## Sandbox Execution Environment

Mercury relies on a secure sandbox environment to execute code safely and measure runtimes accurately. This sandbox:

- Limits execution time to prevent infinite loops
- Restricts system calls to prevent malicious actions
- Redirects I/O to prevent interference
- Creates temporary directories for execution
- Provides consistent runtime measurement

The sandbox is implemented using Python's contextlib and signal modules to enforce these security constraints.

Sources: [bigcode_eval/tasks/custom_metrics/beyond_eval.py:59-314]()

### Sandbox Components and Safety Mechanisms

```mermaid
classDiagram
    class Sandbox {
        +time_limit(seconds)
        +swallow_io()
        +create_tempdir()
        +chdir(root)
        +reliability_guard()
        +unsafe_execute(sample, result)
        +run_sample(sample)
        +run_samples(samples, n_workers)
    }
    
    class TimeoutException {
        +message: str
    }
    
    class RedirectStdin {
        +_stream: str
    }
    
    class WriteOnlyStringIO {
        +read()
        +readline()
        +readlines()
        +readable()
    }
    
    Sandbox --> TimeoutException: raises
    Sandbox --> RedirectStdin: uses
    Sandbox --> WriteOnlyStringIO: uses
    
    note for Sandbox "Enforces timeouts, I/O restrictions,\nand system call limitations"
```

Sources: [bigcode_eval/tasks/custom_metrics/beyond_eval.py:32-314]()

## Metrics and Reporting

Mercury reports results across different difficulty levels (Easy, Medium, Hard, Average) using two key metrics:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Pass@k | Percentage of problems where a correct solution is found within k samples | Estimates correctness using standard pass@k formula |
| Beyond@k | Average efficiency score (0-1) across k samples, where higher is better | Normalizes runtimes and averages across k trials |

The results are computed for various k values (1, 3, 5, 10, 15, 20, 30, 50, 100) and difficulty levels, providing a comprehensive assessment of both correctness and efficiency.

Sources: [bigcode_eval/tasks/custom_metrics/beyond_eval.py:339-435]()

## Usage Example

To evaluate a model using the Mercury benchmark, you would invoke the evaluation harness with Mercury as the selected task:

```bash
python main.py \
    --model [model_name_or_path] \
    --tasks mercury \
    --batch_size 1 \
    --n_samples 20 \
    --allow_code_execution
```

The `--allow_code_execution` flag is required as Mercury needs to execute code to measure runtime performance.

## Implementation Limitations and Considerations

1. **Execution Environment**: Runtime measurements are sensitive to the execution environment, so comparisons should be made on consistent hardware.

2. **Timeout Handling**: Solutions that exceed the timeout are assigned the maximum runtime, which may affect Beyond scores.

3. **Error Categories**: Failed executions are categorized as:
   - `failed@load`: Error when loading the solution
   - `failed@eval`: Error during evaluation
   - `failed@cases`: Solution failed test cases
   - `failed@timeout`: Execution timed out
   - `failed@error`: Other runtime errors

4. **Runtime Variability**: To mitigate variance, generated solutions are executed 5 times and the average runtime is used.

Sources: [bigcode_eval/tasks/custom_metrics/beyond_eval.py:382-407]()

---

# Page: Math and Reasoning Tasks

# Math and Reasoning Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bigcode_eval/tasks/codexglue_text_to_text.py](bigcode_eval/tasks/codexglue_text_to_text.py)
- [bigcode_eval/tasks/conala.py](bigcode_eval/tasks/conala.py)
- [bigcode_eval/tasks/concode.py](bigcode_eval/tasks/concode.py)
- [bigcode_eval/tasks/gsm.py](bigcode_eval/tasks/gsm.py)
- [bigcode_eval/tasks/humanevalplus.py](bigcode_eval/tasks/humanevalplus.py)
- [bigcode_eval/tasks/mbppplus.py](bigcode_eval/tasks/mbppplus.py)
- [bigcode_eval/tasks/santacoder_fim.py](bigcode_eval/tasks/santacoder_fim.py)
- [docs/README.md](docs/README.md)
- [templates/new_task.py](templates/new_task.py)

</details>



This page documents the math and reasoning task implementations in the `bigcode-evaluation-harness`. These tasks focus on evaluating language models' ability to perform complex mathematical, symbolic, and procedural reasoning using code generation as an intermediate step.

The math and reasoning tasks in this harness use the PAL (Program-aided Language Models) methodology, where models generate Python code as reasoning chains rather than pure natural language reasoning.

## Overview of PAL

Program-aided Language Models (PAL) is an approach where large language models solve reasoning problems by generating reasoning steps as executable code rather than natural language. The key intuition is that formal languages like Python provide a more structured way to represent mathematical operations and logical reasoning.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A["Math Problem"] --> B["Few-shot Examples"]
    end
    
    subgraph "Code Entity Space"
        B --> C["Python Code Generation"]
        C --> D["Python Interpreter"]
        D --> E["Numerical Answer"]
    end
    
    E --> F["Evaluation against Reference"]
```

Sources: [bigcode_eval/tasks/gsm.py:1-9]()

PAL offers several advantages over pure natural language reasoning:
- More precise execution of arithmetic operations
- Built-in support for variables and control flow
- Explicit intermediate steps that can be validated

## Supported Datasets

Currently, the evaluation harness supports two mathematical reasoning datasets:

| Dataset | Description | Size | Difficulty | Example Problem |
|---------|-------------|------|------------|-----------------|
| GSM8K | Grade School Math Word Problems | 1,319 test problems | Grade school level | "Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?" |
| GSM-HARD | Modified GSM8K with larger numbers | Same as GSM8K | More computationally difficult | Same problems as GSM8K but with larger numbers |

Sources: [bigcode_eval/tasks/gsm.py:74-75](), [bigcode_eval/tasks/gsm.py:189-191](), [docs/README.md:506-512]()

## Implementation Architecture

The implementation follows the task registry pattern used throughout the evaluation harness. The tasks are implemented in `gsm.py` and extend the base `Task` class.

```mermaid
classDiagram
    class Task {
        +__init__(stop_words, requires_execution)
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    class Gsm8k {
        +DATASET_PATH: "gsm8k"
        +DATASET_NAME: "main"
        +POST_SCRIPT: "print(solution())"
        +SPLIT: "test"
        +__init__(evaluation_type)
        +get_dataset()
        +fewshot_examples()
        +few_shot_prompt(entry, text, examples)
        +get_prompt(doc)
        +parse_target(txt)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    class GsmHard {
        +DATASET_PATH: "reasoning-machines/gsm-hard"
        +DATASET_NAME: None
        +SPLIT: "train"
        +__init__(evaluation_type)
        +get_prompt(doc)
        +get_reference(doc)
    }
    
    class EvaluationType {
        +GREEDY: "greedy"
        +MAJORITY_VOTING: "majority_voting"
    }
    
    Task <|-- Gsm8k
    Gsm8k <|-- GsmHard
```

Sources: [bigcode_eval/tasks/gsm.py:43-73](), [bigcode_eval/tasks/gsm.py:74-187](), [bigcode_eval/tasks/gsm.py:189-214]()

## Prompt Design and Few-Shot Learning

The PAL tasks use an 8-shot few-shot learning approach, where the prompt includes 8 example problems and their solutions. Each example shows how to solve a math problem by writing a Python function.

```mermaid
flowchart TD
    A["Math Problem"] --> B["8-shot Example Prompt Creation"]
    B --> C["Python Function Generation"]
    C --> D["Execution with POST_SCRIPT"]
    D --> E["Extract Answer"]
    E --> F["Compare with Reference"]
    
    subgraph "Prompt Structure"
        P1["Question 1"] --> S1["Python solution() function 1"]
        P2["Question 2"] --> S2["Python solution() function 2"]
        PN["...6 more examples..."]
        PT["Test Question"] --> ST["Generated solution() function"]
    end
```

The implementation creates prompts with the following structure:
1. For each of the 8 examples:
   - Question prefixed with `Q:`
   - Python solution with a `solution()` function
2. The test question is appended at the end with `Q:` prefix
3. The model is expected to complete the prompt by generating a Python `solution()` function

Sources: [bigcode_eval/tasks/gsm.py:114-123](), [bigcode_eval/tasks/gsm.py:102-112]()

## Evaluation Methods

The PAL tasks support two evaluation methods:

1. **Greedy Decoding**: 
   - Uses a single generation per problem
   - Deterministic output (temperature=0)
   - Faster evaluation but potentially lower accuracy

2. **Majority Voting**:
   - Generates multiple solutions per problem (default is 40)
   - Uses non-deterministic sampling with temperature (typically 0.7)
   - Takes the most common answer as the final prediction
   - More robust but computationally expensive

The evaluation process:
1. The model generates Python code for the math problem
2. The code is post-processed to add a `print(solution())` statement
3. The code is executed in a sandboxed Python environment
4. The output is normalized and compared to the reference answer

Sources: [bigcode_eval/tasks/gsm.py:159-171](), [bigcode_eval/tasks/gsm.py:172-186](), [docs/README.md:516-521]()

## Usage Examples

To evaluate a model on GSM8K using greedy decoding:

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --max_length_generation 2048 \
  --tasks pal-gsm8k-greedy \
  --n_samples 1 \
  --batch_size 1 \
  --do_sample False \
  --allow_code_execution
```

To evaluate a model on GSM-HARD using majority voting:

```bash
accelerate launch main.py \
  --model <MODEL_NAME> \
  --max_length_generation 2048 \
  --tasks pal-gsmhard-majority_voting \
  --n_samples 40 \
  --batch_size 1 \
  --temperature 0.7 \
  --top_p 0.95 \
  --allow_code_execution
```

Note that the complete prompt with 8-shot examples takes approximately 1,500 tokens, so you should set `max_length_generation` to at least 2,048 to ensure there's enough space for the model's generation.

Sources: [docs/README.md:528-549]()

## Task Registration and Integration

The math and reasoning tasks are registered through a task creation function that allows different combinations of datasets and evaluation types:

```mermaid
flowchart LR
    subgraph "Task Registry"
        CR["create_all_tasks()"]
    end
    
    subgraph "Task Creation"
        CT["create_task()"]
    end
    
    subgraph "Task Classes"
        G8["Gsm8k Class"]
        GH["GsmHard Class"]
    end
    
    subgraph "Evaluation Types"
        EG["greedy"]
        EMV["majority_voting"]
    end
    
    CR --> CT
    CT --> G8
    CT --> GH
    EG --> CT
    EMV --> CT
    
    subgraph "Registered Tasks"
        T1["pal-gsm8k-greedy"]
        T2["pal-gsm8k-majority_voting"]
        T3["pal-gsmhard-greedy"]
        T4["pal-gsmhard-majority_voting"]
    end
    
    CT --> T1
    CT --> T2
    CT --> T3
    CT --> T4
```

Each task is available with a signature in the format: `pal-{dataset_name}-{evaluation_type}`. This creates four possible combinations:
- `pal-gsm8k-greedy`
- `pal-gsm8k-majority_voting`
- `pal-gsmhard-greedy`
- `pal-gsmhard-majority_voting`

Sources: [bigcode_eval/tasks/gsm.py:50-63](), [bigcode_eval/tasks/gsm.py:66-71]()

## Technical Details

### Answer Extraction and Validation

The PAL tasks extract the model's answer by executing the generated Python code with a post-script that calls the solution function. This output is then normalized to handle different formats of numerical answers:

```python
# The POST_SCRIPT added to model generations
POST_SCRIPT = "print(solution())"
```

The target parsing function normalizes answers by:
1. Removing commas from numerical strings
2. Converting to integer if possible
3. Converting to float if integer conversion fails
4. Keeping as string if not a valid number

Sources: [bigcode_eval/tasks/gsm.py:78](), [bigcode_eval/tasks/gsm.py:133-151]()

### Exception Handling

When executing generated code, the tasks handle various types of exceptions that might occur:
- Syntax errors in the generated code
- Runtime errors during execution
- Timeout exceptions for long-running code

The final metrics are computed based on whether the executed code produces the correct answer, regardless of the specific approach used to solve the problem.

Sources: [bigcode_eval/tasks/custom_metrics/pal_metric/pal_code_exec.py]() (referenced but not provided)

## Conclusion

The math and reasoning tasks in the `bigcode-evaluation-harness` provide a way to evaluate language models' ability to solve complex mathematical problems using code as an intermediate representation. By leveraging the PAL approach, these tasks offer a structured way to assess reasoning capabilities beyond what is possible with pure natural language generation.

For information about other code generation tasks with unit tests, see [HumanEval and MBPP](#3.1).

---

# Page: Advanced Usage

# Advanced Usage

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



This document provides guidance on advanced usage patterns for the BigCode Evaluation Harness, intended for users who are already familiar with basic operations. The section covers sophisticated model configuration options, advanced evaluation workflows, performance optimization techniques, and other advanced features for extending the harness's functionality.

For basic installation and quick start information, see [Installation and Setup](#1.1) and [Quick Start Guide](#1.2).

## Advanced Model Configuration

The evaluation harness provides several advanced options for configuring models based on your hardware capabilities and evaluation needs.

### Precision Control

You can control the precision of loaded models to optimize memory usage and inference speed:

```bash
# Load model in FP16 precision
--precision fp16

# Load model in BF16 precision (requires hardware support)
--precision bf16

# Default is FP32
--precision fp32
```

Sources: [main.py:98-101](), [main.py:282-284]()

### Quantization Options

For large models that won't fit in your GPU memory at full precision, quantization options are available:

```bash
# Load model in 8-bit quantization
--load_in_8bit

# Load model in 4-bit quantization
--load_in_4bit
```

These options require the `bitsandbytes` library to be installed.

Sources: [main.py:103-111](), [main.py:273-280]()

### Memory Management

Advanced memory management options allow you to optimize GPU utilization:

```bash
# Specify maximum memory per GPU (e.g. "20GiB")
--max_memory_per_gpu 20GiB

# Automatically manage memory allocation
--max_memory_per_gpu auto
```

Sources: [main.py:203-207](), [main.py:285-294]()

### PEFT Model Support

The harness supports Parameter-Efficient Fine-Tuning (PEFT) models through the PEFT adapter integration:

```bash
# Base model path
--model llama-7b

# PEFT adapter path
--peft_model lora-adapter-for-codegen
```

When using this option, the PEFT adapter will be loaded on top of the base model, and the weights will be merged for inference.

Sources: [main.py:53-57](), [main.py:313-319]()

### Model Configuration Decision Tree

```mermaid
flowchart TD
    Start["Model Loading Decision"] --> Q1{"GPU Memory\nConstraints?"}
    Q1 -->|"Limited (< 24GB)"| Q2{"Very Large\nModel?"}
    Q1 -->|"Sufficient (≥ 24GB)"| FullPrec["Use Full Precision\n--precision fp32"]
    
    Q2 -->|"Yes (>= 70B params)"| Q3{"8-bit Support\nAvailable?"}
    Q2 -->|"No (< 70B params)"| HalfPrec["Use Half Precision\n--precision fp16/bf16"]
    
    Q3 -->|"Yes"| Quant8["Use 8-bit Quantization\n--load_in_8bit"]
    Q3 -->|"No"| Quant4["Use 4-bit Quantization\n--load_in_4bit"]
    
    HalfPrec --> Q4{"Multiple GPUs?"}
    Q4 -->|"Yes"| MemMgmt["Use Memory Management\n--max_memory_per_gpu auto"]
    Q4 -->|"No"| Basic["Standard Configuration"]
    
    FullPrec --> PEFT{"Using PEFT\nAdapter?"}
    PEFT -->|"Yes"| PEFTConfig["Add PEFT Model\n--peft_model path/to/adapter"]
    PEFT -->|"No"| Standard["Standard Configuration"]
```

Sources: [main.py:256-320]()

## Advanced Evaluation Workflows

The evaluation harness supports three distinct workflows depending on your needs:

1. **Combined Generation and Evaluation**: Generate code and evaluate in a single run
2. **Generation-Only**: Generate code without evaluation (useful for security or distributed processing)
3. **Evaluation-Only**: Evaluate pre-generated code (useful for comparing multiple evaluation methods)

### Workflow Diagram

```mermaid
flowchart TD
    Start["Start"] --> Q1{"Workflow Type?"}
    Q1 -->|"Generate & Evaluate"| GenEval["Combined Workflow"]
    Q1 -->|"Generate Only"| GenOnly["Generation-Only Workflow"]
    Q1 -->|"Evaluate Only"| EvalOnly["Evaluation-Only Workflow"]
    
    GenEval --> LoadModel["Load Model\n& Tokenizer"]
    GenEval --> Generate["Generate Solutions"]
    GenEval --> Execute["Execute & Evaluate\n--allow_code_execution"]
    GenEval --> Results["Save Results\n--metric_output_path"]
    
    GenOnly --> LoadModel2["Load Model\n& Tokenizer"]
    GenOnly --> Generate2["Generate Solutions\n--generation_only"]
    GenOnly --> SaveGen["Save Generations\n--save_generations\n--save_generations_path"]
    
    EvalOnly --> LoadGen["Load Pre-generated Solutions\n--load_generations_path"]
    EvalOnly --> Execute2["Execute & Evaluate\n--allow_code_execution"]
    EvalOnly --> Results2["Save Results\n--metric_output_path"]
    
    Execute -->|"Optional"| Docker["Run in Docker\nfor Security"]
    Execute2 -->|"Optional"| Docker
```

Sources: [main.py:246-254](), [README.md:82-129]()

### Generation-Only Mode

Use generation-only mode when you want to generate code solutions without execution, particularly useful for:
- Separating generation from execution for security reasons
- Distributing the workload (generate on GPU machines, evaluate on CPU machines)
- Creating intermediate solution files to be evaluated later

```bash
# Generation-only workflow
accelerate launch main.py \
  --model bigcode/santacoder \
  --tasks humaneval \
  --temperature 0.2 \
  --n_samples 200 \
  --batch_size 20 \
  --generation_only \
  --save_generations \
  --save_generations_path generations_humaneval.json
```

Sources: [main.py:146-149](), [main.py:382-396](), [README.md:115-120]()

### Evaluation-Only Mode

Use evaluation-only mode when you have pre-generated solutions and want to evaluate them, particularly useful for:
- Evaluating solutions generated by different models
- Evaluating in a secure environment (e.g., Docker container)
- Comparing different evaluation metrics on the same generations

```bash
# Evaluation-only workflow
accelerate launch main.py \
  --model bigcode/santacoder \  # Model name used for documentation only
  --tasks humaneval \
  --n_samples 200 \
  --allow_code_execution \
  --load_generations_path generations_humaneval.json
```

Sources: [main.py:152-155](), [main.py:247-253](), [README.md:122-129]()

### Intermediate Files and Checkpointing

For long-running evaluations, you can save intermediate generation results:

```bash
# Save intermediate generations every 5 tasks
--save_every_k_tasks 5

# Load intermediate generations to continue from a checkpoint
--load_generations_intermediate_paths path1.json path2.json
```

Sources: [main.py:130-134](), [main.py:174-178](), [main.py:375-381]()

## Docker-Based Secure Evaluation

For securely evaluating generated code (especially from untrusted models), the harness provides Docker containers.

```mermaid
flowchart TD
    Start["Start Evaluation Process"] --> Q1{"Execution Security\nRequirements?"}
    Q1 -->|"Standard Security"| Direct["Direct Execution\n--allow_code_execution"]
    Q1 -->|"Enhanced Security"| Docker["Docker-based Execution"]
    
    Docker --> Q2{"Evaluation Type?"}
    Q2 -->|"General Tasks"| BasicDocker["Basic Docker Container\nghcr.io/bigcode-project/evaluation-harness"]
    Q2 -->|"MultiPL-E Tasks"| MultipleDocker["MultiPL-E Docker Container\nghcr.io/bigcode-project/evaluation-harness-multiple"]
    
    BasicDocker --> DockerRun["Run Docker Container\nwith Mounted Generations"]
    MultipleDocker --> DockerRun
    
    DockerRun --> Results["Process Evaluation Results"]
```

Sources: [README.md:132-188]()

### Using Pre-built Docker Containers

```bash
# Pull and run the basic Docker container
docker pull ghcr.io/bigcode-project/evaluation-harness
docker tag ghcr.io/bigcode-project/evaluation-harness evaluation-harness

# For MultiPL-E tasks (supports multiple programming languages)
docker pull ghcr.io/bigcode-project/evaluation-harness-multiple
docker tag ghcr.io/bigcode-project/evaluation-harness-multiple evaluation-harness-multiple
```

### Running Evaluation in Docker

```bash
# Run evaluation in Docker with mounted generations file
docker run -v $(pwd)/generations.json:/app/generations.json:ro -it evaluation-harness python3 main.py \
  --model bigcode/santacoder \
  --tasks humaneval \
  --load_generations_path /app/generations.json \
  --allow_code_execution \
  --n_samples 200
```

Sources: [README.md:179-188]()

## Task-Specific Advanced Configurations

Many tasks support specialized configurations for advanced use cases.

### HumanEvalPack Advanced Configuration

HumanEvalPack supports multiple prompting strategies through the `--prompt` flag:

| Prompt Style | Description |
|--------------|-------------|
| `continue`   | Original HumanEval style prompt (function signature only) |
| `instruct`   | Intuitive instruction to guide the model |
| `octocoder`  | Prompt format optimized for OctoCoder models |
| `wizardcoder` | Prompt format optimized for WizardCoder models |
| `instructcodet5p` | Prompt format for InstructCodeT5+ models |

Sources: [docs/README.md:70-75]()

### MBPP+ Configuration with Original Tests

For MBPP+, you can use the original MBPP tests instead of the enhanced test suite:

```bash
# Use original MBPP tests with MBPP+ dataset
MBPPPLUS_USE_MBPP_TESTS=1 accelerate launch main.py \
  --tasks mbppplus \
  --allow_code_execution \
  --load_generations_path generations_mbppplus.json
```

Sources: [docs/README.md:230-238](), [bigcode_eval/tasks/mbppplus.py:46-54]()

### FIM Task Configuration

For Fill-in-the-Middle (FIM) tasks, you can choose between two token formats:

| Task Name | FIM Tokens |
|-----------|------------|
| `starcoder_fim` | `<fim_prefix>`, `<fim_middle>`, `<fim_suffix>` |
| `santacoder_fim` | `<fim-prefix>`, `<fim-middle>`, `<fim-suffix>` |

Choose the appropriate task based on the model's pre-training format.

Sources: [bigcode_eval/tasks/santacoder_fim.py:24-27](), [bigcode_eval/tasks/santacoder_fim.py:54-135](), [docs/README.md:455-457]()

## Custom Task Creation

The evaluation harness can be extended with custom tasks by creating a new task class that inherits from the `Task` base class.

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
    Task <|-- MultiPLE
    Task <|-- SantaCoderFIM
    Task <|-- CustomTask
    
    class CustomTask {
        +DATASET_PATH: str
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    note for CustomTask "Implement these methods\nto create a custom task"
```

Sources: [bigcode_eval/tasks/santacoder_fim.py:54-135](), [bigcode_eval/tasks/mbppplus.py:29-74](), [bigcode_eval/tasks/humanevalplus.py:25-57]()

### Required Methods for Custom Tasks

To create a custom task, you must implement the following methods:

1. `get_dataset()`: Returns the dataset for the task
2. `get_prompt(doc)`: Builds the prompt for the model to generate from
3. `get_reference(doc)`: Builds the reference solution
4. `postprocess_generation(generation, idx)`: Post-processes model generations
5. `process_results(generations, references)`: Processes results and computes metrics

For more detailed instructions on creating custom tasks, see [Custom Task Creation](#4.3).

Sources: [bigcode_eval/tasks/santacoder_fim.py:73-118]()

## Advanced Performance Optimization

### Multi-GPU Configuration

The harness uses `accelerate` to distribute workloads across multiple GPUs:

```bash
# Configure accelerate for multi-GPU execution
accelerate config

# Run with multiple GPUs
accelerate launch main.py [arguments]
```

For optimal performance with multiple GPUs:

1. Set batch size proportional to the number of GPUs
2. Use precision control (fp16/bf16) to save memory
3. Consider generation-only mode on GPU machines and evaluation-only on CPU machines

Sources: [main.py:242-244](), [README.md:73-79]()

### Batch Size Optimization

Optimizing batch size is critical for performance:

```bash
# Increase batch size for faster generation
--batch_size 20

# Ensure batch_size <= n_samples
# For example, with n_samples=200, batch_size can be up to 200
```

Sources: [main.py:84-89](), [main.py:118-122](), [README.md:22-23]()

### Stop Word Configuration

Configure custom stop words to control when generation should terminate:

```bash
# Example: In SantaCoderFIM task
stop_words = ["<|endoftext|>", "<|filename|>"]
```

This is particularly important for efficiency in code generation tasks to prevent models from generating beyond the required solution.

Sources: [bigcode_eval/tasks/santacoder_fim.py:62-63](), [bigcode_eval/tasks/santacoder_fim.py:128-129]()

## Conclusion

This document covered advanced usage patterns for the BigCode Evaluation Harness, including advanced model configuration, evaluation workflows, Docker-based secure evaluation, task-specific configurations, custom task creation, and performance optimization. These advanced features allow you to tailor the evaluation process to your specific needs and hardware capabilities.

For more specific information about individual tasks and benchmarks, see [Supported Tasks](#3).

---

# Page: Model Finetuning

# Model Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/APPS/README.md](finetuning/APPS/README.md)
- [finetuning/Code-to-text/README.md](finetuning/Code-to-text/README.md)
- [finetuning/CodeClone/README.md](finetuning/CodeClone/README.md)
- [finetuning/CodeComplex/README.md](finetuning/CodeComplex/README.md)
- [finetuning/CodeComplex/train.py](finetuning/CodeComplex/train.py)
- [finetuning/CodeDefect/README.md](finetuning/CodeDefect/README.md)
- [finetuning/README.md](finetuning/README.md)

</details>



This page documents the model finetuning capabilities available within the bigcode-evaluation-harness, explaining how to finetune models on various code-related tasks. For information about evaluating already trained models, see [Evaluation Pipeline](#2.1).

## Overview

The finetuning system provides infrastructure to fine-tune autoregressive language models on several code-related tasks across multiple programming languages. The implementation leverages Hugging Face's [Trainer](https://huggingface.co/docs/transformers/main_classes/trainer) API, which supports distributed training on multiple GPUs.

```mermaid
flowchart TD
    subgraph "Finetuning System"
        TrainScript["train.py / apps_train.py"]
        HFTrainer["Hugging Face Trainer"]
        ModelOutput["Fine-tuned Model"]
        
        TrainScript --> |"configures"| HFTrainer
        HFTrainer --> |"produces"| ModelOutput
    end
    
    subgraph "External Components"
        PretrainedModel["Pre-trained Model"]
        Dataset["Task Dataset"]
        HFHub["Hugging Face Hub"]
        WandB["Weights & Biases"]
    end
    
    PretrainedModel --> TrainScript
    Dataset --> TrainScript
    ModelOutput --> |"can be pushed to"| HFHub
    HFTrainer --> |"logs metrics to"| WandB
    
    ModelOutput --> |"used for"| Evaluation["Evaluation Harness"]
```

Sources: [finetuning/README.md](), [finetuning/CodeComplex/train.py:102-139]()

## Supported Finetuning Tasks

The repository includes support for finetuning on the following tasks:

| Task | Language | Type | Description |
|------|----------|------|-------------|
| APPS | Python | Code Generation | Similar to HumanEval/MBPP but more challenging |
| CodeComplex | Java | Classification | Predict algorithmic complexity (7 classes) |
| CodeClone | Java | Binary Classification | Predict semantic equivalence of code pairs |
| CodeDefect | C | Binary Classification | Detect insecure/vulnerable code |
| Code-to-text | Python, Go, Java, Javascript, PHP, Ruby | Generation | Generate natural language comments from code |

Sources: [finetuning/README.md:1-12]()

## Finetuning Workflow

The general workflow for finetuning a model follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Script as "Training Script"
    participant Trainer as "HF Trainer"
    participant Model as "Model"
    participant Dataset as "Dataset"
    participant WandB as "Weights & Biases"
    
    User->>Script: Run with parameters
    Script->>Dataset: Load and preprocess
    Script->>Model: Initialize pretrained model
    
    Script->>Trainer: Configure training arguments
    Note over Trainer: batch size, learning rate, epochs, etc.
    
    Trainer->>Model: Start training
    loop For each epoch
        Trainer->>Dataset: Get batch
        Trainer->>Model: Forward pass
        Trainer->>Model: Backward pass
        Trainer->>WandB: Log metrics
    end
    
    Trainer->>Model: Evaluate on test set
    Trainer->>Script: Return results
    
    opt If push_to_hub=True
        Script->>Model: Push to Hugging Face Hub
    end
    
    Script->>User: Report final metrics
```

Sources: [finetuning/CodeComplex/train.py:55-142](), [finetuning/CodeDefect/README.md:12-21]()

## Setup and Configuration

Before finetuning, you need to set up your environment:

1. Login to Weights & Biases for experiment tracking:
   ```bash
   wandb login
   ```

2. Login to Hugging Face Hub (if you want to push your model):
   ```bash
   huggingface-cli login
   ```

Each finetuning task has a dedicated training script with command-line arguments for customization:

```mermaid
classDiagram
    class TrainingArguments {
        +output_dir: str
        +learning_rate: float
        +lr_scheduler_type: str
        +evaluation_strategy: str
        +save_strategy: str
        +per_device_train_batch_size: int
        +per_device_eval_batch_size: int
        +num_train_epochs: int
        +gradient_accumulation_steps: int
        +weight_decay: float
        +metric_for_best_model: str
        +report_to: str
    }
    
    class CommandLineArgs {
        +model_ckpt: str
        +num_epochs: int
        +batch_size: int
        +gradient_accumulation_steps: int
        +freeze: bool
        +learning_rate: float
        +seed: int
        +lr_scheduler_type: str
        +num_warmup_steps: int
        +weight_decay: float
        +output_dir: str
        +push_to_hub: bool
        +model_hub_name: str
    }
    
    CommandLineArgs --> TrainingArguments : "configures"
```

Sources: [finetuning/CodeComplex/train.py:12-29](), [finetuning/CodeComplex/train.py:102-117]()

## Task-Specific Implementations

### APPS (Python Code Generation)

The APPS dataset provides a more challenging alternative to HumanEval and MBPP for Python code generation. It's common to evaluate models on APPS after finetuning on its training split.

Example command:
```bash
python apps_train.py \
    --model_ckpt BigCode/gpt_345_python_any_license \
    --num_epochs 10 \
    --batch_size 2 \
    --gradient_accumulation_steps 16 \
    --learning_rate 5e-5 \
    --eval_freq 250 \
    --fp16
```

Note: With these settings, finetuning takes approximately 11 hours on 4 A100 GPUs.

Sources: [finetuning/APPS/README.md]()

### CodeComplex (Java Complexity Classification)

This task involves predicting the algorithmic complexity of Java programs among 7 possible complexity classes.

```mermaid
flowchart LR
    subgraph "CodeComplex Finetuning"
        LoadDataset["Load codecomplex dataset"]
        Tokenize["Tokenize code samples"]
        InitModel["Initialize sequence classification model"]
        Train["Train model"]
        Evaluate["Evaluate accuracy"]
    end
    
    LoadDataset --> |"train_test_split"| Tokenize
    Tokenize --> InitModel
    InitModel --> Train
    Train --> Evaluate
    
    subgraph "Model Configuration"
        Params["num_labels=7"]
        FreezeLayers["Freeze encoder layers (optional)"]
    end
    
    Params --> InitModel
    FreezeLayers --> InitModel
```

Example command:
```bash
python train.py \
    --model_ckpt microsoft/unixcoder-base-nine \
    --num_epochs 60 \
    --num_warmup_steps 10 \
    --batch_size 8 \
    --learning_rate 5e-4
```

Sources: [finetuning/CodeComplex/README.md](), [finetuning/CodeComplex/train.py:70-76]()

### CodeDefect (C Vulnerability Detection)

This task involves binary classification to predict whether C code contains security vulnerabilities.

Example command:
```bash
python train.py \
    --model_ckpt microsoft/unixcoder-base-nine \
    --num_epochs 30 \
    --batch_size 8 \
    --num_warmup_steps 10 \
    --learning_rate 5e-4 \
    --push_to_hub True
```

Sources: [finetuning/CodeDefect/README.md]()

### CodeClone (Java Code Equivalence)

This task involves binary classification to predict the semantic equivalence of two Java code snippets.

Example command:
```bash
python train.py \
    --model_ckpt microsoft/unixcoder-base-nine \
    --num_epochs 30 \
    --batch_size 8 \
    --num_warmup_steps 10 \
    --learning_rate 5e-4 \
    --push_to_hub True
```

Sources: [finetuning/CodeClone/README.md]()

### Code-to-text (Comment Generation)

This task involves generating natural language comments from code snippets in multiple programming languages.

```mermaid
flowchart TD
    subgraph "Code-to-text Workflow"
        Input["Code as input"]
        Output["Docstring as output/label"]
        Model["Language Model"]
        
        Input --> Model
        Model --> Output
    end
    
    subgraph "Evaluation"
        Prompt["2-shot prompt format:
        Generate comments for these code snippets:
        Code: $CODE1
        Comment: $DOCSTRING1
        
        Code: $CODE2
        Comment: $DOCSTRING2
        
        Code: $CODE
        Comment:"]
    end
```

Example command:
```bash
python train.py \
    --model_ckpt codeparrot/codeparrot-small \
    --language Python \
    --num_epochs 30 \
    --batch_size 8 \
    --num_warmup_steps 10 \
    --learning_rate 5e-4 \
    --push_to_hub True
```

For evaluation, a 2-shot format is used where examples of code and corresponding comments are provided before the test case.

Sources: [finetuning/Code-to-text/README.md]()

## Code Structure and Implementation Details

The finetuning system follows a consistent pattern across different tasks:

```mermaid
classDiagram
    class TrainingScript {
        +get_args()
        +compute_metrics()
        +tokenize()
        +main()
    }
    
    class Dataset {
        +load_dataset()
        +train_test_split()
        +map()
    }
    
    class Model {
        +AutoModelForSequenceClassification
        +AutoModelForCausalLM
    }
    
    class Trainer {
        +train()
        +evaluate()
        +add_callback()
        +push_to_hub()
    }
    
    TrainingScript --> Dataset : "loads and processes"
    TrainingScript --> Model : "initializes"
    TrainingScript --> Trainer : "configures"
    Trainer --> Model : "trains"
    Dataset --> Trainer : "provides data"
```

Common implementation patterns include:

1. Command-line argument parsing for training parameters
2. Dataset loading and preprocessing
3. Model initialization and configuration
4. Training with Hugging Face Trainer
5. Evaluation on test set
6. Optional pushing to Hugging Face Hub

Sources: [finetuning/CodeComplex/train.py]()

## Integration with Evaluation Harness

After finetuning a model, it can be evaluated using the main evaluation harness to assess its performance on specific benchmarks. The workflow typically involves:

1. Finetuning the model on a specific task
2. Evaluating the finetuned model using the evaluation harness
3. Optionally submitting results to the leaderboard (see [Leaderboard Submission](#4.2))

This allows for a complete workflow from model finetuning to evaluation and benchmarking.

Sources: [finetuning/README.md:10-12]()

---

# Page: Leaderboard Submission

# Leaderboard Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leaderboard/README.md](leaderboard/README.md)
- [leaderboard/group_jsons.py](leaderboard/group_jsons.py)
- [leaderboard/multiple_eval.slurm](leaderboard/multiple_eval.slurm)
- [leaderboard/throughput_config.yaml](leaderboard/throughput_config.yaml)

</details>



This page provides a comprehensive guide for submitting evaluation results to the public Multilingual Code Evaluation LeaderBoard. It covers the process of preparing evaluation metrics, organizing results, and submitting them to the leaderboard. For information about running evaluations, see [Evaluation Pipeline](#2.1). For details on creating custom tasks, see [Custom Task Creation](#4.3).

## Overview of the Leaderboard System

The BigCode project maintains a public leaderboard for comparing model performance on code generation tasks across multiple programming languages. The leaderboard displays results for HumanEval (Python) and various languages from the MultiPL-E benchmark, focusing on the pass@1 metric.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        direction LR
        A["Run Evaluation"] --> B["Generate Code"]
        B --> C["Execute Code"]
        C --> D["Calculate Metrics"]
    end

    subgraph "Submission Process"
        direction LR
        E["Collect Metrics"] --> F["Process with group_jsons.py"]
        F --> G["Create Submission JSON"]
        G --> H["Submit to Leaderboard"]
    end

    D --> E
```

Sources: [leaderboard/README.md:10-14]()

## Prerequisites for Submission

Before submitting to the leaderboard, you need to:

1. Run evaluations on all required benchmarks
2. Have all metric files in JSON format
3. Have a Hugging Face account for submission

The leaderboard expects results for the following tasks:
- HumanEval (Python)
- MultiPL-E languages (JavaScript, Java, C++, Swift, PHP, D, Julia, Lua, R, Racket, Rust)

Sources: [leaderboard/README.md:16-17](), [leaderboard/group_jsons.py:17-18]()

## Preparing Your Evaluation Results

### Directory Structure

To organize your evaluation results, create two directories:
- `generations_$model` - for storing generated code
- `metrics_$model` - for storing evaluation metrics

```bash
mkdir generations_$model
mkdir metrics_$model
```

Where `$model` is your model's name.

Sources: [leaderboard/README.md:22-27]()

### Running Evaluations

The evaluation process has two main steps:

1. **Generation**: Creating code solutions for each benchmark
2. **Execution**: Running and evaluating the solutions

```mermaid
sequenceDiagram
    participant User
    participant EvalHarness as "Evaluation Harness"
    participant DockerEnv as "Docker Container"
    participant MetricsProcessor as "group_jsons.py"
    participant Leaderboard
    
    User->>EvalHarness: Run generation step (with GPU)
    EvalHarness->>User: Save generations to JSON
    User->>DockerEnv: Run execution step
    DockerEnv->>User: Save metrics to JSON
    User->>MetricsProcessor: Process metrics
    MetricsProcessor->>User: Create submission JSON
    User->>Leaderboard: Submit results
```

Sources: [leaderboard/README.md:29-31]()

## Processing Metrics for Submission

After running evaluations, you'll have a collection of JSON files in your `metrics_$model` directory. These need to be processed into a single submission file using the `group_jsons.py` script.

### Using group_jsons.py

The script consolidates individual metric files into a single JSON file suitable for leaderboard submission:

```bash
python group_jsons.py \
    --metrics_path metrics_$model \
    --model $model \
    --org $org \
    --username $your_hf_username
```

Where:
- `metrics_path`: Directory containing your metric JSON files
- `model`: Name of your model
- `org`: Hugging Face organization hosting the model
- `username`: Your Hugging Face username

This creates a file named `$org_$model_$username.json` with all your results.

Sources: [leaderboard/README.md:132-136](), [leaderboard/group_jsons.py:1-42]()

### Submission JSON Structure

The generated JSON file follows this structure:

```json
{
  "results": [
    {"task": "humaneval", "pass@1": 0.85},
    {"task": "multiple-js", "pass@1": 0.73},
    ...
  ],
  "meta": {
    "model": "organization/model_name"
  }
}
```

Each task in the results array contains the task name and its pass@1 score.

Sources: [leaderboard/group_jsons.py:19-36]()

## Data Flow from Evaluation to Submission

The following diagram illustrates how data flows from running evaluations to leaderboard submission:

```mermaid
graph TD
    subgraph "Evaluation Phase"
        RunEval["main.py (generation)"]
        GenFile["generations_$model/*.json"]
        DockerExec["Docker Execution Environment"]
        MetricFile["metrics_$model/*.json"]
        
        RunEval -->|"--save_generations_path"| GenFile
        GenFile -->|"--load_generations_path"| DockerExec
        DockerExec -->|"--metric_output_path"| MetricFile
    end
    
    subgraph "Processing Phase"
        GroupJSON["group_jsons.py"]
        SubmissionJSON["$org_$model_$username.json"]
        
        MetricFile -->|"--metrics_path"| GroupJSON
        GroupJSON -->|Creates| SubmissionJSON
    end
    
    subgraph "Submission Phase"
        LeaderboardUI["Leaderboard UI"]
        
        SubmissionJSON --> LeaderboardUI
    end
```

Sources: [leaderboard/README.md:39-130](), [leaderboard/group_jsons.py:1-42]()

## Submitting to the Leaderboard

1. Go to the [Multilingual Code Evaluation LeaderBoard](https://huggingface.co/spaces/bigcode/multilingual-code-evals)
2. Navigate to the "Submit here" section
3. Upload your submission JSON file
4. For credibility, you're encouraged to also submit your generations JSON files

Sources: [leaderboard/README.md:132-139]()

## Advanced: Model-Specific Considerations

Some models may require special handling during evaluation:

### Models with Language Prefixes

Models like CodeGeeX2-6b require language-specific prefixes for proper generation:

```bash
# Example prefix for Python
prefix="language: # Python"
```

Add the prefix with the `--prefix` argument when running the evaluation.

### Models with Special Configuration

Models like replit-code-v1-3b require specific model configuration parameters:

```bash
# Use the --automodel_kwargs parameter to pass configuration
--automodel_kwargs '{"attn_config": {"alibi": true, ...}}'
```

Sources: [leaderboard/README.md:141-201]()

## Bonus: Performance Metrics

For throughput and peak memory measurements, you can use [optimum-benchmark](https://github.com/huggingface/optimum-benchmark):

```bash
cp throughput_config.yaml optimum-benchmark/examples
optimum-benchmark --config-dir examples --config-name throughput_config model=$org/$model device=$device benchmark.input_shapes.batch_size=$batch
```

The configuration file provided in `leaderboard/throughput_config.yaml` includes settings for measuring:
- Memory usage during generation
- Throughput when generating 1000 tokens

Sources: [leaderboard/README.md:204-212](), [leaderboard/throughput_config.yaml:1-38]()

## Technical Implementation Details

```mermaid
classDiagram
    class GroupJSONProcessor {
        +process_metrics(metrics_path)
        +create_submission_json(results)
        +save_json(filename)
    }
    
    class EvaluationHarness {
        +generate_code(model, task)
        +execute_code(generations_path)
        +save_metrics(metrics_path)
    }
    
    class LeaderboardSubmission {
        +validate_submission(json)
        +update_leaderboard(submission)
        +display_results()
    }
    
    EvaluationHarness --> GroupJSONProcessor: metrics files
    GroupJSONProcessor --> LeaderboardSubmission: submission json
```

The technical workflow involves three main components:
1. The **Evaluation Harness** that generates and evaluates code
2. The **GroupJSONProcessor** (implemented in `group_jsons.py`) that consolidates metrics
3. The **LeaderboardSubmission** system that processes and displays results

Sources: [leaderboard/group_jsons.py:1-42](), [leaderboard/README.md:132-139]()

## Common Issues and Troubleshooting

| Issue | Possible Solution |
|-------|-------------------|
| Missing metrics for some tasks | Ensure you've run evaluations for all required languages |
| Invalid task names | Check that task names match the expected format (e.g., "humaneval" for Python, "multiple-js" for JavaScript) |
| Low generation quality | Try adjusting temperature (recommended: 0.2) or increasing max_length_generation |
| Out of memory errors | Reduce batch size or use a smaller precision (bf16/fp16) |
| Docker execution fails | Ensure you're using the correct Docker image (`evaluation-harness-multiple`) |

Sources: [leaderboard/README.md:86-129](), [leaderboard/group_jsons.py:17-18]()

---

# Page: Custom Task Creation

# Custom Task Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bigcode_eval/tasks/codexglue_text_to_text.py](bigcode_eval/tasks/codexglue_text_to_text.py)
- [bigcode_eval/tasks/conala.py](bigcode_eval/tasks/conala.py)
- [bigcode_eval/tasks/concode.py](bigcode_eval/tasks/concode.py)
- [bigcode_eval/tasks/gsm.py](bigcode_eval/tasks/gsm.py)
- [docs/guide.md](docs/guide.md)
- [templates/new_task.py](templates/new_task.py)

</details>



This document provides detailed instructions for creating and integrating new evaluation tasks into the bigcode-evaluation-harness framework. It covers the entire process from setting up the environment to implementing the required methods, registering your task, and testing it with models.

For information about using existing tasks for evaluation, see [Supported Tasks](#3).

## Overview of Task System Architecture

The evaluation harness uses a flexible task system where each benchmark is implemented as a `Task` class. When creating a custom task, you'll need to extend this base class and implement several required methods to handle dataset loading, prompt generation, and evaluation.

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
    
    class CustomTask {
        +DATASET_PATH: str
        +DATASET_NAME: str
        +__init__()
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    Task <|-- CustomTask
```

Sources: [docs/guide.md:1-43](). [templates/new_task.py:1-43]()

## Task Creation Workflow

Creating a new task involves several steps, from setting up your environment to registering your task in the task registry:

```mermaid
flowchart TD
    A["Fork/Clone Repository"] --> B["Create New Branch"]
    B --> C["Copy Task Template"]
    C --> D["Implement Task Class"]
    D --> E["Register Task"]
    E --> F["Test Task"]
    F --> G["Document Task"]
    G --> H["Submit PR"]
    
    subgraph "Task Implementation"
        D1["Define Dataset Path"] --> D2["Implement get_dataset()"]
        D2 --> D3["Implement get_prompt()"]
        D3 --> D4["Implement get_reference()"]
        D4 --> D5["Implement postprocess_generation()"]
        D5 --> D6["Implement process_results()"]
    end
    
    D --> D1
```

Sources: [docs/guide.md:5-15]()

## Setting Up Your Environment

To start creating a custom task, you'll need to set up your development environment:

1. Fork the repository
2. Clone your fork locally
3. Create a new branch for your task
4. Install the requirements

```bash
# After forking...
git clone https://github.com/bigcode-project/bigcode-evaluation-harness.git
cd bigcode-evaluation-harness
git checkout -b <task-name>
pip install -r requirements.txt
```

Sources: [docs/guide.md:5-15]()

## Creating Your Task File

The next step is to create a new Python file for your task based on the provided template:

```bash
cp template/new_task.py bigcode_eval/tasks/<task-name>.py
```

Sources: [docs/guide.md:17-23]()

## Implementing the Task Class

Custom tasks must inherit from the base `Task` class and implement several required methods:

```mermaid
flowchart TD
    TaskInitialization["Task Initialization"] --> DefineDataset["Define Dataset Path & Name"]
    DefineDataset --> DefineParams["Define Parameters\n(stop_words, requires_execution)"]
    DefineParams --> ImplementMethods["Implement Required Methods"]
    
    subgraph "Required Methods"
        M1["get_dataset()"] --> M2["get_prompt()"]
        M2 --> M3["get_reference()"]
        M3 --> M4["postprocess_generation()"]
        M4 --> M5["process_results()"]
    end
    
    ImplementMethods --> M1
    
    subgraph "Optional Methods"
        O1["fewshot_examples()"]
    end
    
    ImplementMethods --> O1
```

Sources: [docs/guide.md:26-38](). [templates/new_task.py:17-42]()

### Task Documentation

Start your task file with a comprehensive docstring that explains the task, links to relevant papers, and provides a short description:

```python
"""
<Paper title>
<Paper PDF URL>

<Short description of task>

Homepage: <URL to task's homepage>
"""
```

Sources: [docs/guide.md:26-38](). [templates/new_task.py:4-9]()

### Data Handling

Tasks use the Hugging Face `datasets` library for data management. Specify your dataset by setting the `DATASET_PATH` and `DATASET_NAME` class variables:

```python
class TaskName(Task):
    DATASET_PATH = "..."  # Name of dataset in HF Hub
    DATASET_NAME = "..."  # Name of subset (or None)
```

Then implement `get_dataset()` to return the evaluation split of your dataset:

```python
def get_dataset(self):
    return self.dataset["test"]  # Or another appropriate split
```

Sources: [docs/guide.md:40-61](). [templates/new_task.py:19-37]()

### Task Initialization

Initialize your task with appropriate parameters:

```python
def __init__(self):
    super().__init__(
        stop_words=["\n"],  # Stop sequences for generation
        requires_execution=True,  # Whether evaluation requires code execution
    )
```

The `stop_words` parameter defines sequences that signal the end of generation, while `requires_execution` indicates whether the task requires executing generated code to evaluate it.

Sources: [docs/guide.md:63-71](). [templates/new_task.py:26-32]()

### Prompt Generation

The `get_prompt()` method formats a single example from your dataset into a prompt for the language model:

```python
def get_prompt(self, doc):
    """
    Creates a prompt from a dataset example.
    
    :param doc: dict - A single example from the dataset
    :return: str - The formatted prompt
    """
    # Format your prompt based on the document fields
    return f"..."
```

Sources: [docs/guide.md:73-82](). [templates/new_task.py:44-52]()

### Few-shot Examples

If your task uses few-shot examples, implement the `fewshot_examples()` method to load them:

```python
def fewshot_examples(self):
    """Loads few-shot examples for the task"""
    with open("bigcode_eval/tasks/few_shot_examples/<task_name>_few_shot_prompts.json", "r") as file:
        examples = json.load(file)
    return examples
```

Few-shot examples should be stored in a JSON file in the `bigcode_eval/tasks/few_shot_examples` directory.

Sources: [docs/guide.md:84-91](). [bigcode_eval/tasks/gsm.py:105-112](). [bigcode_eval/tasks/conala.py:49-55]()

### Reference Solutions

The `get_reference()` method extracts the reference solution or expected output from a dataset example:

```python
def get_reference(self, doc):
    """
    Extracts the reference solution from a dataset example.
    
    :param doc: dict - A single example from the dataset
    :return: str - The reference solution
    """
    return doc["solution"]  # Or another appropriate field
```

Sources: [docs/guide.md:92-98](). [templates/new_task.py:54-62]()

### Generation Post-processing

The `postprocess_generation()` method cleans up model-generated text to make it suitable for evaluation:

```python
def postprocess_generation(self, generation, idx):
    """
    Cleans up model generation for evaluation.
    
    :param generation: str - Raw model generation
    :param idx: int - Index of the example in the dataset
    :return: str - Cleaned generation
    """
    # Clean up the generation (e.g., extract only the code part)
    return generation
```

Sources: [docs/guide.md:100-107](). [templates/new_task.py:64-74]()

### Evaluation

The `process_results()` method compares generations against references and computes evaluation metrics:

```python
def process_results(self, generations, references):
    """
    Evaluates generated solutions against references.
    
    :param generations: list(list(str)) - List of generated solutions
    :param references: list(str) - List of reference solutions
    :return: dict - Dictionary of metrics
    """
    # Compute metrics (e.g., accuracy, BLEU, etc.)
    return {"metric_name": value}
```

Sources: [docs/guide.md:109-116](). [templates/new_task.py:76-89]()

## Data Flow in Custom Tasks

The following diagram illustrates how data flows through a custom task during evaluation:

```mermaid
flowchart TD
    Dataset["HF Dataset"] -->|"get_dataset()"| SampledExamples["Test Examples"]
    SampledExamples -->|"get_prompt(doc)"| ModelPrompt["Model Prompt"]
    ModelPrompt --> ModelGeneration["Raw Model Generation"]
    SampledExamples -->|"get_reference(doc)"| ReferenceOutput["Reference Solutions"]
    
    ModelGeneration -->|"postprocess_generation()"| CleanedGeneration["Cleaned Generation"]
    
    CleanedGeneration --> Evaluation["Evaluation"]
    ReferenceOutput --> Evaluation
    
    Evaluation -->|"process_results()"| Metrics["Evaluation Metrics"]
```

Sources: [docs/guide.md:40-116](). [bigcode_eval/tasks/conala.py](). [bigcode_eval/tasks/concode.py]()

## Task Types and Evaluation Methods

Different types of tasks require different evaluation approaches:

```mermaid
flowchart TD
    CustomTask["Custom Task"] --> TaskType{"Task Type"}
    
    TaskType -->|"Code Generation\nwith Unit Tests"| ExecutionBased["Execution-based\nEvaluation"]
    TaskType -->|"Code Generation\nwithout Tests"| TextBased["Text-based\nEvaluation"]
    TaskType -->|"Text Generation"| MetricBased["Metric-based\nEvaluation"]
    
    ExecutionBased --> Pass["Pass@k"]
    
    TextBased --> BLEU["BLEU Score"]
    TextBased --> ExactMatch["Exact Match"]
    
    MetricBased --> Rouge["ROUGE"]
    MetricBased --> Perplexity["Perplexity"]
```

Sources: [bigcode_eval/tasks/conala.py:95-108](). [bigcode_eval/tasks/gsm.py:173-186]()

## Common Evaluation Metrics

| Task Type | Common Metrics | HF Library | Example Use Case |
|-----------|----------------|------------|-----------------|
| Code generation with tests | Pass@k | `code_eval` | HumanEval, MBPP |
| Code translation | BLEU | `bleu` | Concode, CoNaLa |
| Text-to-code | BLEU | `bleu` | CodeXGLUE |
| Code-to-text | ROUGE | `rouge` | Code summarization |
| Reasoning | Accuracy | Custom | GSM, PAL |

Sources: [docs/guide.md:109-116](). [bigcode_eval/tasks/conala.py:95-108](). [bigcode_eval/tasks/codexglue_text_to_text.py:111-124]()

## Registering Your Task

To make your task available for use, you need to register it in the task registry. Open `bigcode_eval/tasks/__init__.py` and:

1. Import your task module
2. Add an entry to the `TASK_REGISTRY` dictionary

```python
# In bigcode_eval/tasks/__init__.py
from bigcode_eval.tasks import your_task_name

TASK_REGISTRY = {
    # Existing tasks...
    "your-task-name": your_task_name.YourTaskClass,
}
```

Sources: [docs/guide.md:118-121]()

## Creating Task Families

For tasks that have variants (e.g., multiple languages or evaluation modes), you can create task families using factory functions:

```mermaid
flowchart TD
    BaseTask["Base Task Class"] --> TaskFactory["Task Factory Function"]
    TaskFactory -->|"Creates multiple\ntask instances"| TaskRegistry["Task Registry"]
    
    TaskRegistry --> Task1["task-variant1"]
    TaskRegistry --> Task2["task-variant2"]
    TaskRegistry --> TaskN["task-variantN"]
```

Sources: [bigcode_eval/tasks/gsm.py:50-63](). [bigcode_eval/tasks/codexglue_text_to_text.py:30-38]()

Example for creating multiple task variants:

```python
def create_all_tasks():
    """Creates a dictionary of tasks for all variants
    :return: {task_name: task}
    """
    variants = ["variant1", "variant2", "variant3"]
    
    return {
        f"task-{variant}": create_task(variant)
        for variant in variants
    }

def create_task(variant):
    class VariantTask(BaseTask):
        def __init__(self, **kwargs):
            super().__init__(variant, **kwargs)
    
    return VariantTask
```

Sources: [bigcode_eval/tasks/gsm.py:50-63](). [bigcode_eval/tasks/codexglue_text_to_text.py:30-46]()

## Testing and Documentation

Before submitting your task, ensure:

1. It passes all unit tests:
```bash
pytest
```

2. Your code is properly formatted:
```bash
black bigcode_eval/tasks/<task-name>.py
```

3. You've documented your task, including advised parameters for execution from literature.

Sources: [docs/guide.md:123-142]()

## Pull Request Guidelines

When submitting a pull request for your task:

1. Specify whether you followed the original paper's approach or introduced changes
2. If possible, evaluate some public models and compare to published results
3. For tasks without published results, verify proper evaluation by testing with a good code generation model

Sources: [docs/guide.md:144-149]()

## Conclusion

Creating a custom task allows you to evaluate code generation models on new benchmarks and datasets. By following this guide, you can contribute to the growing ecosystem of code evaluation benchmarks in the bigcode-evaluation-harness framework.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/data/pal-gsm8k-greedy_eval_gens.json](tests/data/pal-gsm8k-greedy_eval_gens.json)
- [tests/data/pal-gsm8k-greedy_prompt.json](tests/data/pal-gsm8k-greedy_prompt.json)
- [tests/test_generation_evaluation.py](tests/test_generation_evaluation.py)
- [tests/test_prompts.py](tests/test_prompts.py)

</details>



This guide provides essential information for developers who want to contribute to or extend the BigCode Evaluation Harness. It covers the system architecture from a developer's perspective, key extension points, contribution workflow, and development best practices.

For information about the testing infrastructure and how to write tests, see [Testing Framework](#5.1). For details on the repository organization, see [Project Structure](#5.2).

## System Architecture for Developers

The BigCode Evaluation Harness uses a modular architecture designed for extensibility. Understanding this architecture is essential for effective development work.

### Core Components

```mermaid
classDiagram
    class Evaluator {
        -model
        -tokenizer
        -args
        +generate_text(task_name)
        +evaluate(task_name)
        +save_json_files()
    }
    
    class Task {
        +DATASET_PATH
        +DATASET_NAME
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation()
        +process_results()
    }
    
    class TaskRegistry {
        +register_task()
        +get_task()
    }
    
    class CodeExecutor {
        +check_correctness()
        +compute_code_eval()
    }
    
    class EvalArguments {
        +model
        +allow_code_execution
        +generation_only
        +...
    }
    
    Evaluator --> Task : uses
    Evaluator --> CodeExecutor : may use
    Task ..> TaskRegistry : registered in
    Evaluator o-- EvalArguments : configured by
```

Sources: [tests/test_generation_evaluation.py:9-11]()

### Evaluation Flow

```mermaid
flowchart TD
    A["EvalArguments\n(Configuration)"] --> B["Evaluator\n(Orchestration)"]
    B --> C{"Operation Mode?"}
    
    C -->|"Generation Only"| D["Load Task"]
    C -->|"Evaluation Only"| E["Load Task & Generations"]
    C -->|"Generate & Evaluate"| F["Load Task"]
    
    D --> G["Generate Code\n(model.generate)"]
    E --> I["Evaluate Generations\n(process_results)"]
    F --> H["Generate Code\n(model.generate)"]
    
    G --> J["Save Generations"]
    H --> K["Execute & Evaluate\n(process_results)"]
    
    K --> L["Return Metrics"]
    I --> L
```

Sources: [tests/test_generation_evaluation.py:84-108]()

## Development Environment Setup

### Prerequisites

- Python 3.8 or higher
- Git
- A GitHub account (for contributions)

### Setting Up Your Environment

1. Fork and clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install in development mode:
   ```bash
   pip install -e .
   ```

## Key Extension Points

The BigCode Evaluation Harness is designed with several extension points for developers:

```mermaid
flowchart TD
    Dev["Developer"] --> EP["Extension Points"]
    
    EP --> CustomTask["1. New Task"]
    EP --> ModelSupport["2. New Model Support"]
    EP --> Metrics["3. Custom Metrics"]
    EP --> Execution["4. Execution Environment"]
    
    CustomTask --> |"inherit from Task\nimplement methods\nregister with @register_task"| TaskRegistry["Task Registry"]
    ModelSupport --> |"extend model loading\nadd tokenizer support"| MainScript["main.py"]
    Metrics --> |"enhance process_results()\nadd metric calculation"| Task["Task Implementation"]
    Execution --> |"customize code execution\nadd security measures"| CodeExecutor["Code Executor"]
```

Sources: [tests/test_generation_evaluation.py:1-24]()

### 1. Adding a New Evaluation Task

Tasks define how code is generated, evaluated, and scored for specific benchmarks. To add a new task:

1. Create a new task class that inherits from the base `Task` class
2. Implement the required methods:
   - `get_dataset()`: Load and preprocess the evaluation dataset
   - `get_prompt(doc)`: Generate the prompt for a given document
   - `get_reference(doc)`: Extract the reference solution
   - `postprocess_generation(generation, idx)`: Clean up generated code
   - `process_results(generations, references)`: Compute evaluation metrics
3. Register the task with the `@register_task` decorator

#### Task Implementation Pattern

```python
from bigcode_eval.base import Task
from bigcode_eval.tasks import register_task

@register_task("your-new-task-name")
class YourNewTask(Task):
    DATASET_PATH = "path/to/dataset"
    DATASET_NAME = "dataset_name"
    
    def get_dataset(self):
        # Load and return the dataset
        pass
        
    def get_prompt(self, doc):
        # Generate and return the formatted prompt
        pass
        
    def get_reference(self, doc):
        # Return the reference solution
        pass
        
    def postprocess_generation(self, generation, idx):
        # Clean up the generated code
        pass
        
    def process_results(self, generations, references):
        # Compute and return metrics
        return {"metric_name": metric_value}
```

Sources: [tests/test_prompts.py:1-21]()

### 2. Supporting New Model Architectures

To add support for new model architectures:

1. Extend the model loading logic in `main.py`
2. Configure tokenizer initialization appropriately
3. Ensure compatibility with the generation parameters expected by the `Evaluator`

The test files show how models are typically set up:

```python
def setup():
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    tokenizer.pad_token = tokenizer.eos_token
    accelerator = Accelerator()
    return model, tokenizer, accelerator
```

Sources: [tests/test_generation_evaluation.py:60-67]()

### 3. Adding New Evaluation Metrics

To implement new evaluation metrics:

1. Enhance a task's `process_results` method to compute your new metric
2. Return the metric alongside other metrics in the results dictionary
3. Add tests to verify the metric calculation

Example from test files:

```python
REF_EVAL_SCORES = {
    "humaneval": {"pass@1": 0.25},
    "mbpp": {"pass@1": 0.25},
    "pal-gsm8k-greedy": {"accuracy": 1.0, "num_failed_execution": 0},
}
```

Sources: [tests/test_generation_evaluation.py:20-24]()

### 4. Customizing the Code Execution Environment

For security and reproducibility, the framework uses a sandboxed execution environment. To customize:

1. Modify the code execution logic
2. Add or update security measures
3. Implement new timeout or resource limit controls

## Contribution Workflow

### Step 1: Set Up Your Development Environment

As described in the setup section above.

### Step 2: Create a Branch for Your Changes

```bash
git checkout -b feature/your-feature-name
```

### Step 3: Implement Your Changes

Follow the extension patterns described above and ensure compatibility with existing components.

### Step 4: Test Your Changes

Write tests for your changes and run existing tests:

```bash
pytest tests/
```

See [Testing Framework](#5.1) for more details on writing and running tests.

### Step 5: Submit a Pull Request

1. Push your changes to your fork
2. Create a pull request with a clear description of your changes
3. Address any feedback from the review process

## Development Best Practices

### Code Style and Documentation

- Follow PEP 8 for Python code style
- Document classes and functions with docstrings
- Use type hints where appropriate

### Testing

- Write tests for all new functionality
- Create test data files for expected inputs/outputs
- Test both generation and evaluation paths

### Configuration and Arguments

The `EvalArguments` class is central to configuring the evaluation behavior. When extending the framework, consider whether you need to add new arguments:

```python
def update_args(args):
    args.model = "model_name"
    args.allow_code_execution = True
    args.save_generations = False
    # Other configuration options
    return args
```

Sources: [tests/test_generation_evaluation.py:27-57]()

### Working with Test Files

Test files are stored in `tests/data/` and include:
- Generation examples
- Reference solutions
- Expected prompts
- Expected evaluation results

```python
def load_generation_examples(task):
    with open(f"tests/data/{task}_gen_gens.json") as fp:
        gens = json.load(fp)
    with open(f"tests/data/{task}_gen_refs.json") as fp:
        refs = json.load(fp)
    return gens, refs
```

Sources: [tests/test_generation_evaluation.py:70-76](), [tests/test_prompts.py:10-13]()

## Debugging and Development Tips

### Testing with a Small Model

For faster iteration during development, use a small test model:

```python
TEST_MODEL = "hf-internal-testing/tiny-random-gpt2"
```

Sources: [tests/test_generation_evaluation.py:19]()

### Testing in Different Modes

The framework supports different operational modes:

1. **Generation Only**: Set `args.generation_only = True`
2. **Evaluation Only**: Set `args.load_generations_path` to a JSON file with generations
3. **Generation and Evaluation**: Leave both of the above unset

Sources: [tests/test_generation_evaluation.py:84-108]()

### Common Debugging Settings

```python
# Useful for debugging
args.limit = 2  # Only process 2 examples
args.postprocess = False  # Skip postprocessing for clearer output
args.save_generations = True  # Save generations for inspection
```

Sources: [tests/test_generation_evaluation.py:27-57]()

## Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| Model loading errors | Check model path and ensure tokenizer configuration is correct |
| Generation issues | Verify prompt formatting and generation parameters |
| Evaluation discrepancies | Check postprocessing logic and metric calculation |
| Memory issues | Reduce batch size or use gradient checkpointing |

Sources: [tests/test_generation_evaluation.py:1-108]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/data/pal-gsm8k-greedy_eval_gens.json](tests/data/pal-gsm8k-greedy_eval_gens.json)
- [tests/data/pal-gsm8k-greedy_prompt.json](tests/data/pal-gsm8k-greedy_prompt.json)
- [tests/test_generation_evaluation.py](tests/test_generation_evaluation.py)
- [tests/test_prompts.py](tests/test_prompts.py)

</details>



This page documents the testing infrastructure for the bigcode-evaluation-harness project. It explains how tests are organized, implemented, and how to create new tests when extending the framework. For information about the overall project structure, see [Project Structure](#5.2).

## Overview of Testing Approach

The testing framework for the bigcode-evaluation-harness employs a two-pronged approach:

1. **Functional testing**: Tests that verify the core functionality of generation and evaluation pipelines
2. **Prompt testing**: Tests that ensure prompts are correctly formatted for different tasks

The tests utilize a minimal model (`hf-internal-testing/tiny-random-gpt2`) and predefined reference outputs to validate functionality without requiring significant computational resources.

```mermaid
flowchart TD
    subgraph "Testing Framework Components"
        A["Functional Tests"] --> A1["Generation Testing"]
        A --> A2["Evaluation Testing"]
        B["Prompt Tests"] --> B1["Task-specific Prompt Tests"]
        C["Test Data"] --> C1["Reference Generations"]
        C --> C2["Reference Prompts"]
        C --> C3["Expected Metrics"]
    end
```

Sources: [tests/test_generation_evaluation.py:1-108](), [tests/test_prompts.py:1-21]()

## Test Structure and Organization

Tests are organized in the `tests/` directory with the following structure:

```mermaid
flowchart TD
    ROOT["tests/"] --> TEST_FILES["Test Files
    (Python modules)"]
    ROOT --> DATA["data/
    (Test Fixtures)"]
    
    TEST_FILES --> GEN_EVAL["test_generation_evaluation.py
    (Core functionality tests)"]
    TEST_FILES --> PROMPTS["test_prompts.py
    (Prompt format tests)"]
    
    DATA --> GENS["*_gen_gens.json
    (Generation outputs)"]
    DATA --> REFS["*_gen_refs.json
    (Reference solutions)"]
    DATA --> EVAL_GENS["*_eval_gens.json
    (Evaluation inputs)"] 
    DATA --> PROMPT_JSON["*_prompt.json
    (Reference prompts)"]
```

Sources: [tests/test_generation_evaluation.py:1-108](), [tests/test_prompts.py:1-21]()

## Core Testing Components

### Test Environment Setup

The testing framework uses a controlled environment with predefined settings:

```mermaid
classDiagram
    class TestSetup {
        +setup() Prepare test environment
        +update_args() Configure test arguments
        +load_generation_examples() Load test data
    }
    
    class TestEnvironment {
        -TinyRandomGPT2 model
        -Accelerator instance
        -EvalArguments with controlled settings
        -Temporary directory for outputs
    }
    
    TestSetup --> TestEnvironment: creates
```

The `setup()` function initializes a minimal model, tokenizer, and accelerator instance:

```python
def setup():
    model = AutoModelForCausalLM.from_pretrained(TEST_MODEL)
    tokenizer = AutoTokenizer.from_pretrained(TEST_MODEL)
    tokenizer.pad_token = tokenizer.eos_token
    configPath = os.path.join(TMPDIR, "default_config.yml")
    write_basic_config(save_location=configPath)
    accelerator = Accelerator()
    return model, tokenizer, accelerator
```

Sources: [tests/test_generation_evaluation.py:60-67]()

### Generation Testing

The generation testing pipeline validates that the model can generate text for various tasks. It tests the full generation pipeline while ensuring deterministic outputs for comparison:

```mermaid
sequenceDiagram
    participant test as test_generation()
    participant eval as Evaluator
    participant model as Model
    participant files as Test Files
    
    test->>eval: initialize(model, tokenizer, args)
    loop For each task in GEN_TASKS
        test->>eval: generate_text(task)
        eval->>model: generate code
        eval-->>test: generations, references
        test->>files: load_generation_examples(task)
        files-->>test: true_gens, true_refs
        test->>test: assert generations == true_gens
        test->>test: assert references == true_refs
    end
```

The test loads predefined generation examples and ensures that the generation pipeline produces exactly the expected outputs.

Sources: [tests/test_generation_evaluation.py:84-94]()

### Evaluation Testing

The evaluation testing validates that the metrics calculation is working correctly:

```mermaid
sequenceDiagram
    participant test as test_evaluation()
    participant eval as Evaluator
    participant files as Test Files
    
    loop For each task in EVAL_TASKS
        test->>test: Set load_generations_path
        test->>eval: initialize(accelerator, None, None, args)
        test->>eval: evaluate(task)
        eval->>files: Load generations from path
        files-->>eval: Generations to evaluate
        eval-->>test: evaluation results
        test->>test: assert results == REF_EVAL_SCORES[task]
    end
```

This test verifies that the evaluation metrics match the expected reference scores when provided with predetermined generations.

Sources: [tests/test_generation_evaluation.py:97-108]()

## Prompt Testing

The prompt testing verifies that the prompts generated for each task match the expected format:

```mermaid
flowchart LR
    START["test_gsm_prompt()"] --> TASK["Task instance creation
    tasks.get_task(task_name)"]
    TASK --> PROMPT["Get task prompt
    task.get_prompt(sample_doc)"]
    PROMPT --> REFERENCE["Load reference prompt
    load_reference_prompt(task_name)"]
    REFERENCE --> COMPARE["Assert
    task_prompt == ref_prompt"]
```

This ensures that prompt formatting remains consistent, which is critical for model performance.

Sources: [tests/test_prompts.py:16-21]()

## Test Data and Fixtures

The testing framework relies on several types of test data stored in the `tests/data/` directory:

1. **Generation test fixtures**:
   - `*_gen_gens.json`: Expected model generations
   - `*_gen_refs.json`: Reference solutions

2. **Evaluation test fixtures**:
   - `*_eval_gens.json`: Generations to evaluate
   - Reference evaluation scores (defined in `REF_EVAL_SCORES` in the test file)

3. **Prompt test fixtures**:
   - `*_prompt.json`: Reference prompt templates

Here's an example of the expected structure for test fixtures:

```mermaid
classDiagram
    class GenFixtures {
        List<String> generations
        List<String> references
    }
    
    class EvalFixtures {
        List<List<String>> generations
        Dictionary<String, Float> expected_scores
    }
    
    class PromptFixtures {
        String prompt
    }
```

Sources: [tests/data/pal-gsm8k-greedy_prompt.json:1-3](), [tests/data/pal-gsm8k-greedy_eval_gens.json:1-8]()

## Adding New Tests

When extending the framework with new tasks or features, you should add corresponding tests. Here's the process for adding tests for a new task:

```mermaid
flowchart TD
    A["1. Add task name to 
    GEN_TASKS or EVAL_TASKS"] --> B["2. Create test fixtures:
    - *_gen_gens.json
    - *_gen_refs.json
    - *_eval_gens.json
    - *_prompt.json"]
    B --> C["3. Add expected scores to
    REF_EVAL_SCORES dictionary"]
    C --> D["4. Run tests to verify
    implementation"]
```

### Test Generation and Evaluation Test Fixtures

For a new task, you need to create the following test fixtures:

1. For generation testing:
   - `tests/data/{task}_gen_gens.json` - Expected generations
   - `tests/data/{task}_gen_refs.json` - Reference solutions

2. For evaluation testing:
   - `tests/data/{task}_eval_gens.json` - Generations to evaluate
   - Add expected scores to `REF_EVAL_SCORES` in [tests/test_generation_evaluation.py:20-24]()

3. For prompt testing:
   - `tests/data/{task}_prompt.json` - Reference prompt
   - Add sample document to `sample_doc` in [tests/test_prompts.py:7]()

Sources: [tests/test_generation_evaluation.py:20-24](), [tests/test_generation_evaluation.py:70-76]()

## Running Tests

Tests can be run using pytest. The framework is designed to run efficiently with minimal computational resources:

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_generation_evaluation.py

# Run specific test function
pytest tests/test_generation_evaluation.py::test_generation
```

## Key Testing Considerations

When working with the testing framework, keep in mind:

1. **Deterministic Environment**: Tests use `set_seed` to ensure reproducible results.
2. **Minimal Model**: Tests use a tiny model to minimize resource requirements.
3. **Limited Task Scope**: Tests typically use a small subset of tasks and a limited number of examples (controlled by the `limit` parameter).
4. **Safe Code Execution**: Tests that execute code use predefined, safe examples.
5. **Reference Comparisons**: Tests compare against known, pre-computed expected values.

```mermaid
flowchart LR
    subgraph "Test Design Principles"
        A["Deterministic Results"] --> B["Reproducibility"]
        C["Minimal Resources"] --> D["Fast Execution"]
        E["Safety First"] --> F["Controlled Code Execution"]
        G["Reference Comparisons"] --> H["Regression Prevention"]
    end
```

Sources: [tests/test_generation_evaluation.py:52](), [tests/test_generation_evaluation.py:19](), [tests/test_generation_evaluation.py:44](), [tests/test_generation_evaluation.py:30]()

## Future Testing Improvements

As noted in the code comments, there are planned improvements to the testing framework:

1. Add more tasks to the test suite (see TODO comment in [tests/test_generation_evaluation.py:12]())
2. Add more comprehensive scores for each task (see TODO comment in [tests/test_generation_evaluation.py:98]())

These improvements will help ensure broader coverage of the framework's functionality.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [bigcode_eval/tasks/humanevalplus.py](bigcode_eval/tasks/humanevalplus.py)
- [bigcode_eval/tasks/mbppplus.py](bigcode_eval/tasks/mbppplus.py)
- [bigcode_eval/tasks/santacoder_fim.py](bigcode_eval/tasks/santacoder_fim.py)
- [docs/README.md](docs/README.md)

</details>



This document provides a comprehensive overview of the organizational structure of the bigcode-evaluation-harness repository. It details the directory layout, key components, and relationships between different parts of the codebase to help developers and researchers navigate and understand the system architecture. For information about how to use specific tasks, see the Task System documentation [Task System](#2.2).

## Repository Overview

The bigcode-evaluation-harness is structured as a modular Python package with clear separation of concerns between task definitions, evaluation logic, and model generation. The repository follows a standard Python package layout with additional directories for documentation, Docker configurations, and fine-tuning scripts.

```mermaid
graph TD
    Root["bigcode-evaluation-harness/"] --> BE["bigcode_eval/"]
    Root --> Docs["docs/"]
    Root --> FT["finetuning/"]
    Root --> Docker["Docker configurations"]
    Root --> Main["main.py"]
    
    BE --> Base["base.py<br>(Task interface)"]
    BE --> Tasks["tasks/<br>(Task implementations)"]
    BE --> Evaluator["evaluator.py"]
    BE --> Generation["generation.py"]
    BE --> Utils["utils.py"]
    
    Tasks --> CodeTasks["Code Generation Tasks<br>(humaneval.py, mbpp.py, etc.)"]
    Tasks --> DocTasks["Documentation Tasks<br>(codexglue_code_to_text.py)"]
    Tasks --> MathTasks["Math Reasoning Tasks<br>(pal.py)"]
    Tasks --> Metrics["custom_metrics/"]
    
    Docs --> DocREADME["README.md<br>(Task documentation)"]
    Docs --> Guide["guide.md<br>(Implementation guide)"]
    
    FT --> FTScripts["Task-specific<br>fine-tuning scripts"]
    
    Docker --> Dockerfile["Dockerfile<br>(Basic evaluation)"]
    Docker --> DockerfileMulti["Dockerfile-multiple<br>(MultiPL-E evaluation)"]
```

Sources: [README.md:44-101](), [docs/README.md:10-43]()

## Core Components

The evaluation harness consists of several key components that work together to provide a comprehensive evaluation framework for code generation models:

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
    
    class Evaluator {
        -model
        -tokenizer
        -args
        +__init__(accelerator, model, tokenizer, args)
        +generate_text(task_name)
        +evaluate(task_name)
        +save_json_files(generations, references, paths)
    }
    
    class CodeExecutor {
        +check_correctness(code, timeout)
        +compute_code_eval(predictions, references)
    }
    
    class Sandbox {
        -timeout: int
        +run_sample(sample)
        +run_samples(samples, n_workers)
    }
    
    class MainScript {
        +parse_args()
        +main()
    }
    
    MainScript --> Evaluator: creates
    Evaluator --> Task: loads
    Evaluator --> CodeExecutor: uses
    CodeExecutor --> Sandbox: uses for safe execution
```

Sources: [README.md:84-130]()

### Task System

The Task base class defines the interface for all benchmark tasks and provides common functionality. Each task implementation extends this base class and implements specific methods for dataset loading, prompt generation, and result evaluation:

```mermaid
graph TD
    TaskRegistry["Task Registry<br>(create_all_tasks())"] --> BaseTask["Task Base Class<br>(bigcode_eval/base.py)"]
    
    BaseTask --> CodeGenTasks["Code Generation Tasks<br>(with unit tests)"]
    BaseTask --> NoTestTasks["Code Generation Tasks<br>(without unit tests)"]
    BaseTask --> DocGenTasks["Documentation Generation Tasks"]
    BaseTask --> MathTasks["Math Reasoning Tasks"]
    
    CodeGenTasks --> HumanEval["HumanEval"]
    CodeGenTasks --> HumanEvalPlus["HumanEvalPlus"]
    CodeGenTasks --> MBPP["MBPP"]
    CodeGenTasks --> MBPPPlus["MBPPPlus"]
    CodeGenTasks --> MultiPL["MultiPL-E"]
    CodeGenTasks --> Mercury["Mercury"]
    
    NoTestTasks --> SantaCoderFIM["SantaCoderFIM"]
    NoTestTasks --> StarCoderFIM["StarCoderFIM"]
    NoTestTasks --> CoNaLa["CoNaLa"]
    NoTestTasks --> Concode["Concode"]
    
    DocGenTasks --> CodeXGLUE["CodeXGLUE"]
    
    MathTasks --> PAL["PAL (GSM8K, GSM-HARD)"]
```

Sources: [bigcode_eval/tasks/santacoder_fim.py:23-27](), [bigcode_eval/tasks/humanevalplus.py:41-57](), [docs/README.md:29-456]()

## Evaluation Workflow

The evaluation process follows this sequence diagram, illustrating the three main operational modes (generation+evaluation, generation only, and evaluation only):

```mermaid
sequenceDiagram
    participant User
    participant MainScript as main.py
    participant Evaluator
    participant Task
    participant Model
    participant CodeExecutor
    
    User->>MainScript: Run with arguments
    MainScript->>Evaluator: Initialize
    Evaluator->>Task: Load task
    
    alt Generation Mode
        loop For each problem
            Task->>Evaluator: get_prompt(doc)
            Evaluator->>Model: Generate code
            Model-->>Evaluator: Generated code
            Evaluator->>Task: postprocess_generation()
        end
        
        alt Generation + Evaluation
            Evaluator->>CodeExecutor: Execute generated code
            CodeExecutor-->>Evaluator: Execution results
            Evaluator->>Task: process_results()
            Task-->>Evaluator: Metrics
            Evaluator-->>MainScript: Return metrics
        else Generation Only
            Evaluator->>MainScript: Save generations
        end
    else Evaluation Only
        MainScript->>Evaluator: Load pre-generated code
        Evaluator->>CodeExecutor: Execute code
        CodeExecutor-->>Evaluator: Execution results
        Evaluator->>Task: process_results()
        Task-->>Evaluator: Metrics
        Evaluator-->>MainScript: Return metrics
    end
    
    MainScript-->>User: Display results
```

Sources: [README.md:88-130](), [docs/README.md:20-27]()

## Directory Structure

Let's take a closer look at the repository's file structure and key files:

### bigcode_eval/ (Main Package)

This is the core package containing all the functionality of the evaluation harness:

- **base.py**: Defines the abstract `Task` base class that all task implementations inherit from
- **evaluator.py**: Contains the `Evaluator` class which orchestrates the evaluation process
- **tasks/**: Directory containing all task implementations
  - **humaneval.py**: The OpenAI HumanEval Python benchmark
  - **humanevalplus.py**: Extended HumanEval with additional test cases
  - **mbpp.py**: Mostly Basic Python Programming benchmark
  - **mbppplus.py**: Extended MBPP with additional test cases
  - **santacoder_fim.py**: FIM (Fill-in-the-Middle) evaluation tasks
  - **multiple.py**: MultiPL-E benchmarks supporting multiple languages
  - **pal.py**: Program-aided Language Model benchmarks (GSM8K, GSM-HARD)
  - **custom_metrics/**: Directory containing custom evaluation metrics

### docs/ (Documentation)

Contains documentation files explaining the usage of the evaluation harness:

- **README.md**: Comprehensive documentation of all tasks and how to run evaluations
- **guide.md**: Guide for implementing new benchmark tasks

### finetuning/ (Fine-tuning Scripts)

Contains scripts for fine-tuning models on various tasks:

- **APPS/**: Scripts for fine-tuning on the APPS benchmark
- **code_classification/**: Scripts for fine-tuning on code classification tasks

### Docker Configuration Files

- **Dockerfile**: For general evaluation in a secure environment
- **Dockerfile-multiple**: Extended Dockerfile with dependencies for multiple programming languages

### main.py (Entry Point)

The main entry point for the evaluation harness, which parses command-line arguments and orchestrates the evaluation process.

Sources: [README.md:46-192](), [.gitignore:1-171]()

## Task Implementation Example

To illustrate how tasks are implemented in the evaluation harness, here's an example of the `SantaCoderFIM` task from `santacoder_fim.py`:

```mermaid
graph TD
    SantaCoderFIM["SantaCoderFIM class"] --> TaskBase["Inherits from Task base class"]
    SantaCoderFIM --> DatasetPath["DATASET_PATH = 'bigcode/santacoder-fim-task'"]
    
    SantaCoderFIM --> Init["__init__()<br>Sets up FIM tokens and stop words"]
    SantaCoderFIM --> GetDataset["get_dataset()<br>Returns the dataset"]
    SantaCoderFIM --> GetPrompt["get_prompt(doc)<br>Builds prompt with FIM tokens"]
    SantaCoderFIM --> GetReference["get_reference(doc)<br>Gets reference solution"]
    SantaCoderFIM --> PostProcess["postprocess_generation(generation, idx)<br>Processes generated code"]
    SantaCoderFIM --> ProcessResults["process_results(generations, references)<br>Calculates Exact Match metrics"]
```

The implementation follows these key patterns:
- Define a class that inherits from the `Task` base class
- Set a `DATASET_PATH` class variable pointing to the Hugging Face dataset
- Implement methods for getting prompts, references, and processing results
- Register the task using a `create_all_tasks()` function

Sources: [bigcode_eval/tasks/santacoder_fim.py:54-118]()

## Task Registration and Discovery

Tasks are registered through a registry system to make them discoverable by the main script:

```mermaid
graph LR
    TaskFiles["Task Implementation Files"] --> CreateAllTasks["create_all_tasks() function"]
    CreateAllTasks --> TaskRegistry["Task Registry (Dictionary)"]
    TaskRegistry --> TaskNames["Task Names (e.g., 'humaneval', 'mbpp')"]
    TaskRegistry --> TaskClasses["Task Classes (e.g., HumanEval, MBPP)"]
    
    MainScript["main.py"] --> TaskName["--tasks argument"]
    TaskName --> TaskRegistry
    TaskRegistry --> Evaluator["Creates Task instance"]
```

For example, in `santacoder_fim.py`, tasks are registered as follows:

```python
def create_all_tasks():
    return {
        "santacoder_fim": SantaCoderFIM,
        "starcoder_fim": StarCoderFIM,
    }
```

This registry mechanism allows the main script to dynamically load task implementations based on the command-line arguments.

Sources: [bigcode_eval/tasks/santacoder_fim.py:23-27](), [bigcode_eval/tasks/humanevalplus.py:49-57]()

## Operational Modes

The evaluation harness supports three main operational modes:

| Mode | Description | Command Line Flags |
|------|-------------|-------------------|
| Generation + Evaluation | Generate code and evaluate it | (Default mode) |
| Generation Only | Only generate code without evaluation | `--generation_only` |
| Evaluation Only | Evaluate pre-generated code | `--load_generations_path <path>` |

These modes provide flexibility for different evaluation scenarios and resource constraints.

Sources: [README.md:88-129]()

## Docker Containers for Safe Execution

The repository provides Docker containers for safe code execution, which is especially important when evaluating potentially unsafe generated code:

```mermaid
graph TD
    EvalProcess["Evaluation Process"] --> Generation["1. Generation<br>Run on host machine with GPUs"]
    EvalProcess --> Execution["2. Execution<br>Run in Docker container"]
    
    Generation --> SaveGen["Save generations to JSON file"]
    SaveGen --> MountFile["Mount generations file to Docker"]
    MountFile --> Execution
    
    Execution --> Docker["Docker Container<br>(evaluation-harness or<br>evaluation-harness-multiple)"]
    Docker --> RunEval["Run evaluation with<br>--allow_code_execution"]
    RunEval --> Metrics["Compute metrics"]
```

This two-step process allows for secure evaluation:
1. Generate code on the host machine (possibly with GPU acceleration)
2. Execute and evaluate the generated code inside a restricted Docker container

Sources: [README.md:131-192]()

## Configuration and Command-Line Interface

The main entry point (`main.py`) provides a flexible command-line interface for configuring evaluations. Key configuration options include:

- Model selection (`--model`)
- Task selection (`--tasks`)
- Generation parameters (`--temperature`, `--max_length_generation`, etc.)
- Evaluation parameters (`--n_samples`, `--allow_code_execution`, etc.)
- Output options (`--save_generations`, `--metric_output_path`, etc.)

This flexible interface allows researchers to customize the evaluation process for different models and tasks.

Sources: [README.md:88-109]()

## Conclusion

The bigcode-evaluation-harness follows a clean, modular architecture that separates concerns between task definitions, model interaction, and evaluation logic. The Task base class provides a consistent interface for implementing benchmarks, while the Evaluator handles the orchestration of the evaluation process. This design makes it easy to add new tasks and evaluation metrics to the system.

The repository structure follows standard Python package conventions, with clear separation between the core package, documentation, and supporting scripts. Docker support ensures that code execution can be performed securely, which is essential when evaluating generated code.