<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · page 3 Evaluation Systems · fetched 2026-12-07 -->

# Evaluation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/benchmarks/math-evaluation-harness/math_eval.py](evals/benchmarks/math-evaluation-harness/math_eval.py)
- [evals/benchmarks/math-evaluation-harness/rm_maj_eval.py](evals/benchmarks/math-evaluation-harness/rm_maj_eval.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py)
- [evals/benchmarks/simple-evals/README.md](evals/benchmarks/simple-evals/README.md)
- [evals/benchmarks/simple-evals/run_multilingual_mmlu.py](evals/benchmarks/simple-evals/run_multilingual_mmlu.py)
- [evals/benchmarks/simple-evals/simple_evals.py](evals/benchmarks/simple-evals/simple_evals.py)
- [evals/game/eval.py](evals/game/eval.py)
- [evals/game/run.sh](evals/game/run.sh)
- [run.sh](run.sh)

</details>



This document covers the comprehensive evaluation infrastructure used to assess model performance across mathematical reasoning, strategic game-playing, and general benchmarking tasks. The evaluation systems provide both online evaluation during training and offline evaluation for comprehensive model assessment.

For information about the core training components, see [SPIRAL Training System](#2). For details about specific mathematical processing, see [Mathematical Evaluation](#3.1).

## Overview

The evaluation systems consist of three main components that work together to provide comprehensive model assessment:

```mermaid
graph TD
    subgraph "Mathematical Evaluation"
        MATH_HARNESS["math_eval.py<br/>Math Evaluation Harness"]
        DATASETS["Math Datasets<br/>GSM8K, MATH, ASDiv"]
        LATEX_PROC["LaTeX Processing<br/>Symbolic Math"]
        PYTHON_EXEC["PythonExecutor<br/>Code Execution"]
        
        MATH_HARNESS --> DATASETS
        MATH_HARNESS --> LATEX_PROC
        MATH_HARNESS --> PYTHON_EXEC
    end
    
    subgraph "Game Evaluation"
        GAME_EVAL["eval.py<br/>Game Orchestration"]
        VLLM_COLLECTOR["VLLMCollector<br/>Data Collection"]
        GAME_ENVS["Game Environments<br/>TicTacToe, KuhnPoker, Nim"]
        
        GAME_EVAL --> VLLM_COLLECTOR
        VLLM_COLLECTOR --> GAME_ENVS
    end
    
    subgraph "Benchmark Frameworks"
        SIMPLE_EVALS["simple_evals.py<br/>Lightweight Evaluation"]
        QWQ_EVAL["QwQ Evaluation<br/>Specialized Assessment"]
        COMMON_INFRA["Common Infrastructure<br/>Report Generation"]
        
        SIMPLE_EVALS --> COMMON_INFRA
        QWQ_EVAL --> COMMON_INFRA
    end
    
    subgraph "Infrastructure Layer"
        VLLM_SERVERS["vLLM Servers<br/>Model Serving"]
        DATA_STORAGE["Data Storage<br/>CSV, JSON, JSONL"]
        WANDB_LOGGING["Weights & Biases<br/>Experiment Tracking"]
    end
    
    MATH_HARNESS --> VLLM_SERVERS
    GAME_EVAL --> VLLM_SERVERS
    SIMPLE_EVALS --> VLLM_SERVERS
    
    VLLM_COLLECTOR --> DATA_STORAGE
    MATH_HARNESS --> DATA_STORAGE
    SIMPLE_EVALS --> DATA_STORAGE
    
    GAME_EVAL --> WANDB_LOGGING
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:1-429](), [evals/game/eval.py:1-197](), [evals/benchmarks/simple-evals/simple_evals.py:1-190]()

## Mathematical Evaluation System

The mathematical evaluation system centers around the `math_eval.py` harness, which provides comprehensive assessment of mathematical reasoning capabilities across multiple datasets and prompt types.

### Core Components

```mermaid
graph TD
    subgraph "Main Evaluation Flow"
        PARSE_ARGS["parse_args()<br/>Argument Processing"]
        SETUP["setup()<br/>Model Loading"]
        MAIN["main()<br/>Evaluation Loop"]
        PREPARE_DATA["prepare_data()<br/>Data Preparation"]
        
        PARSE_ARGS --> SETUP
        SETUP --> MAIN
        MAIN --> PREPARE_DATA
    end
    
    subgraph "Data Processing"
        LOAD_DATA["load_data()<br/>Dataset Loading"]
        PARSE_QUESTION["parse_question()<br/>Question Parsing"]
        PARSE_GT["parse_ground_truth()<br/>Answer Parsing"]
        CONSTRUCT_PROMPT["construct_prompt()<br/>Prompt Construction"]
        
        PREPARE_DATA --> LOAD_DATA
        LOAD_DATA --> PARSE_QUESTION
        PARSE_QUESTION --> PARSE_GT
        PARSE_GT --> CONSTRUCT_PROMPT
    end
    
    subgraph "Execution Pipeline"
        PYTHON_EXECUTOR["PythonExecutor<br/>Code Execution"]
        GENERATE_COMPLETIONS["generate_completions()<br/>Model Inference"]
        EXTRACT_PROGRAM["extract_program()<br/>Code Extraction"]
        EVALUATE["evaluate()<br/>Answer Grading"]
        
        CONSTRUCT_PROMPT --> GENERATE_COMPLETIONS
        GENERATE_COMPLETIONS --> EXTRACT_PROGRAM
        EXTRACT_PROGRAM --> PYTHON_EXECUTOR
        PYTHON_EXECUTOR --> EVALUATE
    end
    
    subgraph "Model Interfaces"
        VLLM_LLM["vLLM.LLM<br/>vLLM Interface"]
        HF_MODEL["load_hf_lm_and_tokenizer()<br/>HuggingFace Interface"]
        SAMPLING_PARAMS["SamplingParams<br/>Generation Config"]
        
        GENERATE_COMPLETIONS --> VLLM_LLM
        GENERATE_COMPLETIONS --> HF_MODEL
        VLLM_LLM --> SAMPLING_PARAMS
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:19-56](), [evals/benchmarks/math-evaluation-harness/math_eval.py:106-166](), [evals/benchmarks/math-evaluation-harness/math_eval.py:175-422]()

### Evaluation Configuration

The system supports multiple evaluation configurations through command-line arguments:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `data_names` | Datasets to evaluate | `"gsm8k,math"` |
| `model_name_or_path` | Model identifier | `"gpt-4"` |
| `prompt_type` | Prompting strategy | `"tool-integrated"` |
| `num_test_sample` | Sample size | `-1` (full dataset) |
| `temperature` | Generation temperature | `0` |
| `n_sampling` | Number of samples | `1` |
| `use_vllm` | Use vLLM backend | `False` |

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:20-56]()

### Prompt Types and Execution

The evaluation system supports multiple prompt types with different execution strategies:

```mermaid
graph TD
    subgraph "Prompt Types"
        COT["Chain-of-Thought<br/>cot"]
        PAL["Program-Aided Language<br/>pal"]
        TOOL_INT["Tool-Integrated<br/>tool-integrated"]
        JIUZHANG["Jiuzhang TORA<br/>jiuzhang_tora"]
    end
    
    subgraph "Execution Strategies"
        DIRECT["Direct Answer<br/>No Execution"]
        CODE_EXEC["Code Execution<br/>Python Interpreter"]
        MULTI_TURN["Multi-Turn<br/>Function Calls"]
    end
    
    subgraph "Stop Conditions"
        STOP_WORDS["Stop Words<br/>Context-Specific"]
        MAX_FUNC_CALL["Max Function Calls<br/>max_func_call=4"]
        TOKEN_LIMIT["Token Limit<br/>max_tokens_per_call"]
    end
    
    COT --> DIRECT
    PAL --> CODE_EXEC
    TOOL_INT --> MULTI_TURN
    JIUZHANG --> MULTI_TURN
    
    CODE_EXEC --> STOP_WORDS
    MULTI_TURN --> MAX_FUNC_CALL
    DIRECT --> TOKEN_LIMIT
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:253-268](), [evals/benchmarks/math-evaluation-harness/math_eval.py:322-351]()

## Game Evaluation System

The game evaluation system orchestrates competitive evaluation between models across multiple strategic reasoning environments using the `VLLMCollector` for data collection.

### Game Evaluation Architecture

```mermaid
graph TD
    subgraph "Evaluation Orchestration"
        EVAL_PY["eval.py<br/>Main Orchestrator"]
        PARSE_ARGS["parse_args()<br/>Configuration"]
        COLLECT_DATA["collect_data()<br/>Data Collection"]
        ANALYZE_DATA["analyze_data()<br/>Analysis & Logging"]
        
        EVAL_PY --> PARSE_ARGS
        PARSE_ARGS --> COLLECT_DATA
        COLLECT_DATA --> ANALYZE_DATA
    end
    
    subgraph "Data Collection Infrastructure"
        VLLM_COLLECTOR["VLLMCollector<br/>Core Collector"]
        CHECKPOINT_PATHS["checkpoint_paths<br/>Model Management"]
        OPENROUTER_IDS["get_openrouter_model_ids()<br/>External Models"]
        
        COLLECT_DATA --> VLLM_COLLECTOR
        VLLM_COLLECTOR --> CHECKPOINT_PATHS
        VLLM_COLLECTOR --> OPENROUTER_IDS
    end
    
    subgraph "Game Environments"
        TICTACTOE["TicTacToe-v0<br/>Spatial Reasoning"]
        KUHNPOKER["KuhnPoker-v1<br/>Strategic Reasoning"]
        NIM["Nim-v0<br/>Mathematical Strategy"]
        LIARS_DICE["LiarsDice-v1<br/>Deception & Probability"]
        
        VLLM_COLLECTOR --> TICTACTOE
        VLLM_COLLECTOR --> KUHNPOKER
        VLLM_COLLECTOR --> NIM
        VLLM_COLLECTOR --> LIARS_DICE
    end
    
    subgraph "Analysis & Logging"
        WANDB_SUMMARY["analyze()<br/>Wandb Summary"]
        CSV_DATA["CSV Data<br/>Episode Logging"]
        METRICS["Win Rate Metrics<br/>Performance Analysis"]
        
        ANALYZE_DATA --> WANDB_SUMMARY
        WANDB_SUMMARY --> CSV_DATA
        CSV_DATA --> METRICS
    end
```

**Sources:** [evals/game/eval.py:8-119](), [evals/game/eval.py:122-170](), [evals/game/eval.py:171-196]()

### Game Evaluation Configuration

The evaluation system supports extensive configuration through command-line arguments:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `model_path` | Primary model path | Required |
| `opponents` | Opponent model list | `None` |
| `env_ids` | Environment identifiers | Required |
| `episodes` | Number of episodes | Required |
| `max_seq_len` | Maximum sequence length | Required |
| `tensor_parallel_size` | GPU parallelization | `1` |
| `vllm_max_num_seq` | vLLM batch size | `64` |
| `max_workers` | Parallel environments | `512` |

**Sources:** [evals/game/eval.py:8-119](), [evals/game/run.sh:1-124]()

### VLLMCollector Integration

The `VLLMCollector` serves as the core data collection component, managing model serving, environment interactions, and episode logging:

```mermaid
graph TD
    subgraph "VLLMCollector Context"
        INIT["__init__()<br/>Initialization"]
        ENTER["__enter__()<br/>Setup"]
        EXIT["__exit__()<br/>Cleanup"]
        EVALUATE["evaluate()<br/>Main Collection"]
        
        INIT --> ENTER
        ENTER --> EVALUATE
        EVALUATE --> EXIT
    end
    
    subgraph "Model Management"
        CHECKPOINT_PATHS["checkpoint_paths<br/>Local Models"]
        OPENROUTER["OpenRouter Models<br/>External APIs"]
        VLLM_SERVERS["vLLM Servers<br/>Model Serving"]
        
        EVALUATE --> CHECKPOINT_PATHS
        EVALUATE --> OPENROUTER
        CHECKPOINT_PATHS --> VLLM_SERVERS
    end
    
    subgraph "Environment Execution"
        ENV_IDS["env_ids<br/>Environment List"]
        NUM_EPISODES["num_episodes<br/>Episode Count"]
        MODEL_OPPONENT["model_name, opponent_names<br/>Player Configuration"]
        
        EVALUATE --> ENV_IDS
        EVALUATE --> NUM_EPISODES
        EVALUATE --> MODEL_OPPONENT
    end
    
    subgraph "Data Output"
        OUTPUT_DIR["output_dir<br/>Data Storage"]
        CSV_LOGGING["CSV Logging<br/>Episode Data"]
        WANDB_INTEGRATION["Wandb Integration<br/>Experiment Tracking"]
        
        EVALUATE --> OUTPUT_DIR
        OUTPUT_DIR --> CSV_LOGGING
        CSV_LOGGING --> WANDB_INTEGRATION
    end
```

**Sources:** [evals/game/eval.py:151-169](), [evals/game/eval.py:4-5]()

## Benchmarking Frameworks

The repository includes multiple benchmarking frameworks for different evaluation scenarios, with `simple_evals.py` providing the primary lightweight evaluation interface.

### Simple Evaluations Framework

```mermaid
graph TD
    subgraph "Simple Evals Main Flow"
        MAIN["main()<br/>Entry Point"]
        PARSE_ARGS["ArgumentParser<br/>CLI Configuration"]
        GET_EVALS["get_evals()<br/>Eval Factory"]
        MODELS_SETUP["Model Setup<br/>Sampler Creation"]
        
        MAIN --> PARSE_ARGS
        PARSE_ARGS --> MODELS_SETUP
        MODELS_SETUP --> GET_EVALS
    end
    
    subgraph "Evaluation Types"
        MMLU_PRO["MMLUProEval<br/>Advanced MMLU"]
        MATH_EVAL["MathEval<br/>Mathematical Reasoning"]
        GPQA_EVAL["GPQAEval<br/>Graduate Physics"]
        HUMANEVAL["HumanEval<br/>Code Generation"]
        MGSM_EVAL["MGSMEval<br/>Multilingual Math"]
        DROP_EVAL["DropEval<br/>Reading Comprehension"]
        SIMPLEQA["SimpleQAEval<br/>Question Answering"]
        KNOWLOGIC["KnowLogicEval<br/>Knowledge & Logic"]
        
        GET_EVALS --> MMLU_PRO
        GET_EVALS --> MATH_EVAL
        GET_EVALS --> GPQA_EVAL
        GET_EVALS --> HUMANEVAL
        GET_EVALS --> MGSM_EVAL
        GET_EVALS --> DROP_EVAL
        GET_EVALS --> SIMPLEQA
        GET_EVALS --> KNOWLOGIC
    end
    
    subgraph "Sampler Infrastructure"
        CHAT_COMPLETION["ChatCompletionSampler<br/>Primary Interface"]
        GRADING_SAMPLER["Grading Sampler<br/>GPT-4o"]
        EQUALITY_CHECKER["Equality Checker<br/>GPT-4-turbo"]
        
        MODELS_SETUP --> CHAT_COMPLETION
        SIMPLEQA --> GRADING_SAMPLER
        MATH_EVAL --> EQUALITY_CHECKER
    end
    
    subgraph "Output Generation"
        RESULTS["Results Collection<br/>Metrics & Scores"]
        REPORTS["HTML Reports<br/>Detailed Analysis"]
        CSV_OUTPUT["CSV Output<br/>Structured Data"]
        
        GET_EVALS --> RESULTS
        RESULTS --> REPORTS
        RESULTS --> CSV_OUTPUT
    end
```

**Sources:** [evals/benchmarks/simple-evals/simple_evals.py:19-166](), [evals/benchmarks/simple-evals/simple_evals.py:67-104]()

### Configuration and Model Support

The simple evaluations framework supports flexible model configuration:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `model_name_or_path` | Model identifier | `"gpt-4o"` |
| `base_url` | Custom API endpoint | `"http://localhost:8000"` |
| `max_tokens` | Generation limit | `2048` |
| `tasks` | Evaluation tasks | `["math", "gpqa"]` |
| `examples` | Sample size override | `10` |
| `debug` | Debug mode | `True/False` |

**Sources:** [evals/benchmarks/simple-evals/simple_evals.py:23-38](), [evals/benchmarks/simple-evals/simple_evals.py:42-62]()

## Infrastructure Components

### Model Serving Infrastructure

The evaluation systems rely on robust model serving infrastructure that supports both local and external model access:

```mermaid
graph TD
    subgraph "vLLM Integration"
        VLLM_LLM["vLLM.LLM<br/>Local Model Serving"]
        SAMPLING_PARAMS["SamplingParams<br/>Generation Config"]
        TENSOR_PARALLEL["tensor_parallel_size<br/>GPU Parallelization"]
        PIPELINE_PARALLEL["pipeline_parallel_size<br/>Pipeline Parallelization"]
        
        VLLM_LLM --> SAMPLING_PARAMS
        VLLM_LLM --> TENSOR_PARALLEL
        VLLM_LLM --> PIPELINE_PARALLEL
    end
    
    subgraph "External Model Access"
        OPENROUTER["OpenRouter API<br/>External Models"]
        OPENAI_API["OpenAI API<br/>GPT Models"]
        CHAT_COMPLETION["ChatCompletionSampler<br/>Unified Interface"]
        
        OPENROUTER --> CHAT_COMPLETION
        OPENAI_API --> CHAT_COMPLETION
    end
    
    subgraph "Data Management"
        JSONL_FILES["JSONL Files<br/>Structured Data"]
        CSV_MANAGER["CSV Manager<br/>Episode Logging"]
        WANDB_LOGGING["Weights & Biases<br/>Experiment Tracking"]
        
        JSONL_FILES --> CSV_MANAGER
        CSV_MANAGER --> WANDB_LOGGING
    end
    
    subgraph "Execution Environment"
        PYTHON_EXECUTOR["PythonExecutor<br/>Code Execution"]
        TIMEOUT_DECORATOR["timeout_decorator<br/>Execution Safety"]
        GET_ANSWER_EXPR["get_answer_expr<br/>Result Extraction"]
        
        PYTHON_EXECUTOR --> TIMEOUT_DECORATOR
        PYTHON_EXECUTOR --> GET_ANSWER_EXPR
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:129-147](), [evals/benchmarks/simple-evals/simple_evals.py:45-49](), [evals/benchmarks/math-evaluation-harness/math_eval.py:182-186]()

### Data Processing Pipeline

The evaluation systems implement comprehensive data processing pipelines for handling diverse input formats and generating structured outputs:

```mermaid
graph TD
    subgraph "Input Processing"
        LOAD_JSONL["load_jsonl()<br/>Data Loading"]
        PARSE_QUESTION["parse_question()<br/>Question Processing"]
        PARSE_GT["parse_ground_truth()<br/>Answer Processing"]
        CONSTRUCT_PROMPT["construct_prompt()<br/>Prompt Generation"]
        
        LOAD_JSONL --> PARSE_QUESTION
        PARSE_QUESTION --> PARSE_GT
        PARSE_GT --> CONSTRUCT_PROMPT
    end
    
    subgraph "Execution Pipeline"
        GENERATE_COMPLETIONS["generate_completions()<br/>Model Inference"]
        EXTRACT_PROGRAM["extract_program()<br/>Code Extraction"]
        BATCH_APPLY["batch_apply()<br/>Batch Processing"]
        RUN_EXECUTE["run_execute()<br/>Result Processing"]
        
        CONSTRUCT_PROMPT --> GENERATE_COMPLETIONS
        GENERATE_COMPLETIONS --> EXTRACT_PROGRAM
        EXTRACT_PROGRAM --> BATCH_APPLY
        BATCH_APPLY --> RUN_EXECUTE
    end
    
    subgraph "Output Generation"
        SAVE_JSONL["save_jsonl()<br/>Data Persistence"]
        EVALUATE_FUNC["evaluate()<br/>Scoring"]
        METRICS_JSON["Metrics JSON<br/>Result Summary"]
        
        RUN_EXECUTE --> SAVE_JSONL
        SAVE_JSONL --> EVALUATE_FUNC
        EVALUATE_FUNC --> METRICS_JSON
    end
    
    subgraph "Quality Control"
        CHOICE_ANSWER_CLEAN["choice_answer_clean()<br/>Answer Normalization"]
        IS_MULTI_CHOICE["is_multi_choice()<br/>Format Validation"]
        STRIP_STRING["strip_string()<br/>Text Cleaning"]
        
        RUN_EXECUTE --> CHOICE_ANSWER_CLEAN
        CHOICE_ANSWER_CLEAN --> IS_MULTI_CHOICE
        IS_MULTI_CHOICE --> STRIP_STRING
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:371-373](), [evals/benchmarks/math-evaluation-harness/math_eval.py:384-396](), [evals/benchmarks/math-evaluation-harness/math_eval.py:404-409]()

## System Integration

The evaluation systems integrate seamlessly with the broader SPIRAL training infrastructure, providing both online and offline evaluation capabilities:

```mermaid
graph LR
    subgraph "Training Integration"
        SPIRAL_TRAIN["SPIRAL Training<br/>train_spiral.py"]
        EVAL_STEPS["--eval_steps<br/>Evaluation Frequency"]
        EVAL_GAMES["--eval_games<br/>Game Episodes"]
        
        SPIRAL_TRAIN --> EVAL_STEPS
        EVAL_STEPS --> EVAL_GAMES
    end
    
    subgraph "Online Evaluation"
        GAME_EVAL_ONLINE["Game Evaluation<br/>Training Opponents"]
        MATH_EVAL_ONLINE["Math Evaluation<br/>Benchmark Tracking"]
        
        EVAL_GAMES --> GAME_EVAL_ONLINE
        EVAL_GAMES --> MATH_EVAL_ONLINE
    end
    
    subgraph "Offline Evaluation"
        BATCH_GAME["batch_run.sh<br/>Game Evaluation"]
        BATCH_BENCH["batch_run.sh<br/>Benchmark Evaluation"]
        
        GAME_EVAL_ONLINE --> BATCH_GAME
        MATH_EVAL_ONLINE --> BATCH_BENCH
    end
    
    subgraph "Evaluation Outputs"
        WANDB_METRICS["Wandb Metrics<br/>Training Curves"]
        CSV_RESULTS["CSV Results<br/>Structured Data"]
        HTML_REPORTS["HTML Reports<br/>Detailed Analysis"]
        
        BATCH_GAME --> WANDB_METRICS
        BATCH_BENCH --> CSV_RESULTS
        CSV_RESULTS --> HTML_REPORTS
    end
```

**Sources:** [run.sh:58-63](), [evals/game/run.sh:110-124](), [evals/benchmarks/simple-evals/simple_evals.py:120-129]()

---

