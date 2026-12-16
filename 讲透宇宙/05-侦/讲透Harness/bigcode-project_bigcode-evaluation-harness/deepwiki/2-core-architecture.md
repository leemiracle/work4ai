<!-- source: DeepWiki mcp.deepwiki.com · repo bigcode-project/bigcode-evaluation-harness · page 2 Core Architecture · fetched 2026-11-13 -->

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

