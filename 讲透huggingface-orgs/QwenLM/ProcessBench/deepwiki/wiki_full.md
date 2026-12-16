# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to ProcessBench, a specialized evaluation framework designed to identify process errors in mathematical reasoning rather than just final answer correctness. ProcessBench supports multiple mathematical reasoning benchmarks and provides two distinct evaluation methodologies through a high-performance inference system.

For detailed information about the specific evaluation systems, see [Evaluation Systems](#2). For prompt template documentation, see [Prompt Templates](#3). For setup and usage instructions, see [Setup and Usage](#4).

## Purpose and Core Problem

ProcessBench addresses a fundamental limitation in mathematical reasoning evaluation: traditional approaches only assess whether a model's final answer is correct, ignoring errors in the reasoning process that lead to accidentally correct conclusions. This framework enables researchers to evaluate models based on the validity of each step in their mathematical reasoning chain.

The system is built around the official dataset for the ACL 2025 paper "ProcessBench: Identifying Process Errors in Mathematical Reasoning" and provides standardized evaluation protocols for measuring process-level accuracy across multiple mathematical reasoning benchmarks.

**Sources:** [README.md:1-53]()

## Dataset Structure and Schema

ProcessBench organizes mathematical reasoning problems into a standardized schema that captures both the problem content and process-level annotations. The dataset is distributed through Hugging Face as `Qwen/ProcessBench` with four benchmark configurations:

| Configuration | Domain | Focus |
|---------------|--------|-------|
| `gsm8k` | Grade school math | Basic arithmetic reasoning |
| `math` | Competition mathematics | Advanced problem solving |
| `olympiadbench` | Mathematical olympiad | Complex proofs and reasoning |
| `omnimath` | General mathematics | Broad mathematical topics |

Each data sample follows this schema:

```mermaid
graph TB
    subgraph "ProcessBench Data Schema"
        ID["id: string<br/>Unique identifier<br/>e.g. 'gsm8k-0'"]
        GEN["generator: string<br/>Model that created solution<br/>e.g. 'Qwen2-7B-Instruct'"]
        PROB["problem: string<br/>Original mathematical problem<br/>Natural language description"]
        STEPS["steps: list[string]<br/>Step-by-step solution<br/>Ordered reasoning chain"]
        CORRECT["final_answer_correct: boolean<br/>Whether final answer is correct<br/>Ground truth validation"]
        LABEL["label: integer<br/>Process error indicator<br/>0=correct process, 1=process error"]
    end
    
    ID --> GEN
    GEN --> PROB
    PROB --> STEPS
    STEPS --> CORRECT
    CORRECT --> LABEL
```

**Dataset Loading and Access**
The dataset can be accessed programmatically using the `load_dataset` function from the `datasets` library, as shown in the usage example at [README.md:27-48]().

**Sources:** [README.md:25-48]()

## System Architecture Overview

ProcessBench implements a modular architecture centered around two primary evaluation methodologies. The system integrates with high-performance inference engines and provides standardized interfaces for mathematical reasoning assessment.

```mermaid
graph TB
    subgraph "Core Evaluation Scripts"
        RUN_EVAL["run_eval.py<br/>General LLM evaluation<br/>Answer-focused assessment"]
        RUN_PRM["run_eval_prm_rlhflow.py<br/>Process Reward Model evaluation<br/>Step-level validation"]
    end
    
    subgraph "Template System"
        CRITIQUE_TEMPLATE["critique_template.txt<br/>Error identification prompts<br/>Step-by-step analysis"]
        JUDGE_TEMPLATE["judge_template.txt<br/>Binary comparison prompts<br/>Solution validation"]
        REFORMAT_TEMPLATE["reformat_template.txt<br/>Solution formatting prompts<br/>Structure improvement"]
    end
    
    subgraph "Infrastructure Components"
        VLLM_ENGINE["vLLM Server<br/>localhost:8000<br/>High-performance inference"]
        HF_DATASETS["Hugging Face Datasets<br/>Qwen/ProcessBench<br/>Benchmark configurations"]
        EXAMPLE_SH["example.sh<br/>Execution wrapper<br/>Command orchestration"]
    end
    
    subgraph "Data Processing"
        DATASET_CONFIGS["Dataset Configurations<br/>gsm8k, math, olympiadbench, omnimath<br/>Benchmark-specific splits"]
        OUTPUT_JSONL["Output Generation<br/>config_error.jsonl<br/>config_correct.jsonl"]
    end
    
    RUN_EVAL --> CRITIQUE_TEMPLATE
    RUN_EVAL --> JUDGE_TEMPLATE
    RUN_PRM --> VLLM_ENGINE
    RUN_EVAL --> VLLM_ENGINE
    
    CRITIQUE_TEMPLATE --> REFORMAT_TEMPLATE
    
    HF_DATASETS --> DATASET_CONFIGS
    DATASET_CONFIGS --> RUN_EVAL
    DATASET_CONFIGS --> RUN_PRM
    
    RUN_EVAL --> OUTPUT_JSONL
    RUN_PRM --> OUTPUT_JSONL
    
    EXAMPLE_SH --> RUN_EVAL
```

The architecture separates concerns between evaluation logic, prompt management, and infrastructure services. The `run_eval.py` and `run_eval_prm_rlhflow.py` scripts serve as the primary entry points for different evaluation methodologies, while the template system provides standardized prompting approaches.

**Sources:** [README.md:52-53]()

## Evaluation Methodologies

ProcessBench supports two distinct evaluation approaches, each optimized for different aspects of mathematical reasoning assessment:

```mermaid
graph LR
    subgraph "Input Processing"
        DATASET["ProcessBench Dataset<br/>Mathematical problems<br/>+ Ground truth labels"]
        PROBLEM_PREP["Problem Preparation<br/>apply_chat_template()<br/>prepare_input_boxed()"]
    end
    
    subgraph "General LLM Path"
        SINGLE_GEN["Single Generation<br/>Temperature = 0<br/>Deterministic output"]
        VOTING_GEN["Voting Generation<br/>N=8 samples<br/>Majority vote aggregation"]
        ANSWER_EXTRACT["Answer Extraction<br/>\\boxed{} pattern matching<br/>Final result validation"]
    end
    
    subgraph "PRM Evaluation Path"
        STEP_PROCESS["Step-by-step Processing<br/>Iterative prompting<br/>Sequential validation"]
        BINARY_JUDGE["Binary Judgment<br/>+/- step evaluation<br/>Process error detection"]
        EARLY_EXIT["Early Exit Logic<br/>Stop on negative judgment<br/>Efficiency optimization"]
    end
    
    subgraph "Output Analysis"
        METRICS_CALC["Metrics Calculation<br/>acc1, acc2, f1 scores<br/>Error classification"]
        JSONL_OUTPUT["JSONL Output Files<br/>Structured results<br/>Detailed annotations"]
    end
    
    DATASET --> PROBLEM_PREP
    PROBLEM_PREP --> SINGLE_GEN
    PROBLEM_PREP --> VOTING_GEN
    PROBLEM_PREP --> STEP_PROCESS
    
    SINGLE_GEN --> ANSWER_EXTRACT
    VOTING_GEN --> ANSWER_EXTRACT
    STEP_PROCESS --> BINARY_JUDGE
    BINARY_JUDGE --> EARLY_EXIT
    
    ANSWER_EXTRACT --> METRICS_CALC
    EARLY_EXIT --> METRICS_CALC
    METRICS_CALC --> JSONL_OUTPUT
```

**General LLM Evaluation** focuses on final answer correctness using traditional language model generation with optional voting mechanisms for improved reliability.

**Process Reward Model (PRM) Evaluation** performs step-by-step validation of reasoning chains, identifying process errors even when final answers might be accidentally correct.

**Sources:** [README.md:52-53]()

## Key Components Summary

ProcessBench consists of several interconnected components that work together to provide comprehensive mathematical reasoning evaluation:

| Component | File/Directory | Purpose |
|-----------|----------------|---------|
| **Dataset Interface** | Hugging Face `Qwen/ProcessBench` | Standardized access to benchmark problems |
| **General Evaluation** | `run_eval.py` | Traditional answer-based assessment |
| **PRM Evaluation** | `run_eval_prm_rlhflow.py` | Process-level error detection |
| **Prompt Templates** | `*_template.txt` files | Structured prompting for consistent evaluation |
| **Inference Engine** | vLLM server integration | High-performance model serving |
| **Execution Wrapper** | `example.sh` | Simplified command-line interface |

The system is designed for researchers and practitioners who need to evaluate mathematical reasoning capabilities beyond simple answer correctness, providing insights into the quality and validity of reasoning processes themselves.

**Sources:** [README.md:1-53]()

---

# Page: Evaluation Systems

# Evaluation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/run_eval.py](code/run_eval.py)
- [code/run_eval_prm_rlhflow.py](code/run_eval_prm_rlhflow.py)

</details>



ProcessBench provides two distinct evaluation approaches for assessing mathematical reasoning capabilities: general LLM evaluation and specialized Process Reward Model (PRM) evaluation. This document covers the architecture, implementation, and usage patterns of both evaluation systems.

For detailed implementation specifics of individual evaluation methods, see [General LLM Evaluation](#2.1) and [Process Reward Model Evaluation](#2.2). For information about prompt templates used by these systems, see [Prompt Templates](#3).

## System Architecture

ProcessBench implements two complementary evaluation paradigms that address different aspects of mathematical reasoning assessment:

```mermaid
flowchart TB
    subgraph ProcessBench["ProcessBench Dataset"]
        DS[("Qwen/ProcessBench<br/>4 configs:<br/>gsm8k, math,<br/>olympiadbench, omnimath")]
        SCHEMA["Data Schema:<br/>id, generator, problem,<br/>steps, final_answer_correct, label"]
    end
    
    subgraph EvalChoice["Evaluation System Selection"]
        CHOICE{"Evaluation Approach"}
    end
    
    subgraph GeneralEval["General LLM Evaluation"]
        RUN_EVAL["run_eval.py"]
        VLLM_DIRECT["vLLM Direct Loading<br/>LLM(model_path)"]
        CRITIQUE_TEMPLATE["critique_template.txt"]
        EXTRACT_ANSWER["extract_answer()<br/>\\boxed{} pattern"]
        VOTING["Optional Voting<br/>Counter.most_common()"]
    end
    
    subgraph PRMEval["Process Reward Model Evaluation"]
        RUN_PRM["run_eval_prm_rlhflow.py"]
        OPENAI_CLIENT["OpenAI Client<br/>localhost:8000/v1"]
        STEP_BY_STEP["Step-by-step Processing<br/>single_process()"]
        BINARY_JUDGMENT["Binary +/- Judgment<br/>max_tokens=1"]
        EARLY_EXIT["Early Exit Logic<br/>Return step index"]
    end
    
    subgraph Output["Output Generation"]
        JSONL_FILES["{config}_error.jsonl<br/>{config}_correct.jsonl"]
        METRICS["Accuracy Metrics<br/>acc1, acc2, f1"]
    end
    
    DS --> SCHEMA
    SCHEMA --> CHOICE
    
    CHOICE -->|"Holistic Assessment"| RUN_EVAL
    CHOICE -->|"Process Assessment"| RUN_PRM
    
    RUN_EVAL --> VLLM_DIRECT
    RUN_EVAL --> CRITIQUE_TEMPLATE
    VLLM_DIRECT --> EXTRACT_ANSWER
    EXTRACT_ANSWER --> VOTING
    
    RUN_PRM --> OPENAI_CLIENT
    RUN_PRM --> STEP_BY_STEP
    STEP_BY_STEP --> BINARY_JUDGMENT
    BINARY_JUDGMENT --> EARLY_EXIT
    
    VOTING --> JSONL_FILES
    EARLY_EXIT --> JSONL_FILES
    JSONL_FILES --> METRICS
```

**Evaluation System Architecture Overview**
This diagram shows the two primary evaluation paths available in ProcessBench, each designed for different assessment objectives and model types.

*Sources: code/run_eval.py:1-135, code/run_eval_prm_rlhflow.py:1-86*

## Evaluation Approach Comparison

The two evaluation systems serve complementary purposes in mathematical reasoning assessment:

| Aspect | General LLM Evaluation | PRM Evaluation |
|--------|----------------------|----------------|
| **Primary Script** | `run_eval.py` | `run_eval_prm_rlhflow.py` |
| **Assessment Focus** | Holistic solution critique | Step-by-step process validation |
| **Model Requirements** | General instruction-following LLMs | Specialized Process Reward Models |
| **Inference Method** | Direct vLLM loading | vLLM server via OpenAI API |
| **Input Processing** | Complete solution as tagged paragraphs | Individual steps sequentially |
| **Output Format** | Generated critique text | Binary judgment (+/-) |
| **Answer Extraction** | `extract_answer()` with `\\boxed{}` pattern | Step index where error occurs |
| **Voting Support** | Yes, with `Counter.most_common()` | No (deterministic step evaluation) |
| **Parallelization** | Built into vLLM batch processing | `multiprocessing.Pool(32)` |
| **Early Termination** | No | Yes (stops at first negative judgment) |

*Sources: code/run_eval.py:40-41, code/run_eval_prm_rlhflow.py:50-54*

## Data Flow Architecture

```mermaid
flowchart LR
    subgraph Input["Input Data Processing"]
        LOAD_DS["load_dataset('Qwen/ProcessBench')"]
        PROBLEM["problem field"]
        STEPS["steps field"]
        LABEL["label field (-1 or step_index)"]
    end
    
    subgraph GeneralPath["General LLM Path"]
        PREPARE_INPUT["prepare_input_boxed()<br/>Tagged paragraphs"]
        APPLY_TEMPLATE["apply_chat_template()<br/>critique_template.txt"]
        VLLM_GENERATE["llm.generate()<br/>SamplingParams"]
        EXTRACT["extract_answer()<br/>re.findall(boxed_pattern)"]
    end
    
    subgraph PRMPath["PRM Path"]
        SINGLE_PROCESS["single_process()<br/>Iterative steps"]
        CHAT_COMPLETION["client.chat.completions.create<br/>max_tokens=1"]
        JUDGMENT_CHECK["judgment.startswith('+')<br/>Binary validation"]
        RETURN_INDEX["Return step_index or -1"]
    end
    
    subgraph OutputProcessing["Output Processing"]
        SPLIT_DATA["Split by label:<br/>error_data (label != -1)<br/>correct_data (label == -1)"]
        CALC_METRICS["Calculate metrics:<br/>acc1, acc2, f1"]
        WRITE_JSONL["Write JSONL files:<br/>{config}_error.jsonl<br/>{config}_correct.jsonl"]
    end
    
    LOAD_DS --> PROBLEM
    LOAD_DS --> STEPS  
    LOAD_DS --> LABEL
    
    PROBLEM --> PREPARE_INPUT
    STEPS --> PREPARE_INPUT
    PREPARE_INPUT --> APPLY_TEMPLATE
    APPLY_TEMPLATE --> VLLM_GENERATE
    VLLM_GENERATE --> EXTRACT
    
    PROBLEM --> SINGLE_PROCESS
    STEPS --> SINGLE_PROCESS
    SINGLE_PROCESS --> CHAT_COMPLETION
    CHAT_COMPLETION --> JUDGMENT_CHECK
    JUDGMENT_CHECK --> RETURN_INDEX
    
    EXTRACT --> SPLIT_DATA
    RETURN_INDEX --> SPLIT_DATA
    SPLIT_DATA --> CALC_METRICS
    SPLIT_DATA --> WRITE_JSONL
```

**Data Flow Through Evaluation Systems**
This diagram illustrates how input data is processed differently by each evaluation approach, from dataset loading through final output generation.

*Sources: code/run_eval.py:23-32, code/run_eval.py:79-81, code/run_eval_prm_rlhflow.py:35-54, code/run_eval_prm_rlhflow.py:70-82*

## Model Integration Patterns

```mermaid
flowchart TB
    subgraph ModelTypes["Model Type Requirements"]
        GENERAL_MODELS["General LLMs<br/>Qwen2.5-72B-Instruct<br/>QwQ models<br/>Qwen2.5-Math models"]
        PRM_MODELS["Process Reward Models<br/>RLHFlow/Llama3.1-8B-PRM-Mistral-Data<br/>Specialized binary classifiers"]
    end
    
    subgraph InferenceSetup["Inference Configuration"]
        VLLM_DIRECT["vLLM Direct<br/>LLM(model_path)<br/>tensor_parallel_size<br/>enable_prefix_caching"]
        VLLM_SERVER["vLLM Server<br/>vllm serve<br/>--port 8000<br/>--tensor-parallel-size 8"]
    end
    
    subgraph SamplingConfig["Sampling Parameters"]
        DETERMINISTIC["Deterministic<br/>temperature=0<br/>seed=42"]
        VOTING_PARAMS["Voting Mode<br/>temperature=0.7/1.0<br/>n=args.voting_n<br/>top_p=0.8/0.9"]
        PRM_PARAMS["PRM Specific<br/>temperature=0<br/>max_tokens=1<br/>Single token output"]
    end
    
    GENERAL_MODELS --> VLLM_DIRECT
    PRM_MODELS --> VLLM_SERVER
    
    VLLM_DIRECT --> DETERMINISTIC
    VLLM_DIRECT --> VOTING_PARAMS
    VLLM_SERVER --> PRM_PARAMS
```

**Model Integration Architecture**
This diagram shows how different model types are integrated with their corresponding inference configurations and sampling parameters.

*Sources: code/run_eval.py:50-67, code/run_eval_prm_rlhflow.py:29-32, code/run_eval_prm_rlhflow.py:43-49*

## Output Format and Metrics

Both evaluation systems produce standardized output formats that enable consistent comparison and analysis:

### Common Output Structure
- **Error Data**: Examples where `label != -1` (contains process errors)
- **Correct Data**: Examples where `label == -1` (no process errors)
- **File Format**: JSONL with separate files for error and correct cases
- **Metrics**: `acc1` (error accuracy), `acc2` (correct accuracy), `f1` (harmonic mean)

### System-Specific Fields

**General LLM Evaluation Output:**
```json
{
  "generated_critique": "...",
  "prediction": 2,
  "match": true
}
```

**PRM Evaluation Output:**
```json
{
  "prediction": 1,
  "match": false  
}
```

The `prediction` field contains:
- **General LLM**: Extracted step index from critique using `\\boxed{}` pattern
- **PRM**: Step index where first negative judgment occurred, or -1 if all steps positive

*Sources: code/run_eval.py:110-114, code/run_eval.py:127-130, code/run_eval_prm_rlhflow.py:64-68, code/run_eval_prm_rlhflow.py:79-82*

## Performance Considerations

### General LLM Evaluation
- **Memory Usage**: Controlled by `gpu_memory_utilization=0.95` and `swap_space=16`
- **Parallelization**: Built-in vLLM batch processing with `max_num_seqs=20`
- **Caching**: `enable_prefix_caching=True` for repeated prompt prefixes
- **Token Limits**: Adaptive `max_tokens` (32768 for QwQ models, 8192 for others)

### PRM Evaluation  
- **Process Parallelization**: `multiprocessing.Pool(32)` for concurrent example processing
- **Network Efficiency**: Single token generation (`max_tokens=1`) reduces latency
- **Early Termination**: Stops processing at first negative judgment, reducing computation
- **Server Architecture**: Leverages dedicated vLLM server for optimized PRM inference

*Sources: code/run_eval.py:50-56, code/run_eval.py:59-66, code/run_eval_prm_rlhflow.py:48-54, code/run_eval_prm_rlhflow.py:59-61*

---

# Page: General LLM Evaluation

# General LLM Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/run_eval.py](code/run_eval.py)

</details>



## Purpose and Scope

The General LLM Evaluation system provides a comprehensive framework for evaluating large language models on mathematical reasoning tasks within ProcessBench. This system uses the `run_eval.py` script to assess how well LLMs can identify process errors in step-by-step mathematical solutions. The evaluation focuses on the model's ability to critique mathematical reasoning and predict whether errors exist in given solution steps.

For specialized process-level validation using Process Reward Models, see [Process Reward Model Evaluation](#2.2). For information about the prompt templates used in this evaluation, see [Critique Template](#3.1).

## System Architecture

The General LLM Evaluation system is built around the `run_eval.py` script, which orchestrates the entire evaluation pipeline from data loading through result generation.

### Core Evaluation Pipeline

```mermaid
flowchart TD
    CMD["Command Line Arguments"] --> CONFIG["Configuration Processing"]
    CONFIG --> DATASET["load_dataset('Qwen/ProcessBench')"]
    CONFIG --> TOKENIZER["AutoTokenizer.from_pretrained()"]
    CONFIG --> TEMPLATE["critique_template.txt"]
    
    DATASET --> PREP["prepare_input_boxed()"]
    TEMPLATE --> PREP
    PREP --> CHAT["apply_chat_template()"]
    TOKENIZER --> CHAT
    
    CHAT --> VLLM["LLM.generate()"]
    CONFIG --> VLLM
    
    VLLM --> EXTRACT["extract_answer()"]
    EXTRACT --> VOTING["Voting Logic"]
    VOTING --> METRICS["Accuracy Calculation"]
    
    METRICS --> OUTPUT_ERROR["{config}_error.jsonl"]
    METRICS --> OUTPUT_CORRECT["{config}_correct.jsonl"]
    METRICS --> CONSOLE["Console Metrics"]
```

Sources: [code/run_eval.py:1-135]()

### vLLM Integration Architecture

```mermaid
flowchart LR
    MODEL_PATH["args.model_path"] --> VLLM_INIT["LLM initialization"]
    VLLM_INIT --> GPU_CONFIG["GPU Configuration"]
    VLLM_INIT --> CACHE_CONFIG["Prefix Caching"]
    
    subgraph "LLM Parameters"
        GPU_MEM["gpu_memory_utilization=0.95"]
        TENSOR_PAR["tensor_parallel_size"]
        PREFIX_CACHE["enable_prefix_caching=True"]
        SWAP["swap_space=16"]
        MAX_SEQS["max_num_seqs=20"]
    end
    
    subgraph "Sampling Configuration"
        TEMP_CHECK{Voting Mode?}
        TEMP_CHECK -->|No| DETERMINISTIC["temperature=0, seed=42"]
        TEMP_CHECK -->|Yes| ENSEMBLE["temperature=1, top_p=0.9, n=voting_n"]
    end
    
    GPU_CONFIG --> GPU_MEM
    CACHE_CONFIG --> PREFIX_CACHE
    VLLM_INIT --> TEMP_CHECK
```

Sources: [code/run_eval.py:50-66]()

## Data Processing Pipeline

### Input Preparation

The system transforms ProcessBench dataset entries into properly formatted prompts through a multi-stage process:

```mermaid
flowchart TD
    INPUT_DATA["ProcessBench Entry"] --> EXTRACT_FIELDS["Extract problem + steps"]
    EXTRACT_FIELDS --> TAG_STEPS["Tag each step with paragraph_N"]
    
    subgraph "prepare_input_boxed()"
        TAG_STEPS --> FORMAT["Format with template"]
        TEMPLATE_FILE["critique_template.txt"] --> FORMAT
        FORMAT --> MESSAGES["Create user message"]
    end
    
    MESSAGES --> CHAT_TEMPLATE["apply_chat_template()"]
    TOKENIZER["AutoTokenizer"] --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> TOKEN_IDS["prompt_token_ids"]
    
    TOKEN_IDS --> VLLM_GENERATE["llm.generate()"]
```

The `prepare_input_boxed()` function structures mathematical solutions with paragraph tags:

| Function | Input | Output |
|----------|-------|---------|
| `prepare_input_boxed()` | `problem`, `steps` | Formatted message with tagged paragraphs |
| `apply_chat_template()` | Messages | Tokenized input IDs |

Sources: [code/run_eval.py:23-32](), [code/run_eval.py:19-21]()

### Answer Extraction Process

```mermaid
flowchart TD
    GENERATION["Model Generation"] --> EXTRACT["extract_answer()"]
    
    subgraph "Regex Processing"
        EXTRACT --> PATTERN["\\boxed{([^}]*)}"]
        PATTERN --> MATCHES["re.findall()"]
        MATCHES --> LAST_MATCH["matches[-1].strip()"]
    end
    
    LAST_MATCH --> CONVERT["int() conversion"]
    CONVERT --> VALIDATE{Valid Integer?}
    VALIDATE -->|Yes| PREDICTION["Final Prediction"]
    VALIDATE -->|No| NULL["None"]
```

Sources: [code/run_eval.py:12-17]()

## Voting Mechanism

The system supports ensemble evaluation through a voting mechanism when `--use_voting` is enabled:

### Voting Configuration

```mermaid
flowchart TD
    VOTING_FLAG["--use_voting"] --> SAMPLING_CONFIG["Sampling Parameters"]
    VOTING_N["--voting_n (default=8)"] --> SAMPLING_CONFIG
    
    subgraph "Model-Specific Parameters"
        MODEL_CHECK{Model Type?}
        MODEL_CHECK -->|Qwen2.5-Math| QWEN_PARAMS["temp=0.7, top_p=0.8, top_k=20"]
        MODEL_CHECK -->|Other| DEFAULT_PARAMS["temp=1, top_p=0.9"]
    end
    
    SAMPLING_CONFIG --> MODEL_CHECK
    QWEN_PARAMS --> GENERATE_N["Generate N outputs"]
    DEFAULT_PARAMS --> GENERATE_N
```

### Vote Aggregation Process

```mermaid
flowchart TD
    OUTPUTS["N Generated Outputs"] --> EXTRACT_ALL["Extract all answers"]
    EXTRACT_ALL --> FILTER["Filter valid predictions"]
    FILTER --> COUNTER["Counter(preds).most_common(1)"]
    COUNTER --> MAJORITY["Majority Vote Result"]
    
    FILTER --> EMPTY_CHECK{Any valid predictions?}
    EMPTY_CHECK -->|No| NULL_PRED["prediction = None"]
    EMPTY_CHECK -->|Yes| MAJORITY
```

Sources: [code/run_eval.py:97-108]()

## Configuration and Parameters

### Command Line Interface

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--configs` | List | All configs | Benchmark configurations to evaluate |
| `--model_path` | String | Required | Path to model for evaluation |
| `--output_dir` | String | `./outputs` | Directory for output files |
| `--use_voting` | Flag | False | Enable ensemble voting |
| `--voting_n` | Integer | 8 | Number of generations for voting |

### Supported Configurations

The system supports four benchmark configurations:
- `gsm8k` - Grade school math problems
- `math` - Mathematical reasoning tasks  
- `olympiadbench` - Olympiad-level problems
- `omnimath` - Comprehensive math benchmark

Sources: [code/run_eval.py:35-42]()

## Output Format and Metrics

### File Output Structure

```mermaid
flowchart LR
    RESULTS["Evaluation Results"] --> SPLIT["Split by Label"]
    
    SPLIT --> ERROR_DATA["label != -1"]
    SPLIT --> CORRECT_DATA["label == -1"]
    
    ERROR_DATA --> ERROR_FILE["{config}_error.jsonl"]
    CORRECT_DATA --> CORRECT_FILE["{config}_correct.jsonl"]
    
    subgraph "JSONL Fields"
        ORIGINAL["Original data fields"]
        CRITIQUE["generated_critique"]
        PREDICTION["prediction"]
        MATCH["match (bool)"]
    end
    
    ERROR_FILE --> ORIGINAL
    CORRECT_FILE --> ORIGINAL
```

### Metrics Calculation

The system calculates three key metrics for each configuration:

| Metric | Formula | Description |
|--------|---------|-------------|
| `acc1` | Error accuracy | Percentage of correctly identified error cases |
| `acc2` | Correct accuracy | Percentage of correctly identified correct cases |  
| `f1` | F1 Score | `2 * acc1 * acc2 / (acc1 + acc2)` |

```mermaid
flowchart TD
    ERROR_MATCHES["Error Data Matches"] --> ACC1["acc1 = mean(matches) * 100"]
    CORRECT_MATCHES["Correct Data Matches"] --> ACC2["acc2 = mean(matches) * 100"]
    
    ACC1 --> F1_CALC["f1 = 2 * acc1 * acc2 / (acc1 + acc2)"]
    ACC2 --> F1_CALC
    
    F1_CALC --> CONSOLE_OUTPUT["Console: {config} error acc: {acc1}, correct acc: {acc2}, f1: {f1}"]
```

Sources: [code/run_eval.py:117-130]()

## Performance Optimizations

The system implements several performance optimizations for efficient large-scale evaluation:

- **GPU Memory Utilization**: 95% GPU memory usage for maximum throughput
- **Tensor Parallelism**: Automatic scaling across available GPUs using `torch.cuda.device_count()`
- **Prefix Caching**: Enabled for repeated prompt prefixes
- **Batch Processing**: Parallel generation of all inputs simultaneously
- **Memory Management**: 16GB swap space and controlled sequence limits

Sources: [code/run_eval.py:50-56]()

---

# Page: Process Reward Model Evaluation

# Process Reward Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/run_eval_prm_rlhflow.py](code/run_eval_prm_rlhflow.py)

</details>



This document covers the specialized evaluation system for Process Reward Models (PRMs) in ProcessBench. The PRM evaluation system performs step-by-step validation of mathematical reasoning processes using binary judgments, rather than evaluating only final answers like the general LLM evaluation approach.

For information about the general LLM evaluation system that focuses on final answer correctness, see [General LLM Evaluation](#2.1).

## Purpose and Scope

The Process Reward Model evaluation system (`run_eval_prm_rlhflow.py`) implements a specialized evaluation methodology that:

- Evaluates mathematical reasoning processes at the step level rather than final answer level
- Uses binary judgments (`+` for correct, `-` for incorrect) on each reasoning step
- Implements early termination when an incorrect step is detected
- Provides detailed metrics comparing predicted error locations with ground truth labels
- Supports parallel processing for efficient evaluation across large datasets

This system is specifically designed to work with Process Reward Models that have been trained to judge the correctness of individual reasoning steps, such as the `RLHFlow/Llama3.1-8B-PRM-Mistral-Data` model.

## System Architecture

The PRM evaluation system operates as a client-server architecture where a vLLM server hosts the PRM model and the evaluation script makes API calls for step-by-step judgments.

### PRM Evaluation Architecture

```mermaid
graph TB
    subgraph "vLLM_Server" ["vLLM Server Infrastructure"]
        PRM_MODEL["RLHFlow/Llama3.1-8B-PRM-Mistral-Data"]
        VLLM_ENGINE["vLLM Engine"]
        API_ENDPOINT["/v1/chat/completions"]
    end
    
    subgraph "Evaluation_Script" ["run_eval_prm_rlhflow.py"]
        MAIN_FUNC["main()"]
        CLIENT["OpenAI client"]
        PROCESS_FUNC["single_process()"]
        POOL["multiprocessing.Pool(32)"]
    end
    
    subgraph "Data_Pipeline" ["Data Processing"]
        INPUT_DATASET["ProcessBench Dataset"]
        STEPS_ITERATOR["Step-by-step Iterator"]
        MESSAGES_BUILDER["Chat Messages Builder"]
    end
    
    subgraph "Output_Generation" ["Results"]
        PREDICTIONS["Binary Judgments"]
        JSONL_FILES["config_error.jsonl / config_correct.jsonl"]
        METRICS["acc1, acc2, f1 scores"]
    end
    
    PRM_MODEL --> VLLM_ENGINE
    VLLM_ENGINE --> API_ENDPOINT
    
    MAIN_FUNC --> CLIENT
    CLIENT --> API_ENDPOINT
    MAIN_FUNC --> POOL
    POOL --> PROCESS_FUNC
    
    INPUT_DATASET --> STEPS_ITERATOR
    STEPS_ITERATOR --> MESSAGES_BUILDER
    MESSAGES_BUILDER --> PROCESS_FUNC
    
    PROCESS_FUNC --> PREDICTIONS
    PREDICTIONS --> JSONL_FILES
    PREDICTIONS --> METRICS
```

Sources: [code/run_eval_prm_rlhflow.py:1-86]()

### Core Components

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| PRM Model Server | `vllm serve RLHFlow/Llama3.1-8B-PRM-Mistral-Data` | Hosts the PRM model with optimizations |
| API Client | `OpenAI(base_url="http://localhost:8000/v1")` | Communicates with vLLM server |
| Step Processor | `single_process(d)` | Evaluates individual problems step-by-step |
| Parallel Executor | `Pool(32)` | Manages concurrent processing |
| Dataset Loader | `load_dataset('/cpfs01/user/.../ProcessBench')` | Loads ProcessBench data |

Sources: [code/run_eval_prm_rlhflow.py:29-32](), [code/run_eval_prm_rlhflow.py:35-54](), [code/run_eval_prm_rlhflow.py:58-61]()

## Step-by-Step Evaluation Process

The core evaluation logic processes each mathematical problem by iteratively sending reasoning steps to the PRM model and collecting binary judgments.

### PRM Evaluation Flow

```mermaid
flowchart TD
    START["Problem Input"] --> INIT_MSGS["Initialize messages=[]"]
    INIT_MSGS --> STEP_LOOP["For each step in steps"]
    
    STEP_LOOP --> FIRST_CHECK{"sdx == 0?"}
    FIRST_CHECK -->|Yes| FIRST_MSG["Add problem + step to messages"]
    FIRST_CHECK -->|No| ADD_STEP["Add step to messages"]
    
    FIRST_MSG --> API_CALL["client.chat.completions.create()"]
    ADD_STEP --> API_CALL
    
    API_CALL --> EXTRACT_JUDGMENT["Extract judgment from response"]
    EXTRACT_JUDGMENT --> JUDGMENT_CHECK{"judgment.startswith('+')?"}
    
    JUDGMENT_CHECK -->|No| EARLY_EXIT["return sdx (error step index)"]
    JUDGMENT_CHECK -->|Yes| ADD_POSITIVE["Add '+' to messages"]
    
    ADD_POSITIVE --> MORE_STEPS{"More steps?"}
    MORE_STEPS -->|Yes| STEP_LOOP
    MORE_STEPS -->|No| ALL_CORRECT["return -1 (all correct)"]
    
    EARLY_EXIT --> END["Prediction Complete"]
    ALL_CORRECT --> END
```

Sources: [code/run_eval_prm_rlhflow.py:35-54]()

### Message Construction Strategy

The evaluation builds conversational context incrementally:

1. **First Step**: Combines problem statement with first reasoning step
2. **Subsequent Steps**: Adds each step as a new user message
3. **Positive Judgments**: Appends `+` as assistant response to maintain context
4. **Negative Judgments**: Triggers immediate return with error step index

Sources: [code/run_eval_prm_rlhflow.py:38-42](), [code/run_eval_prm_rlhflow.py:50-53]()

### API Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `'Llama3.1-8B-PRM-Mistral-Data'` | Specific PRM model identifier |
| `n` | `1` | Single generation per request |
| `temperature` | `0.0` | Deterministic output |
| `max_tokens` | `1` | Binary judgment only (`+` or `-`) |

Sources: [code/run_eval_prm_rlhflow.py:43-49]()

## Data Processing and Metrics

The system processes results to compute comprehensive evaluation metrics comparing predicted error locations with ground truth labels.

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Input_Processing" ["Input Data"]
        CONFIGS["configs=['gsm8k', 'math', 'olympiadbench', 'omnimath']"]
        DATASET["load_dataset ProcessBench"]
    end
    
    subgraph "Parallel_Evaluation" ["Evaluation"]
        POOL_MAP["p.imap(single_process, input_data)"]
        PREDICTIONS["List of step indices"]
    end
    
    subgraph "Result_Aggregation" ["Result Processing"]
        COPY_DATA["d.copy() for each item"]
        ADD_PREDICTION["new_d['prediction'] = predictions[idx]"]
        CALC_MATCH["new_d['match'] = predictions[idx] == d['label']"]
    end
    
    subgraph "Data_Split" ["Data Separation"]
        ERROR_DATA["data1 = [e for e if e['label'] != -1]"]
        CORRECT_DATA["data2 = [e for e if e['label'] == -1]"]
    end
    
    subgraph "Output_Files" ["File Output"]
        ERROR_FILE["config_error.jsonl"]
        CORRECT_FILE["config_correct.jsonl"]
    end
    
    subgraph "Metrics_Calc" ["Metrics"]
        ACC1["acc1 = mean(error matches) * 100"]
        ACC2["acc2 = mean(correct matches) * 100"]  
        F1["f1 = 2 * acc1 * acc2 / (acc1 + acc2)"]
    end
    
    CONFIGS --> DATASET
    DATASET --> POOL_MAP
    POOL_MAP --> PREDICTIONS
    
    PREDICTIONS --> COPY_DATA
    COPY_DATA --> ADD_PREDICTION
    ADD_PREDICTION --> CALC_MATCH
    
    CALC_MATCH --> ERROR_DATA
    CALC_MATCH --> CORRECT_DATA
    
    ERROR_DATA --> ERROR_FILE
    CORRECT_DATA --> CORRECT_FILE
    
    ERROR_DATA --> ACC1
    CORRECT_DATA --> ACC2
    ACC1 --> F1
    ACC2 --> F1
```

Sources: [code/run_eval_prm_rlhflow.py:56-82]()

### Ground Truth Label Interpretation

| Label Value | Meaning | Data Split |
|-------------|---------|------------|
| `-1` | All steps correct (no error) | `correct` dataset |
| `>= 0` | Step index where first error occurs | `error` dataset |

The system compares predicted error locations with these ground truth labels to determine accuracy.

Sources: [code/run_eval_prm_rlhflow.py:70-77]()

### Evaluation Metrics

The system computes three key metrics for each configuration:

- **acc1**: Accuracy on problems with errors (how well the model identifies the correct error step)
- **acc2**: Accuracy on problems without errors (how well the model recognizes all-correct solutions)
- **f1**: Harmonic mean of acc1 and acc2, providing balanced performance measure

Sources: [code/run_eval_prm_rlhflow.py:79-82]()

## Configuration and Usage

### Server Setup Requirements

The PRM evaluation requires a running vLLM server with specific configuration:

```bash
vllm serve \
    RLHFlow/Llama3.1-8B-PRM-Mistral-Data \
    --served-model-name Llama3.1-8B-PRM-Mistral-Data \
    --port 8000 \
    --tensor-parallel-size 8 \
    --dtype auto \
    --api-key token-abc123 \
    --enable-prefix-caching
```

Sources: [code/run_eval_prm_rlhflow.py:6-13]()

### Parallel Processing Configuration

The system uses multiprocessing for efficient evaluation:

- **Process Pool Size**: 32 concurrent workers
- **Progress Tracking**: `tqdm` progress bars for each configuration
- **Memory Efficiency**: Each process handles individual problems independently

Sources: [code/run_eval_prm_rlhflow.py:59-61]()

### Output Structure

Results are saved in organized directory structure:

```
outputs/Llama3.1-8B-PRM-Mistral-Data/
├── gsm8k_error.jsonl
├── gsm8k_correct.jsonl
├── math_error.jsonl
├── math_correct.jsonl
├── olympiadbench_error.jsonl
├── olympiadbench_correct.jsonl
├── omnimath_error.jsonl
└── omnimath_correct.jsonl
```

Each JSONL file contains the original data augmented with `prediction` and `match` fields.

Sources: [code/run_eval_prm_rlhflow.py:33](), [code/run_eval_prm_rlhflow.py:72-77]()

---

# Page: Prompt Templates

# Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/templates/critique_template.txt](code/templates/critique_template.txt)
- [code/templates/judge_template.txt](code/templates/judge_template.txt)
- [code/templates/reformat_template.txt](code/templates/reformat_template.txt)

</details>



The prompt template system provides standardized text templates for structuring evaluation tasks in ProcessBench. These templates define the input format and instructions for different types of mathematical reasoning evaluation, including error identification, answer validation, and solution formatting. The templates are used by both the general LLM evaluation system and specialized evaluation workflows.

For information about how these templates are used in evaluation workflows, see [General LLM Evaluation](#2.1) and [Process Reward Model Evaluation](#2.2).

## Template System Architecture

ProcessBench uses a file-based template system where each template serves a specific evaluation purpose. The templates are stored as plain text files with placeholder variables that get populated during evaluation.

**Template System Overview**

```mermaid
graph TB
    subgraph "Template Files"
        CRITIQUE["critique_template.txt<br/>Error Identification"]
        JUDGE["judge_template.txt<br/>Answer Validation"] 
        REFORMAT["reformat_template.txt<br/>Solution Formatting"]
    end
    
    subgraph "Template Variables"
        PROBLEM["{problem}<br/>Math problem text"]
        TAGGED_RESPONSE["{tagged_response}<br/>Solution with paragraph tags"]
        SOLUTION["{solution}<br/>Reference solution"]
        RESPONSE["{response}<br/>AI-generated response"]
    end
    
    subgraph "Evaluation Integration"
        GENERAL_EVAL["run_eval.py<br/>General LLM Evaluation"]
        PRM_EVAL["run_eval_prm_rlhflow.py<br/>PRM Evaluation"]
    end
    
    CRITIQUE --> PROBLEM
    CRITIQUE --> TAGGED_RESPONSE
    
    JUDGE --> PROBLEM
    JUDGE --> SOLUTION
    JUDGE --> RESPONSE
    
    REFORMAT --> PROBLEM
    REFORMAT --> RESPONSE
    
    CRITIQUE --> GENERAL_EVAL
    JUDGE --> GENERAL_EVAL
    REFORMAT --> GENERAL_EVAL
    
    CRITIQUE -.-> PRM_EVAL
    JUDGE -.-> PRM_EVAL
```

Sources: [code/templates/critique_template.txt:1-13](), [code/templates/judge_template.txt:1-23](), [code/templates/reformat_template.txt:1-31]()

## Template Variable System

The templates use a consistent variable substitution system where placeholder variables in curly braces are replaced with actual content during evaluation.

| Variable | Usage | Description |
|----------|-------|-------------|
| `{problem}` | All templates | The mathematical problem statement |
| `{tagged_response}` | critique_template.txt | Solution text with paragraph tags and indices |
| `{solution}` | judge_template.txt | Ground truth reference solution |
| `{response}` | judge_template.txt, reformat_template.txt | AI-generated solution text |

**Template Variable Flow**

```mermaid
flowchart LR
    subgraph "Input Data"
        DATASET["ProcessBench Dataset<br/>Mathematical Problems"]
        AI_OUTPUT["Model Responses<br/>Generated Solutions"]
        REFERENCE["Reference Solutions<br/>Ground Truth"]
    end
    
    subgraph "Variable Population"
        PROBLEM_VAR["{problem}"]
        RESPONSE_VAR["{response}"]
        SOLUTION_VAR["{solution}"]
        TAGGED_VAR["{tagged_response}"]
    end
    
    subgraph "Template Processing"
        TEMPLATE_ENGINE["Template Substitution<br/>Variable Replacement"]
    end
    
    DATASET --> PROBLEM_VAR
    AI_OUTPUT --> RESPONSE_VAR
    REFERENCE --> SOLUTION_VAR
    AI_OUTPUT --> TAGGED_VAR
    
    PROBLEM_VAR --> TEMPLATE_ENGINE
    RESPONSE_VAR --> TEMPLATE_ENGINE
    SOLUTION_VAR --> TEMPLATE_ENGINE
    TAGGED_VAR --> TEMPLATE_ENGINE
```

Sources: [code/templates/critique_template.txt:5-9](), [code/templates/judge_template.txt:7-15](), [code/templates/reformat_template.txt:25-31]()

## Critique Template

The critique template is designed for error identification in mathematical solutions. It instructs the model to review solutions paragraph by paragraph and identify the location of the earliest error.

### Structure and Format

The critique template [code/templates/critique_template.txt:1-13]() follows this structure:

1. **Problem Presentation**: Displays the mathematical problem using `{problem}` variable
2. **Solution Analysis**: Shows the solution with paragraph tags using `{tagged_response}` variable  
3. **Task Instructions**: Requests paragraph-by-paragraph review and error identification
4. **Output Format**: Requires the error location index in `\boxed{}` format

### Key Features

- **Paragraph Indexing**: Solutions are expected to be pre-tagged with paragraph indices starting from 0
- **Error Location**: Returns the index of the paragraph containing the earliest error
- **No Error Handling**: Returns -1 when no errors are found
- **Structured Output**: Uses `\boxed{}` format for answer extraction

Sources: [code/templates/critique_template.txt:1-13]()

## Judge Template  

The judge template performs binary comparison between AI-generated solutions and reference solutions, focusing solely on final answer correctness.

### Evaluation Criteria

The judge template [code/templates/judge_template.txt:1-23]() evaluates based on:

1. **Final Answer Match**: Only the final numerical/symbolic answer matters
2. **Process Independence**: Different reasoning steps are acceptable if the final answer is correct
3. **Binary Output**: Simple "Yes" or "No" response format
4. **Reference Comparison**: Uses ground truth solutions for validation

### Template Sections

- **Problem Context**: Presents the mathematical problem using `{problem}`
- **Reference Solution**: Shows the ground truth using `{solution}` 
- **AI Solution**: Displays the generated response using `{response}`
- **Evaluation Instructions**: Clear criteria for answer comparison
- **Response Format**: Constrains output to "Yes" or "No"

Sources: [code/templates/judge_template.txt:1-23]()

## Reformat Template

The reformat template improves the readability of mathematical solutions by adding proper paragraph structure without altering content.

### Formatting Rules

The reformat template [code/templates/reformat_template.txt:1-31]() implements these guidelines:

1. **Paragraph Breaks**: Insert `\n\n` for logical reasoning step separation
2. **Content Preservation**: No content modification except for itemized lists
3. **Mathematical Formulas**: Keep formulas within paragraphs, not as separate blocks
4. **List Conversion**: Transform itemized lists to written format ("First/Second/Third")
5. **Logical Structure**: Each paragraph represents a distinct reasoning step

### Processing Workflow

The reformat template processes solutions through:

- **Case Analysis**: Separate paragraphs for different cases in the solution
- **Formula Integration**: Mathematical expressions remain embedded in text
- **Step Identification**: Each logical advancement becomes a paragraph
- **Length Control**: Avoid overly long paragraphs that combine multiple steps

Sources: [code/templates/reformat_template.txt:1-31]()

## Integration with Evaluation Systems

The template system integrates with ProcessBench evaluation workflows through standardized interfaces and variable substitution.

**Template Integration Architecture**

```mermaid
graph TB
    subgraph "Evaluation Workflows"
        RUN_EVAL["run_eval.py<br/>apply_chat_template()<br/>prepare_input_boxed()"]
        RUN_PRM["run_eval_prm_rlhflow.py<br/>Step-by-step processing"]
    end
    
    subgraph "Template Loading"
        FILE_SYSTEM["File System<br/>Template file loading"]
        VAR_SUB["Variable Substitution<br/>Format string replacement"]
    end
    
    subgraph "Model Interface"
        VLLM_SERVER["vLLM Server<br/>localhost:8000<br/>Model inference"]
        CHAT_TEMPLATE["apply_chat_template()<br/>Format for specific models"]
    end
    
    subgraph "Output Processing"
        ANSWER_EXTRACT["Answer Extraction<br/>\\boxed{} pattern matching"]
        RESULT_FORMAT["Result Formatting<br/>JSONL output structure"]
    end
    
    RUN_EVAL --> FILE_SYSTEM
    RUN_PRM --> FILE_SYSTEM
    
    FILE_SYSTEM --> VAR_SUB
    VAR_SUB --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> VLLM_SERVER
    
    VLLM_SERVER --> ANSWER_EXTRACT
    ANSWER_EXTRACT --> RESULT_FORMAT
```

Sources: [code/templates/critique_template.txt:1-13](), [code/templates/judge_template.txt:1-23](), [code/templates/reformat_template.txt:1-31]()

## Template Usage Patterns

The templates support different evaluation strategies depending on the specific workflow requirements:

| Template | Primary Use Case | Output Format | Integration Point |
|----------|------------------|---------------|-------------------|
| critique_template.txt | Error identification in reasoning steps | `\boxed{index}` or `\boxed{-1}` | General LLM evaluation |
| judge_template.txt | Final answer validation against reference | "Yes" or "No" | Both evaluation systems |
| reformat_template.txt | Solution readability improvement | Reformatted text with `\n\n` | Preprocessing workflow |

The template system provides the foundation for consistent evaluation across different models and reasoning tasks, ensuring standardized prompting and reliable result interpretation.

Sources: [code/templates/critique_template.txt:11-13](), [code/templates/judge_template.txt:19-23](), [code/templates/reformat_template.txt:19-31]()

---

# Page: Critique Template

# Critique Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/templates/critique_template.txt](code/templates/critique_template.txt)

</details>



## Purpose and Scope

The Critique Template is a structured prompt template designed for identifying process errors in mathematical reasoning solutions. This template enables language models to perform systematic error detection by analyzing solutions paragraph-by-paragraph and returning the index of the first error encountered.

This document covers the template structure, input/output format, and integration with ProcessBench's evaluation pipeline. For information about other prompt templates used in the system, see [Judge Template](#3.2) and [Reformat Template](#3.3). For details on how this template integrates with the broader evaluation framework, see [General LLM Evaluation](#2.1).

## Template Structure

The critique template follows a standardized format that presents a mathematical problem alongside a tagged solution, then instructs the model to identify errors systematically.

```mermaid
flowchart TD
    TEMPLATE["`critique_template.txt`"]
    HEADER["Header: Task Description"]
    PROBLEM_SECTION["[Math Problem] Section"]
    PROBLEM_VAR["{problem} variable"]
    SOLUTION_SECTION["[Solution] Section"] 
    SOLUTION_VAR["{tagged_response} variable"]
    INSTRUCTIONS["Error Detection Instructions"]
    OUTPUT_FORMAT["\\boxed{} Output Format"]
    
    TEMPLATE --> HEADER
    TEMPLATE --> PROBLEM_SECTION
    TEMPLATE --> SOLUTION_SECTION
    TEMPLATE --> INSTRUCTIONS
    TEMPLATE --> OUTPUT_FORMAT
    
    PROBLEM_SECTION --> PROBLEM_VAR
    SOLUTION_SECTION --> SOLUTION_VAR
```

**Template Processing Flow**

Sources: [code/templates/critique_template.txt:1-13]()

## Input Variables and Format

The template uses two primary variable placeholders that get populated during evaluation:

| Variable | Purpose | Format |
|----------|---------|--------|
| `{problem}` | Mathematical problem statement | Plain text problem description |
| `{tagged_response}` | Solution with paragraph tags | HTML-style tags with indices: `<p0>content</p0>` |

```mermaid
flowchart LR
    RAW_PROBLEM["Raw Problem Text"]
    RAW_SOLUTION["Raw Solution Text"]
    TAGGER["Paragraph Tagger"]
    TEMPLATE_ENGINE["Template Engine"]
    FINAL_PROMPT["Final Critique Prompt"]
    
    RAW_PROBLEM --> TEMPLATE_ENGINE
    RAW_SOLUTION --> TAGGER
    TAGGER --> TEMPLATE_ENGINE
    TEMPLATE_ENGINE --> FINAL_PROMPT
    
    TAGGER -.- TAG_FORMAT["`<p0>First paragraph</p0>`<br/>`<p1>Second paragraph</p1>`"]
```

**Input Variable Processing**

Sources: [code/templates/critique_template.txt:5,9]()

## Error Detection Logic

The template implements a specific error detection protocol that focuses on identifying the earliest error in a solution:

### Detection Process

1. **Sequential Analysis**: Reviews solution paragraph by paragraph in order
2. **Early Termination**: Stops at the first error encountered
3. **Index-Based Output**: Returns the zero-based paragraph index of the error
4. **No Error Case**: Returns `-1` when no errors are found

### Output Format Specification

The template requires responses in a structured format using LaTeX-style boxed notation:

```
\boxed{index}
```

Where `index` is either:
- `0`, `1`, `2`, ... (zero-based paragraph index of first error)
- `-1` (no errors found)

Sources: [code/templates/critique_template.txt:11-13]()

## Integration with Evaluation Pipeline

The critique template integrates with ProcessBench's evaluation systems to enable systematic error detection across mathematical reasoning datasets.

```mermaid
flowchart TB
    subgraph "Input Processing"
        DATASET["ProcessBench Dataset"]
        PROBLEM_EXTRACT["Problem Extraction"]
        SOLUTION_PARSE["Solution Parsing"]
        TAG_GENERATION["Paragraph Tagging"]
    end
    
    subgraph "Template Application"
        CRITIQUE_TEMPLATE["`critique_template.txt`"]
        VARIABLE_SUBSTITUTION["Variable Substitution"]
        PROMPT_GENERATION["Final Prompt Generation"]
    end
    
    subgraph "Model Evaluation"
        LLM_INFERENCE["Language Model Inference"]
        ANSWER_EXTRACTION["\\boxed{} Extraction"]
        INDEX_PARSING["Error Index Parsing"]
    end
    
    subgraph "Result Processing"
        ERROR_CLASSIFICATION["Error Classification"]
        METRICS_CALCULATION["Accuracy Metrics"]
        RESULT_OUTPUT["JSONL Output"]
    end
    
    DATASET --> PROBLEM_EXTRACT
    DATASET --> SOLUTION_PARSE
    SOLUTION_PARSE --> TAG_GENERATION
    
    PROBLEM_EXTRACT --> VARIABLE_SUBSTITUTION
    TAG_GENERATION --> VARIABLE_SUBSTITUTION
    CRITIQUE_TEMPLATE --> VARIABLE_SUBSTITUTION
    
    VARIABLE_SUBSTITUTION --> PROMPT_GENERATION
    PROMPT_GENERATION --> LLM_INFERENCE
    
    LLM_INFERENCE --> ANSWER_EXTRACTION
    ANSWER_EXTRACTION --> INDEX_PARSING
    
    INDEX_PARSING --> ERROR_CLASSIFICATION
    ERROR_CLASSIFICATION --> METRICS_CALCULATION
    METRICS_CALCULATION --> RESULT_OUTPUT
```

**Critique Template Pipeline Integration**

Sources: [code/templates/critique_template.txt:1-13]()

## Usage Patterns and Applications

### Primary Use Cases

1. **Error Identification**: Locating the first logical error in mathematical solutions
2. **Process Validation**: Verifying step-by-step reasoning correctness
3. **Benchmark Evaluation**: Systematic evaluation across mathematical reasoning datasets

### Template Characteristics

- **Deterministic Output**: Produces consistent paragraph indices for error locations
- **Early Exit Logic**: Focuses on first error rather than comprehensive error listing
- **Structured Input**: Requires pre-tagged paragraph formatting
- **Standardized Response**: Uses `\boxed{}` format for answer extraction compatibility

The critique template serves as a foundational component in ProcessBench's error detection capabilities, enabling systematic identification of reasoning errors across diverse mathematical problem types.

Sources: [code/templates/critique_template.txt:1-13]()

---

# Page: Judge Template

# Judge Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/templates/judge_template.txt](code/templates/judge_template.txt)

</details>



The Judge Template provides a structured prompt format for performing binary answer validation in mathematical reasoning evaluation. This template enables ProcessBench to determine whether an AI-generated solution produces the correct final answer when compared against a reference solution, regardless of the reasoning process used.

For information about error identification in mathematical solutions, see [Critique Template](#3.1). For solution formatting templates, see [Reformat Template](#3.3).

## Purpose and Scope

The Judge Template implements a binary comparison system that focuses exclusively on final answer correctness. It serves as a standardized evaluation mechanism within ProcessBench's evaluation frameworks, providing consistent formatting for answer validation tasks across different mathematical reasoning benchmarks.

The template abstracts the comparison logic into a reusable format that can be integrated with both general LLM evaluation and specialized Process Reward Model evaluation systems.

Sources: [code/templates/judge_template.txt:1-23]()

## Template Structure

The Judge Template follows a structured format with three main input placeholders and specific evaluation instructions:

```mermaid
flowchart TD
    subgraph template_components["Judge Template Components"]
        header["Template Header<br/>Task Definition"]
        problem_section["Math Problem Section<br/>{problem} placeholder"]
        reference_section["Reference Solution Section<br/>{solution} placeholder"]
        ai_section["AI Solution Section<br/>{response} placeholder"]
        instructions["Evaluation Instructions<br/>Final answer comparison"]
        output_format["Output Constraint<br/>Yes/No only"]
    end
    
    subgraph placeholder_mapping["Placeholder Mapping"]
        problem_var["{problem}"]
        solution_var["{solution}"] 
        response_var["{response}"]
    end
    
    header --> problem_section
    problem_section --> reference_section
    reference_section --> ai_section
    ai_section --> instructions
    instructions --> output_format
    
    problem_var --> problem_section
    solution_var --> reference_section
    response_var --> ai_section
```

**Template Structure Analysis**

The template consists of six distinct components that create a standardized evaluation framework. The placeholder system enables dynamic content injection while maintaining consistent formatting across evaluations.

Sources: [code/templates/judge_template.txt:1-23]()

## Template Content Analysis

The template content implements specific evaluation constraints and formatting requirements:

| Component | Line Range | Purpose | Key Features |
|-----------|------------|---------|--------------|
| Task Definition | 1 | Establishes evaluation objective | Focus on final answer matching |
| Problem Presentation | 5-7 | Context establishment | `{problem}` placeholder injection |
| Reference Solution | 9-11 | Ground truth provision | `{solution}` placeholder injection |
| AI Solution | 13-15 | Evaluation target | `{response}` placeholder injection |
| Evaluation Criteria | 19-21 | Comparison instructions | Process independence emphasis |
| Output Format | 23 | Response constraint | Binary Yes/No requirement |

The template explicitly states that reasoning process similarity is not required, only final answer correctness matters. This design choice enables evaluation of diverse solution approaches while maintaining objective comparison criteria.

Sources: [code/templates/judge_template.txt:1-23]()

## Integration with Evaluation Systems

The Judge Template integrates with ProcessBench's evaluation pipeline through template loading and placeholder substitution mechanisms:

```mermaid
flowchart LR
    subgraph evaluation_pipeline["Evaluation Pipeline Integration"]
        dataset_input["ProcessBench Dataset<br/>problem, solution data"]
        ai_generation["AI Model Response<br/>generated solution"]
        template_loader["Template Loading<br/>judge_template.txt"]
        placeholder_substitution["Placeholder Substitution<br/>{problem}, {solution}, {response}"]
        model_evaluation["LLM Judge Evaluation<br/>Binary Yes/No output"]
        result_processing["Result Processing<br/>Accuracy calculation"]
    end
    
    dataset_input --> placeholder_substitution
    ai_generation --> placeholder_substitution
    template_loader --> placeholder_substitution
    placeholder_substitution --> model_evaluation
    model_evaluation --> result_processing
    
    subgraph template_file["judge_template.txt"]
        template_content["Template Structure<br/>Lines 1-23"]
    end
    
    template_file --> template_loader
```

**Pipeline Integration Flow**

The Judge Template serves as a formatting intermediary between raw evaluation data and model-based judgment. The template loading mechanism enables consistent evaluation across different mathematical reasoning tasks and model types.

Sources: [code/templates/judge_template.txt:1-23]()

## Template Behavior Constraints

The Judge Template implements specific behavioral constraints that define its evaluation methodology:

### Answer Focus Constraint

The template explicitly constrains evaluation to final answer comparison, as defined in lines 19-21. This constraint enables:

- **Process Independence**: Different reasoning approaches can achieve the same final answer
- **Objective Evaluation**: Binary comparison reduces subjective judgment
- **Scalable Assessment**: Automated evaluation without human interpretation

### Output Format Enforcement

The template enforces a strict binary output format through line 23, requiring only "Yes" or "No" responses. This constraint supports:

- **Automated Processing**: Binary outputs enable programmatic result handling
- **Consistent Metrics**: Standardized responses across different judge models
- **Clear Decision Boundaries**: Eliminates ambiguous evaluation outcomes

### Content Presentation Structure

The template uses separator formatting (lines 3, 17) and section headers to create clear content boundaries, enabling:

- **Structured Input Processing**: Clear separation between problem components
- **Consistent Formatting**: Standardized presentation across evaluations
- **Template Reusability**: Generic structure supports various problem types

Sources: [code/templates/judge_template.txt:1-23]()

## Usage Context

The Judge Template operates within ProcessBench's broader template system, supporting both general LLM evaluation and specialized Process Reward Model evaluation workflows. The template's binary output format aligns with ProcessBench's focus on objective mathematical reasoning assessment.

The template design prioritizes final answer correctness over process correctness, distinguishing it from the Critique Template which focuses on step-by-step error identification. This design choice supports ProcessBench's dual evaluation paradigm, where both answer-based and process-based evaluation methods are supported.

Sources: [code/templates/judge_template.txt:1-23]()

---

# Page: Reformat Template

# Reformat Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/templates/reformat_template.txt](code/templates/reformat_template.txt)

</details>



This document covers the reformat template system used in ProcessBench for improving the readability and structure of mathematical solution text. The template reformats solutions by adding proper paragraphing without altering the mathematical content.

For information about error identification templates, see [Critique Template](#3.1). For information about solution validation templates, see [Judge Template](#3.2).

## Purpose and Scope

The reformat template serves as a text processing component that transforms poorly formatted mathematical solutions into well-structured, readable paragraphs. It operates as a formatting-only transformation that preserves all mathematical content while improving presentation structure.

**Sources:** [code/templates/reformat_template.txt:1-31]()

## Template Architecture

The reformat template integrates with ProcessBench's evaluation pipeline to standardize solution formatting before analysis or presentation.

### Template System Integration

```mermaid
flowchart TD
    subgraph "ProcessBench Template System"
        critique_template["critique_template.txt<br/>Error Analysis"]
        judge_template["judge_template.txt<br/>Binary Comparison"]  
        reformat_template["reformat_template.txt<br/>Formatting"]
    end
    
    subgraph "Input Sources"
        raw_solutions["Raw Solutions<br/>Unformatted Text"]
        math_problems["Mathematical Problems<br/>Problem Context"]
    end
    
    subgraph "Processing Pipeline"
        format_step["Formatting Step<br/>reformat_template application"]
        structured_output["Structured Output<br/>Paragraphed Solutions"]
    end
    
    raw_solutions --> format_step
    math_problems --> format_step
    reformat_template --> format_step
    format_step --> structured_output
    
    structured_output --> critique_template
    structured_output --> judge_template
```

**Sources:** [code/templates/reformat_template.txt:1-31]()

## Template Structure

The reformat template consists of instructional content and parameter placeholders for dynamic content injection.

### Core Components

| Component | Purpose | Location |
|-----------|---------|----------|
| Instructions | Formatting guidelines and rules | Lines 1-20 |
| Separator | Visual boundary marker | Line 21 |
| Problem placeholder | `{problem}` parameter | Line 27 |
| Response placeholder | `{response}` parameter | Line 31 |

### Template Parameters

```mermaid
flowchart LR
    subgraph "Template Parameters"
        problem_param["{problem}<br/>Mathematical problem statement"]
        response_param["{response}<br/>Solution text to reformat"]
    end
    
    subgraph "Input Data"
        problem_text["Problem Text<br/>Original mathematical problem"]
        solution_text["Solution Text<br/>Unformatted solution content"]
    end
    
    subgraph "Template Processing"
        reformat_template_file["reformat_template.txt<br/>Template file with placeholders"]
        formatted_prompt["Formatted Prompt<br/>Complete instruction with data"]
    end
    
    problem_text --> problem_param
    solution_text --> response_param
    problem_param --> reformat_template_file
    response_param --> reformat_template_file
    reformat_template_file --> formatted_prompt
```

**Sources:** [code/templates/reformat_template.txt:25-31]()

## Formatting Guidelines

The template enforces specific formatting rules to ensure consistent paragraph structure across mathematical solutions.

### Paragraph Structure Rules

The template specifies paragraph creation guidelines through several key directives:

- **Paragraph breaks**: Use `\n\n` to separate distinct reasoning steps
- **Content preservation**: No alteration of mathematical content except list conversion
- **Formula integration**: Include mathematical formulas within paragraph text rather than isolating them
- **Length management**: Avoid overly long paragraphs that contain multiple reasoning steps

**Sources:** [code/templates/reformat_template.txt:3-17]()

### Content Transformation Rules

```mermaid
flowchart TD
    subgraph "Allowed Transformations"
        list_conversion["List Conversion<br/>Itemized lists → 'First/Second/Third'"]
        paragraph_insertion["Paragraph Insertion<br/>Add \\n\\n breaks"]
    end
    
    subgraph "Prohibited Changes"
        content_modification["Content Modification<br/>Mathematical accuracy changes"]
        formula_isolation["Formula Isolation<br/>Separate formula paragraphs"]
    end
    
    subgraph "Input Content"
        original_solution["Original Solution<br/>Unformatted text"]
    end
    
    subgraph "Output Content"  
        formatted_solution["Formatted Solution<br/>Paragraphed text"]
    end
    
    original_solution --> list_conversion
    original_solution --> paragraph_insertion
    list_conversion --> formatted_solution
    paragraph_insertion --> formatted_solution
    
    original_solution -.-> content_modification
    original_solution -.-> formula_isolation
    content_modification -.->|"Forbidden"| formatted_solution
    formula_isolation -.->|"Forbidden"| formatted_solution
```

**Sources:** [code/templates/reformat_template.txt:3-17]()

## Implementation Context

The reformat template operates within ProcessBench's text processing pipeline, typically applied before evaluation steps that require well-structured solution text.

### Processing Flow

The template functions as a preprocessing step in solution analysis:

1. **Input reception**: Receives mathematical problem and unformatted solution
2. **Template application**: Applies formatting rules through LLM processing
3. **Output generation**: Produces paragraphed solution text
4. **Pipeline continuation**: Formatted text proceeds to evaluation stages

**Sources:** [code/templates/reformat_template.txt:1-31]()

### Template Usage Pattern

```mermaid
sequenceDiagram
    participant Input as "Input Data"
    participant Template as "reformat_template.txt" 
    participant LLM as "Language Model"
    participant Output as "Formatted Solution"
    
    Input->>Template: problem text, solution text
    Template->>LLM: formatted prompt with guidelines
    LLM->>LLM: apply formatting rules
    LLM->>Output: paragraphed solution
    Output->>Template: completion signal
```

**Sources:** [code/templates/reformat_template.txt:19-31]()

The reformat template provides essential text structuring functionality that enhances the readability and processability of mathematical solutions within the ProcessBench evaluation framework, maintaining content fidelity while improving presentation quality.

---

# Page: Setup and Usage

# Setup and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/example.sh](code/example.sh)
- [code/run_eval.py](code/run_eval.py)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing ProcessBench dependencies, configuring the evaluation system, and running mathematical reasoning evaluations. It covers both the general LLM evaluation pipeline and the Process Reward Model evaluation approach.

For detailed information about the evaluation methodologies themselves, see [General LLM Evaluation](#2.1) and [Process Reward Model Evaluation](#2.2). For information about prompt templates used during evaluation, see [Prompt Templates](#3).

## Prerequisites

ProcessBench requires a GPU-enabled environment with sufficient memory to run large language models. The system is designed to work with CUDA-compatible hardware and leverages tensor parallelism for multi-GPU setups.

### Hardware Requirements

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| GPU Memory | 24GB VRAM | 80GB+ VRAM for 70B+ models |
| System RAM | 32GB | 64GB+ |
| Storage | 100GB free space | 500GB+ for model caching |
| GPU Count | 1 CUDA GPU | 2-8 GPUs for tensor parallelism |

### Software Dependencies

The system requires Python 3.8+ with specific versions of key ML libraries to ensure compatibility with the vLLM inference engine and model serving infrastructure.

**Installation Setup Flow**
```mermaid
flowchart TD
    PYTHON["Python 3.8+<br/>Environment Setup"]
    DEPS["Install Dependencies<br/>requirements.txt"]
    TORCH["torch==2.4.0<br/>GPU Support"]
    TRANS["transformers==4.46.1<br/>Model Loading"]
    VLLM["vllm==0.6.3.post1<br/>Inference Engine"]
    VALIDATE["Validation<br/>torch.cuda.is_available()"]
    
    PYTHON --> DEPS
    DEPS --> TORCH
    DEPS --> TRANS  
    DEPS --> VLLM
    TORCH --> VALIDATE
    TRANS --> VALIDATE
    VLLM --> VALIDATE
    
    style PYTHON fill:#f9f9f9
    style VALIDATE fill:#e8f5e8
```

Sources: [requirements.txt:1-4]()

## Installation

### Step 1: Clone Repository and Install Dependencies

```bash
git clone https://github.com/QwenLM/ProcessBench
cd ProcessBench
pip install -r requirements.txt
```

The core dependencies specified in `requirements.txt` include:
- `torch==2.4.0` - PyTorch framework for tensor operations and CUDA support
- `transformers==4.46.1` - Hugging Face library for model loading and tokenization  
- `vllm==0.6.3.post1` - High-performance inference engine with PagedAttention

Sources: [requirements.txt:1-4]()

### Step 2: Verify GPU Setup

Ensure CUDA is properly configured and accessible to PyTorch:

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
```

The evaluation system automatically detects available GPUs and configures tensor parallelism via `torch.cuda.device_count()` in the vLLM initialization.

Sources: [code/run_eval.py:53]()

## Configuration Options

The main evaluation script `run_eval.py` accepts several command-line arguments that control the evaluation behavior, model selection, and output generation.

**Command Line Interface Structure**
```mermaid
flowchart LR
    subgraph "Required Arguments"
        MODEL_PATH["--model_path<br/>Model identifier or path"]
    end
    
    subgraph "Dataset Selection"
        CONFIGS["--configs<br/>gsm8k, math<br/>olympiadbench, omnimath"]
    end
    
    subgraph "Generation Strategy"
        VOTING["--use_voting<br/>Enable ensemble voting"]
        VOTING_N["--voting_n<br/>Number of generations (default: 8)"]
    end
    
    subgraph "Output Control"
        OUTPUT_DIR["--output_dir<br/>Result directory (default: ./outputs)"]
    end
    
    MODEL_PATH --> RUN_EVAL["run_eval.py"]
    CONFIGS --> RUN_EVAL
    VOTING --> RUN_EVAL
    VOTING_N --> RUN_EVAL
    OUTPUT_DIR --> RUN_EVAL
    
    style MODEL_PATH fill:#ffebee
    style RUN_EVAL fill:#e8f5e8
```

### Core Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model_path` | str | Required | Hugging Face model identifier or local path |
| `--configs` | List[str] | All configs | Dataset configurations to evaluate |
| `--output_dir` | str | `./outputs` | Directory for storing results |
| `--use_voting` | bool | False | Enable ensemble voting mechanism |
| `--voting_n` | int | 8 | Number of generations for voting |

Sources: [code/run_eval.py:35-42]()

### Dataset Configuration Options

The system supports four mathematical reasoning benchmarks, each accessible via the `--configs` argument:

- `gsm8k` - Grade School Math 8K problems
- `math` - Competition mathematics problems  
- `olympiadbench` - Mathematical olympiad problems
- `omnimath` - Comprehensive mathematics benchmark

If no configs are specified, all four datasets are evaluated by default.

Sources: [code/run_eval.py:36-37](), [code/run_eval.py:69-70]()

## Running Evaluations

### Basic Evaluation

The simplest evaluation run uses deterministic generation with temperature 0 for consistent results:

```bash
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --configs gsm8k
```

This command evaluates the Qwen2.5-72B-Instruct model on the GSM8K dataset using single-generation mode.

Sources: [code/example.sh:5-7]()

### Ensemble Voting Evaluation  

For improved reliability, enable voting with multiple generations:

```bash
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --configs gsm8k math \
    --use_voting \
    --voting_n 8
```

The voting mechanism generates multiple solutions and uses majority vote for the final prediction.

**Voting Generation Process**
```mermaid
flowchart TD
    INPUT["Input Problem<br/>apply_chat_template()"]
    GENERATE["Generate N Solutions<br/>SamplingParams(n=voting_n)"]
    EXTRACT["Extract Answers<br/>extract_answer()"]
    FILTER["Filter Valid Predictions<br/>Remove None values"]
    VOTE["Majority Vote<br/>Counter().most_common()"]
    OUTPUT["Final Prediction<br/>int(pred)"]
    
    INPUT --> GENERATE
    GENERATE --> EXTRACT
    EXTRACT --> FILTER
    FILTER --> VOTE
    VOTE --> OUTPUT
    
    style GENERATE fill:#fff3e0
    style VOTE fill:#e8f5e8
```

Sources: [code/run_eval.py:98-108]()

### Multi-Dataset Evaluation

Evaluate across all supported benchmarks:

```bash
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --output_dir ./results
```

When no `--configs` are specified, the system defaults to evaluating all four datasets.

Sources: [code/run_eval.py:69-70]()

## Model Initialization and Serving

The evaluation system initializes models using vLLM for high-performance inference with automatic optimization features:

**vLLM Configuration Pipeline**
```mermaid
flowchart TB
    subgraph "Model Loading"
        TOKENIZER["AutoTokenizer.from_pretrained()<br/>args.model_path"]
        TEMPLATE["critique_template.txt<br/>Prompt template loading"]
    end
    
    subgraph "vLLM Engine Setup"  
        LLM_INIT["LLM() Initialization"]
        GPU_MEM["gpu_memory_utilization=0.95"]
        TENSOR_PAR["tensor_parallel_size<br/>torch.cuda.device_count()"]
        PREFIX_CACHE["enable_prefix_caching=True"]
        SWAP["swap_space=16"]
        MAX_SEQS["max_num_seqs=20"]
    end
    
    subgraph "Sampling Configuration"
        TEMP_CHECK{"use_voting?"}
        DETERMINISTIC["temperature=0<br/>seed=42"]
        STOCHASTIC["temperature=1.0<br/>top_p=0.9<br/>n=voting_n"]
    end
    
    TOKENIZER --> LLM_INIT
    TEMPLATE --> LLM_INIT
    
    LLM_INIT --> GPU_MEM
    LLM_INIT --> TENSOR_PAR
    LLM_INIT --> PREFIX_CACHE
    LLM_INIT --> SWAP
    LLM_INIT --> MAX_SEQS
    
    LLM_INIT --> TEMP_CHECK
    TEMP_CHECK -->|False| DETERMINISTIC
    TEMP_CHECK -->|True| STOCHASTIC
    
    style LLM_INIT fill:#e8f5e8
    style TEMP_CHECK fill:#fff3e0
```

The system automatically configures tensor parallelism based on available GPU count and enables prefix caching for memory efficiency during batch inference.

Sources: [code/run_eval.py:46-47](), [code/run_eval.py:50-56](), [code/run_eval.py:57-66]()

## Output Structure and Analysis

### Generated Output Files

Each evaluation run produces structured JSONL files containing detailed results:

| File Pattern | Content | Description |
|--------------|---------|-------------|
| `{config}_error.jsonl` | Problems with process errors | Items where `label != -1` |
| `{config}_correct.jsonl` | Correct reasoning processes | Items where `label == -1` |

**Output Data Schema**
```mermaid
flowchart LR
    subgraph "Input Data Fields"
        ID["id: Problem identifier"]
        GENERATOR["generator: Solution source"] 
        PROBLEM["problem: Math problem text"]
        STEPS["steps: Step-by-step solution"]
        FINAL_ANS["final_answer_correct: bool"]
        LABEL["label: Ground truth error step"]
    end
    
    subgraph "Generated Fields"
        CRITIQUE["generated_critique: Model output"]
        PREDICTION["prediction: Extracted answer"]
        MATCH["match: pred == label"]
    end
    
    ID --> CRITIQUE
    GENERATOR --> CRITIQUE  
    PROBLEM --> CRITIQUE
    STEPS --> CRITIQUE
    FINAL_ANS --> CRITIQUE
    LABEL --> MATCH
    
    CRITIQUE --> PREDICTION
    PREDICTION --> MATCH
    
    style CRITIQUE fill:#e8f5e8
    style MATCH fill:#fff3e0
```

Sources: [code/run_eval.py:86-114](), [code/run_eval.py:117-125]()

### Performance Metrics

The system calculates three key evaluation metrics for each dataset:

- **Error Accuracy** (`acc1`) - Correctly identified process errors
- **Correct Accuracy** (`acc2`) - Correctly identified valid processes  
- **F1 Score** (`f1`) - Harmonic mean of error and correct accuracy

```bash
gsm8k error acc: 85.2, correct acc: 92.1, f1: 88.5
```

The F1 calculation uses: `f1 = 2 * acc1 * acc2 / (acc1 + acc2)`

Sources: [code/run_eval.py:127-130]()

## Answer Extraction and Validation

The system uses a robust pattern-matching approach to extract numerical answers from generated text:

**Answer Processing Pipeline**  
```mermaid
flowchart TD
    TEXT["Generated Text<br/>Model output"]
    REGEX["extract_answer()<br/>\\boxed{([^}]*)} pattern"]
    MATCHES["re.findall()<br/>All boxed expressions"]
    LAST["matches[-1].strip()<br/>Take final answer"]
    CONVERT["int(pred)<br/>Convert to integer"]
    VALIDATE["Prediction validation<br/>Handle exceptions"]
    
    TEXT --> REGEX
    REGEX --> MATCHES
    MATCHES --> LAST
    LAST --> CONVERT
    CONVERT --> VALIDATE
    
    style REGEX fill:#fff3e0
    style VALIDATE fill:#e8f5e8
```

The `extract_answer()` function specifically looks for LaTeX-style boxed answers and handles cases where conversion to integer fails by returning `None`.

Sources: [code/run_eval.py:12-17](), [code/run_eval.py:92-96](), [code/run_eval.py:105-108]()

## Common Usage Patterns

### Batch Evaluation Workflow

For systematic evaluation across multiple models and datasets:

```bash
# Set working directory
work_dir=/path/to/ProcessBench
cd ${work_dir}

# Evaluate specific model on all datasets
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --output_dir ./results/qwen2.5-72b

# Enable voting for improved reliability
python run_eval.py \
    --model_path Qwen/Qwen2.5-72B-Instruct \
    --use_voting \
    --voting_n 8 \
    --output_dir ./results/qwen2.5-72b-voting
```

Sources: [code/example.sh:1-7]()

### Memory Management

For large models, the system automatically optimizes memory usage through:

- GPU memory utilization set to 95% of available VRAM
- Tensor parallelism across all available GPUs  
- Prefix caching to reduce redundant computations
- Swap space allocation for overflow handling

These optimizations are configured automatically in the vLLM initialization without requiring manual tuning.

Sources: [code/run_eval.py:52-55]()