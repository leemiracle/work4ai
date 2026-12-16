<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · extra page Math Evaluation Pipeline · fetched 2026-12-07 -->

# Math Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/math_eval.py](evals/benchmarks/math-evaluation-harness/math_eval.py)
- [evals/benchmarks/math-evaluation-harness/parser.py](evals/benchmarks/math-evaluation-harness/parser.py)
- [evals/benchmarks/math-evaluation-harness/python_executor.py](evals/benchmarks/math-evaluation-harness/python_executor.py)
- [evals/benchmarks/math-evaluation-harness/rm_maj_eval.py](evals/benchmarks/math-evaluation-harness/rm_maj_eval.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/testing_util.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/testing_util.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource_utils/parser.py](evals/benchmarks/qwq-eval/eval/math_opensource_utils/parser.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource_utils/python_executor.py](evals/benchmarks/qwq-eval/eval/math_opensource_utils/python_executor.py)

</details>



This document covers the comprehensive mathematical reasoning evaluation system that processes model outputs, executes code, and computes accuracy metrics across multiple mathematical datasets. The pipeline handles everything from raw model responses to final evaluation scores.

For information about the LaTeX processing system that converts mathematical expressions to symbolic form, see [LaTeX Processing System](#3.1.1). For details about the mathematical datasets used in evaluation, see [Math Datasets](#3.1.3).

## Overview

The Math Evaluation Pipeline is a multi-stage system that evaluates language models on mathematical reasoning tasks. It supports various prompt types (chain-of-thought, program-aided language modeling, tool-integrated), multiple datasets (GSM8K, MATH, etc.), and different model interfaces (vLLM, HuggingFace, OpenAI).

## Pipeline Architecture

### High-Level Evaluation Flow

```mermaid
graph TD
    INPUT["Input: Math Problems<br/>Dataset Examples"]
    PROMPT["construct_prompt()<br/>Prompt Construction"]
    MODEL["Model Generation<br/>vLLM/HuggingFace"]
    PARSE["parse_question()<br/>extract_answer()<br/>Answer Parsing"]
    EXECUTE["PythonExecutor<br/>Code Execution"]
    GRADE["evaluate()<br/>Grading & Metrics"]
    OUTPUT["Output: Accuracy<br/>Detailed Results"]
    
    INPUT --> PROMPT
    PROMPT --> MODEL
    MODEL --> PARSE
    PARSE --> EXECUTE
    EXECUTE --> GRADE
    GRADE --> OUTPUT
    
    subgraph "Core Components"
        PARSER["parser.py<br/>Answer Extraction"]
        EXECUTOR["python_executor.py<br/>Safe Code Execution"]
        EVALUATOR["evaluate.py<br/>Metric Computation"]
    end
```

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:175-422]()

### Answer Processing Pipeline

```mermaid
graph TD
    RAW["Raw Model Output<br/>Text Response"]
    EXTRACT["extract_answer()<br/>Pattern Matching"]
    CLEAN["strip_string()<br/>Normalization"]
    PARSE["Mathematical<br/>Expression Parsing"]
    EXECUTE["Code Execution<br/>if applicable"]
    RESULT["Final Answer<br/>Normalized Form"]
    
    RAW --> EXTRACT
    EXTRACT --> CLEAN
    CLEAN --> PARSE
    PARSE --> EXECUTE
    EXECUTE --> RESULT
    
    subgraph "Parsing Functions"
        BOXED["find_box()<br/>\\boxed{} extraction"]
        CHOICE["choice_answer_clean()<br/>Multiple choice"]
        NUMERIC["Numeric extraction<br/>Regex patterns"]
    end
    
    EXTRACT --> BOXED
    EXTRACT --> CHOICE
    EXTRACT --> NUMERIC
```

Sources: [evals/benchmarks/math-evaluation-harness/parser.py:499-574]()

## Core Components

### Math Evaluation Orchestrator

The `math_eval.py` script serves as the main orchestrator that coordinates the entire evaluation process:

| Component | Function | Purpose |
|-----------|----------|---------|
| `parse_args()` | Argument parsing | Configure evaluation parameters |
| `setup()` | Model initialization | Load and configure language models |
| `main()` | Evaluation execution | Process dataset and compute metrics |
| `prepare_data()` | Data preprocessing | Load and filter evaluation samples |

The main evaluation loop processes each example through multiple stages:
1. Question parsing and prompt construction
2. Model generation with configured parameters
3. Multi-turn interaction for tool-integrated prompts
4. Answer extraction and code execution
5. Metric computation and result aggregation

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:175-422]()

### Answer Parsing System

The parsing system handles diverse mathematical expression formats and model output patterns:

```mermaid
graph TD
    OUTPUT["Model Output<br/>Raw Text"]
    CLASSIFY["Pattern Classification"]
    BOXED["Boxed Answer<br/>\\boxed{answer}"]
    FINAL["Final Answer<br/>final answer is X"]
    NUMERIC["Last Number<br/>Regex extraction"]
    CHOICE["Multiple Choice<br/>A, B, C, D, E"]
    
    OUTPUT --> CLASSIFY
    CLASSIFY --> BOXED
    CLASSIFY --> FINAL
    CLASSIFY --> NUMERIC
    CLASSIFY --> CHOICE
    
    subgraph "Processing Functions"
        STRIP["strip_string()<br/>Normalization"]
        CLEAN["clean_units()<br/>Unit removal"]
        CONVERT["convert_word_number()<br/>Text to number"]
    end
    
    BOXED --> STRIP
    FINAL --> STRIP
    NUMERIC --> STRIP
    CHOICE --> CLEAN
    STRIP --> CONVERT
```

The `extract_answer()` function implements a hierarchical approach:
- First checks for specific patterns like "boxed" or "final answer is"
- Falls back to extracting the last number in the response
- Handles multiple choice questions with letter extraction
- Normalizes mathematical expressions using `strip_string()`

Sources: [evals/benchmarks/math-evaluation-harness/parser.py:499-574]()

### Safe Code Execution

The `PythonExecutor` class provides secure execution of model-generated Python code:

```mermaid
graph TD
    CODE["Python Code<br/>Generated by Model"]
    RUNTIME["GenericRuntime<br/>Execution Environment"]
    TIMEOUT["Timeout Control<br/>Signal handling"]
    CAPTURE["Output Capture<br/>stdout/result"]
    RESULT["Execution Result<br/>Success/Error"]
    
    CODE --> RUNTIME
    RUNTIME --> TIMEOUT
    TIMEOUT --> CAPTURE
    CAPTURE --> RESULT
    
    subgraph "Safety Measures"
        SANDBOX["Process Isolation<br/>ProcessPool"]
        RESTRICT["Input Restrictions<br/>Regex filtering"]
        LIMIT["Resource Limits<br/>Memory/Time"]
    end
    
    RUNTIME --> SANDBOX
    RUNTIME --> RESTRICT
    RUNTIME --> LIMIT
```

The executor supports multiple execution modes:
- **stdout capture**: For programs that print results
- **expression evaluation**: For single expressions  
- **symbol extraction**: For accessing specific variables
- **auto mode**: Automatically determines execution strategy

Sources: [evals/benchmarks/math-evaluation-harness/python_executor.py:78-203]()

### Ground Truth Processing

The system handles diverse dataset formats through unified parsing:

```mermaid
graph TD
    DATASET["Dataset Example<br/>Various formats"]
    PARSE["parse_ground_truth()<br/>Format detection"]
    
    GSM8K["GSM8K<br/>answer.split('####')"]
    MATH["MATH<br/>solution extraction"]
    ASDIV["ASDiv<br/>formula processing"]
    MMLU["MMLU<br/>choice mapping"]
    
    DATASET --> PARSE
    PARSE --> GSM8K
    PARSE --> MATH
    PARSE --> ASDIV
    PARSE --> MMLU
    
    subgraph "Normalization"
        STRIP["strip_string()<br/>Text cleaning"]
        EXTRACT["extract_answer()<br/>Answer extraction"]
    end
    
    GSM8K --> STRIP
    MATH --> EXTRACT
    ASDIV --> STRIP
    MMLU --> STRIP
```

The `parse_ground_truth()` function handles dataset-specific formats:
- **GSM8K**: Splits on "####" separator
- **MATH**: Extracts from solution field
- **Multiple choice**: Maps indices to letters
- **Tabular**: Handles table-based questions

Sources: [evals/benchmarks/math-evaluation-harness/parser.py:579-657]()

## Evaluation Metrics

### Basic Accuracy Computation

The system computes accuracy by comparing normalized predictions with ground truth:

```mermaid
graph TD
    PRED["Model Prediction<br/>Normalized"]
    GT["Ground Truth<br/>Normalized"]
    COMPARE["Comparison<br/>Exact/Symbolic"]
    ACCURACY["Accuracy Score<br/>Percentage"]
    
    PRED --> COMPARE
    GT --> COMPARE
    COMPARE --> ACCURACY
    
    subgraph "Comparison Methods"
        EXACT["Exact Match<br/>String equality"]
        SYMBOLIC["Symbolic Match<br/>Mathematical equality"]
        NUMERIC["Numeric Match<br/>Floating point"]
    end
    
    COMPARE --> EXACT
    COMPARE --> SYMBOLIC
    COMPARE --> NUMERIC
```

Sources: [evals/benchmarks/math-evaluation-harness/evaluate.py]()

### Advanced Metrics

For multi-sample evaluation, the system supports:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| `maj@k` | Majority voting across k samples | `eval_maj_k_metrics()` |
| `rm@k` | Reward model ranking | `eval_rm_k_metrics()` |
| `pass@k` | Pass rate estimation | `estimate_pass_at_k()` |

The majority voting system groups semantically equivalent answers:
- Groups answers by exact string match or symbolic equivalence
- Selects the most frequent answer as the final prediction
- Handles tie-breaking through deterministic ordering

Sources: [evals/benchmarks/math-evaluation-harness/rm_maj_eval.py:77-103]()

## Code Testing Framework

For programming-based evaluations, the system includes comprehensive testing utilities:

```mermaid
graph TD
    SOLUTION["Generated Code<br/>Function/Script"]
    CLASSIFY["Code Classification<br/>call_based vs stdio"]
    COMPILE["compile_code()<br/>Safe compilation"]
    EXECUTE["Test Execution<br/>Input/Output"]
    GRADE["Grading<br/>Correctness"]
    
    SOLUTION --> CLASSIFY
    CLASSIFY --> COMPILE
    COMPILE --> EXECUTE
    EXECUTE --> GRADE
    
    subgraph "Testing Types"
        CALL["grade_call_based()<br/>Function calls"]
        STDIO["grade_stdio()<br/>Standard I/O"]
    end
    
    CLASSIFY --> CALL
    CLASSIFY --> STDIO
    
    subgraph "Safety"
        TIMEOUT["Timeout Control<br/>Signal handling"]
        SANDBOX["Process Isolation<br/>Resource limits"]
        GUARD["reliability_guard()<br/>System protection"]
    end
    
    EXECUTE --> TIMEOUT
    EXECUTE --> SANDBOX
    EXECUTE --> GUARD
```

The testing framework handles:
- **Function-based solutions**: Direct function calls with JSON inputs
- **Script-based solutions**: Standard input/output interaction
- **Floating point comparison**: Decimal precision handling
- **Timeout management**: Prevents infinite loops and resource exhaustion

Sources: [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/testing_util.py:385-464]()

## Integration Points

### Model Interface Integration

The pipeline integrates with multiple model serving systems:

```mermaid
graph TD
    INTERFACE["Model Interface<br/>Abstraction Layer"]
    VLLM["vLLM Server<br/>Local models"]
    HF["HuggingFace<br/>Transformers"]
    API["OpenAI API<br/>External models"]
    
    INTERFACE --> VLLM
    INTERFACE --> HF
    INTERFACE --> API
    
    subgraph "Configuration"
        PARAMS["SamplingParams<br/>Temperature, top_p"]
        TEMPLATE["Chat Template<br/>Conversation format"]
        BATCH["Batch Processing<br/>Parallel generation"]
    end
    
    VLLM --> PARAMS
    HF --> TEMPLATE
    API --> BATCH
```

The system supports:
- **vLLM**: High-throughput inference with tensor parallelism
- **HuggingFace**: Direct model loading and generation
- **API services**: OpenAI-compatible endpoints
- **Chat templates**: Conversation formatting for instruction-tuned models

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:129-148]()

### Dataset Loading Integration

The pipeline connects with the dataset loading system to process various mathematical benchmarks:

```mermaid
graph TD
    LOADER["load_data()<br/>Dataset Loading"]
    SAMPLES["Dataset Samples<br/>Question/Answer pairs"]
    PROCESS["Sample Processing<br/>Filtering & Shuffling"]
    EVALUATE["Evaluation Loop<br/>Batch processing"]
    
    LOADER --> SAMPLES
    SAMPLES --> PROCESS
    PROCESS --> EVALUATE
    
    subgraph "Dataset Types"
        GSM8K["GSM8K<br/>Grade school math"]
        MATH["MATH<br/>Competition problems"]
        CUSTOM["Custom datasets<br/>Various formats"]
    end
    
    LOADER --> GSM8K
    LOADER --> MATH
    LOADER --> CUSTOM
```

The integration handles:
- **Batch processing**: Configurable sample sizes and ranges
- **Shuffling**: Random ordering for unbiased evaluation
- **Filtering**: Skip already processed samples
- **Deduplication**: Remove duplicate samples by index

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:59-104]()

---

