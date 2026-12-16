<!-- source: DeepWiki mcp.deepwiki.com · repo bigcode-project/bigcode-evaluation-harness · page 5 Developer Guide · fetched 2026-11-13 -->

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

