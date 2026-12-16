<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · extra page Simple Evaluations Framework · fetched 2026-12-07 -->

# Simple Evaluations Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/simple-evals/README.md](evals/benchmarks/simple-evals/README.md)
- [evals/benchmarks/simple-evals/common.py](evals/benchmarks/simple-evals/common.py)
- [evals/benchmarks/simple-evals/drop_eval.py](evals/benchmarks/simple-evals/drop_eval.py)
- [evals/benchmarks/simple-evals/gpqa_eval.py](evals/benchmarks/simple-evals/gpqa_eval.py)
- [evals/benchmarks/simple-evals/run_multilingual_mmlu.py](evals/benchmarks/simple-evals/run_multilingual_mmlu.py)
- [evals/benchmarks/simple-evals/simple_evals.py](evals/benchmarks/simple-evals/simple_evals.py)
- [evals/benchmarks/simple-evals/simpleqa_eval.py](evals/benchmarks/simple-evals/simpleqa_eval.py)

</details>



## Purpose and Scope

The Simple Evaluations Framework is a lightweight library for evaluating language models across multiple benchmarks. It provides a standardized interface for running evaluations on various tasks including mathematical reasoning, reading comprehension, code generation, and factual question answering. The framework emphasizes zero-shot, chain-of-thought evaluation with simple instructions rather than few-shot or role-playing prompts.

For mathematical evaluation harnesses that provide more specialized math processing, see [Math Evaluation Pipeline](#3.1.4). For game-based evaluation infrastructure, see [Game Evaluation Infrastructure](#3.2.1).

## Architecture Overview

The Simple Evaluations Framework follows a modular architecture with clear separation between evaluation logic, model sampling, and result processing.

### Core System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        SimpleEvals["simple_evals.py<br/>main()"]
        MultilingualMMLU["run_multilingual_mmlu.py<br/>main()"]
    end
    
    subgraph "Evaluation Implementations"
        MathEval["MathEval"]
        GPQAEval["GPQAEval"]
        DropEval["DropEval"]
        SimpleQAEval["SimpleQAEval"]
        MMLUEval["MMLUEval"]
        HumanEval["HumanEval"]
        MGSMEval["MGSMEval"]
        KnowLogicEval["KnowLogicEval"]
    end
    
    subgraph "Sampling Layer"
        ChatCompletionSampler["ChatCompletionSampler"]
        OChatCompletionSampler["OChatCompletionSampler"]
        SamplerBase["SamplerBase"]
    end
    
    subgraph "Common Infrastructure"
        CommonUtils["common.py<br/>Templates & Utils"]
        AggregateResults["aggregate_results()"]
        MakeReport["make_report()"]
    end
    
    SimpleEvals --> MathEval
    SimpleEvals --> GPQAEval
    SimpleEvals --> DropEval
    SimpleEvals --> SimpleQAEval
    SimpleEvals --> MMLUEval
    SimpleEvals --> HumanEval
    SimpleEvals --> MGSMEval
    SimpleEvals --> KnowLogicEval
    
    MultilingualMMLU --> MMLUEval
    
    MathEval --> ChatCompletionSampler
    GPQAEval --> ChatCompletionSampler
    DropEval --> ChatCompletionSampler
    SimpleQAEval --> ChatCompletionSampler
    MMLUEval --> ChatCompletionSampler
    HumanEval --> ChatCompletionSampler
    MGSMEval --> ChatCompletionSampler
    KnowLogicEval --> ChatCompletionSampler
    
    ChatCompletionSampler --> SamplerBase
    OChatCompletionSampler --> SamplerBase
    
    MathEval --> CommonUtils
    GPQAEval --> CommonUtils
    DropEval --> CommonUtils
    SimpleQAEval --> CommonUtils
    MMLUEval --> CommonUtils
    HumanEval --> CommonUtils
    MGSMEval --> CommonUtils
    KnowLogicEval --> CommonUtils
    
    CommonUtils --> AggregateResults
    CommonUtils --> MakeReport
```

Sources: [evals/benchmarks/simple-evals/simple_evals.py:1-190](), [evals/benchmarks/simple-evals/run_multilingual_mmlu.py:1-143](), [evals/benchmarks/simple-evals/common.py:1-538]()

## Core Components

### Main Runner and Evaluation Orchestration

The `simple_evals.py` module serves as the primary entry point, providing command-line interface and evaluation orchestration through the `main()` function.

```mermaid
graph TD
    subgraph "Command Line Interface"
        ArgParser["ArgumentParser"]
        ListModels["--list-models"]
        ModelSelection["--model"]
        TaskSelection["--tasks"]
        OutputPath["--output_path"]
    end
    
    subgraph "Model Configuration"
        ModelDict["models dict"]
        ChatCompletionSampler["ChatCompletionSampler"]
        GradingSampler["grading_sampler"]
        EqualityChecker["equality_checker"]
    end
    
    subgraph "Evaluation Pipeline"
        GetEvals["get_evals()"]
        EvalLoop["for eval_name, eval_obj in evals.items()"]
        ResultGeneration["result = eval_obj(sampler)"]
        ReportGeneration["common.make_report(result)"]
        MetricsWrite["write_to_csv()"]
    end
    
    ArgParser --> ModelDict
    ModelDict --> ChatCompletionSampler
    ModelDict --> GradingSampler
    ModelDict --> EqualityChecker
    
    GetEvals --> EvalLoop
    EvalLoop --> ResultGeneration
    ResultGeneration --> ReportGeneration
    ResultGeneration --> MetricsWrite
    
    ChatCompletionSampler --> ResultGeneration
    GradingSampler --> ResultGeneration
    EqualityChecker --> ResultGeneration
```

Sources: [evals/benchmarks/simple-evals/simple_evals.py:19-189]()

### Evaluation Base Classes and Implementation

Each evaluation inherits from the `Eval` base class and implements the `__call__` method that takes a `SamplerBase` and returns an `EvalResult`.

| Evaluation Class | Purpose | Key Methods |
|------------------|---------|-------------|
| `MathEval` | Mathematical reasoning evaluation | Uses `equality_checker` for answer validation |
| `GPQAEval` | Graduate-level science questions | Implements multiple choice processing |
| `DropEval` | Reading comprehension with reasoning | Uses DROP F1 scoring metric |
| `SimpleQAEval` | Factual question answering | Uses `grader_model` for response grading |
| `MMLUEval` | Multitask language understanding | Supports multilingual evaluation |
| `HumanEval` | Code generation evaluation | Python code execution validation |
| `MGSMEval` | Multilingual grade school math | Multi-language math problems |
| `KnowLogicEval` | Knowledge and logic reasoning | Multi-answer choice questions |

Sources: [evals/benchmarks/simple-evals/gpqa_eval.py:20-118](), [evals/benchmarks/simple-evals/drop_eval.py:243-327](), [evals/benchmarks/simple-evals/simpleqa_eval.py:102-224]()

## Evaluation Process Flow

The evaluation process follows a standardized pipeline across all evaluation types:

### Standard Evaluation Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        ExampleLoad["Load examples from dataset"]
        ExampleProcess["Process examples (permutation, formatting)"]
        PromptGeneration["Generate prompt messages"]
    end
    
    subgraph "Model Interaction"
        SamplerCall["sampler(prompt_messages)"]
        ResponseText["response_text"]
        AnswerExtraction["Extract answer using regex patterns"]
    end
    
    subgraph "Scoring and Validation"
        AnswerValidation["Validate extracted answer"]
        ScoreCalculation["Calculate score (exact match, F1, etc.)"]
        MetricsCollection["Collect metrics (chars, invalid_count)"]
    end
    
    subgraph "Result Generation"
        HTMLGeneration["Generate HTML report"]
        ConvoCreation["Create conversation record"]
        SingleEvalResult["SingleEvalResult"]
    end
    
    subgraph "Aggregation"
        MapWithProgress["common.map_with_progress(fn, examples)"]
        AggregateResults["common.aggregate_results(results)"]
        FinalEvalResult["EvalResult"]
    end
    
    ExampleLoad --> ExampleProcess
    ExampleProcess --> PromptGeneration
    PromptGeneration --> SamplerCall
    SamplerCall --> ResponseText
    ResponseText --> AnswerExtraction
    AnswerExtraction --> AnswerValidation
    AnswerValidation --> ScoreCalculation
    ScoreCalculation --> MetricsCollection
    MetricsCollection --> HTMLGeneration
    HTMLGeneration --> ConvoCreation
    ConvoCreation --> SingleEvalResult
    SingleEvalResult --> MapWithProgress
    MapWithProgress --> AggregateResults
    AggregateResults --> FinalEvalResult
```

Sources: [evals/benchmarks/simple-evals/gpqa_eval.py:87-117](), [evals/benchmarks/simple-evals/common.py:329-359]()

## Key Evaluation Types

### Multiple Choice Evaluations

Multiple choice evaluations use standardized templates and answer extraction patterns:

- **Template**: `QUERY_TEMPLATE_MULTICHOICE_SELF_PLAY` formats questions with `\boxed{}` answer format
- **Pattern**: `ANSWER_PATTERN_MULTICHOICE_SELF_PLAY` extracts answers using regex `r"(?i)\\boxed{([A-D])}"`
- **Processing**: `format_multichoice_question()` handles question formatting and few-shot examples

### Mathematical Evaluations

Mathematical evaluations require specialized answer comparison:

- **Equality Checking**: `check_equality()` function uses `EQUALITY_TEMPLATE` for semantic comparison
- **Answer Normalization**: `normalize_response()` removes LaTeX and markdown formatting
- **Fuzzy Matching**: Supports approximate numerical comparisons

### Text-Based Evaluations

Text-based evaluations use different scoring approaches:

- **DROP F1**: `get_drop_metrics()` calculates F1 score for reading comprehension
- **Exact Match**: String-based exact matching with normalization
- **Graded Responses**: `SimpleQAEval` uses separate grader model for response evaluation

Sources: [evals/benchmarks/simple-evals/common.py:14-84](), [evals/benchmarks/simple-evals/common.py:161-219](), [evals/benchmarks/simple-evals/drop_eval.py:153-178]()

## Command-Line Interface

The framework provides a comprehensive command-line interface through `simple_evals.py`:

### Basic Usage

```bash
python -m simple-evals.simple_evals --model <model_name> --tasks <task_list>
```

### Available Arguments

| Argument | Purpose | Example |
|----------|---------|---------|
| `--list-models` | List available models | `--list-models` |
| `--model` | Select model by name | `--model gpt-4o` |
| `--model_name_or_path` | Custom model path | `--model_name_or_path /path/to/model` |
| `--base_url` | Custom API base URL | `--base_url http://localhost:8000` |
| `--tasks` | Evaluation tasks to run | `--tasks math gpqa drop` |
| `--debug` | Run in debug mode | `--debug` |
| `--examples` | Number of examples | `--examples 100` |
| `--output_path` | Output CSV path | `--output_path results.csv` |

### Task Selection

The `get_evals()` function supports the following task names:

- `mmlu_pro`: MMLU Professional questions
- `math`: MATH dataset with equality checking
- `gpqa`: Graduate-level science questions
- `mgsm`: Multilingual grade school math
- `drop`: Reading comprehension with reasoning
- `humaneval`: Code generation evaluation
- `simpleqa`: Factual question answering
- `knowlogic`: Knowledge and logic reasoning

Sources: [evals/benchmarks/simple-evals/simple_evals.py:20-38](), [evals/benchmarks/simple-evals/simple_evals.py:67-110]()

## Output and Reporting

The framework generates comprehensive output in multiple formats:

### Report Generation

- **HTML Reports**: `common.make_report()` creates standalone HTML files with conversation examples
- **JSON Metrics**: Individual evaluation results saved as JSON files
- **CSV Summary**: Aggregated metrics in CSV format via `write_to_csv()`

### Metrics Collection

The `aggregate_results()` function collects various metrics:

- **Primary Score**: Main evaluation metric (accuracy, F1, etc.)
- **Secondary Metrics**: Character count, invalid responses, task-specific metrics
- **Statistical Measures**: Mean, standard deviation, min, max values

### File Output Structure

```
/tmp/
├── {eval_name}_{model_name}.html     # HTML report
├── {eval_name}_{model_name}.json     # JSON metrics
└── {output_path}                     # CSV summary
```

Sources: [evals/benchmarks/simple-evals/common.py:471-489](), [evals/benchmarks/simple-evals/simple_evals.py:168-186](), [evals/benchmarks/simple-evals/simple_evals.py:114-130]()

---

