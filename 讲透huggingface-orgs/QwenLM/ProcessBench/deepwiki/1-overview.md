<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/ProcessBench · page 1 Overview · fetched 2026-11-18 -->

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

