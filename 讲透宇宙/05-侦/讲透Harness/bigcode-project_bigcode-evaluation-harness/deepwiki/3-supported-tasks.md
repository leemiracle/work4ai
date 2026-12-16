<!-- source: DeepWiki mcp.deepwiki.com · repo bigcode-project/bigcode-evaluation-harness · page 3 Supported Tasks · fetched 2026-11-13 -->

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

