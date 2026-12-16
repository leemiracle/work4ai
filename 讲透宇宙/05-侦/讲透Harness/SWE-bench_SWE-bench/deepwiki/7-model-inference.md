<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-bench/SWE-bench · page 7 Model Inference · fetched 2026-11-13 -->

# Model Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swebench/inference/llamao/distributed_attention.py](swebench/inference/llamao/distributed_attention.py)
- [swebench/inference/llamao/modeling_flash_llama.py](swebench/inference/llamao/modeling_flash_llama.py)
- [swebench/inference/make_datasets/create_instance.py](swebench/inference/make_datasets/create_instance.py)
- [swebench/inference/make_datasets/eval_retrieval.py](swebench/inference/make_datasets/eval_retrieval.py)
- [swebench/inference/make_datasets/tokenize_dataset.py](swebench/inference/make_datasets/tokenize_dataset.py)
- [swebench/inference/make_datasets/utils.py](swebench/inference/make_datasets/utils.py)
- [swebench/inference/run_api.py](swebench/inference/run_api.py)
- [swebench/inference/run_live.py](swebench/inference/run_live.py)
- [swebench/inference/run_llama.py](swebench/inference/run_llama.py)

</details>



## Purpose and Scope

This document describes the model inference system that runs language models on SWE-bench task instances to generate patch predictions. The system supports a variety of inference modes:
*   **Local Llama Inference**: Optimized execution of Llama-based models (e.g., SWE-Llama) using custom Flash Attention.
*   **API-Based Inference**: Integration with OpenAI and Anthropic APIs for proprietary models.
*   **Live Inference**: Running models on real-time GitHub issues using BM25 retrieval for context.

For information about creating the text datasets used for inference, see [Dataset Preparation](#6). For details on evaluating the generated patches, see [Evaluation System](#3).

## Overview

The inference system provides a complete pipeline for generating software engineering patches:

1.  **Model Loading**: Loads local weights with PEFT adapters or initializes API clients.
2.  **Prompt Construction**: Converts task instances (issue text + codebase) into model prompts.
3.  **Context Retrieval**: Uses BM25 to find relevant files for "live" issues.
4.  **Generation**: Runs inference with configurable parameters and intelligent stopping criteria.
5.  **Output Processing**: Extracts and repairs patches from raw model outputs.

## Architecture

The following diagram illustrates the data flow from a task instance to a generated patch across different inference pathways.

```mermaid
graph TD
    subgraph "Input Space (Natural Language & Metadata)"
        ISSUE["GitHub Issue / Problem Statement"]
        REPO["Repository Codebase"]
        INSTANCE["SWEbenchInstance TypedDict"]
    end

    subgraph "Inference Orchestration"
        RL["run_llama.py"]
        RA["run_api.py"]
        RLIVE["run_live.py"]
    end

    subgraph "Model Execution (Code Entity Space)"
        FLASH["modeling_flash_llama.py<br/>LlamaForCausalLM"]
        API["API Clients<br/>OpenAI / Anthropic"]
        DIST["distributed_attention.py<br/>DistributedAttention"]
    end

    subgraph "Post-Processing"
        EXTRACT["extract_diff()"]
        REPAIR["repair_patch()"]
        MIN["extract_minimal_patch()"]
    end

    ISSUE --> INSTANCE
    REPO --> INSTANCE
    INSTANCE --> RL
    INSTANCE --> RA
    INSTANCE --> RLIVE

    RL --> FLASH
    FLASH --> DIST
    RA --> API
    RLIVE --> RA
    
    FLASH --> EXTRACT
    API --> EXTRACT
    EXTRACT --> REPAIR
    REPAIR --> MIN
    MIN --> PATCH["Final .patch File"]
```

**Architecture Diagram: Inference Pathways**

Sources: [swebench/inference/run_llama.py:1-24]() | [swebench/inference/run_api.py:1-29]() | [swebench/inference/run_live.py:1-45]() | [swebench/inference/make_datasets/utils.py:114-138]()

## Subsystems

### Llama Model Execution
The local execution system is optimized for Llama-based models. It features a custom `LlamaForCausalLM` implementation in `modeling_flash_llama.py` that utilizes Flash Attention for long-context performance. It supports loading PEFT adapters and distributing model layers across multiple GPUs using `DEVICE_MAPS`.

For details, see [Llama Model Execution](#7.1).

Sources: [swebench/inference/run_llama.py:105-154]() | [swebench/inference/llamao/modeling_flash_llama.py:1-54]()

### API-Based Inference
The `run_api.py` script handles inference for models like GPT-4 and Claude. It manages token limits via `MODEL_LIMITS`, tracks costs using `MODEL_COST_PER_INPUT`, and implements robust retry logic using the `tenacity` library. This system also powers `run_live.py`, which allows users to point the system at any GitHub issue URL to generate a fix.

For details, see [API-Based Inference](#7.2).

Sources: [swebench/inference/run_api.py:32-83]() | [swebench/inference/run_live.py:161-170]()

### Inference Utilities
A collection of helper modules supports the inference process:
*   **Prompting**: `create_instance.py` defines `PROMPT_FUNCTIONS` (e.g., `prompt_style_2`) to format issues and code into LLM-ready text.
*   **Tokenization**: `tokenize_dataset.py` provides `TOKENIZER_FUNCS` for Llama and OpenAI (cl100k) encodings.
*   **Retrieval**: `bm25_retrieval.py` enables finding the most relevant files in a repository to fit within context windows.
*   **Patch Repair**: `utils.py` contains logic to fix malformed hunk headers and extract minimal diffs.

For details, see [Inference Utilities](#7.3).

Sources: [swebench/inference/make_datasets/create_instance.py:165-190]() | [swebench/inference/make_datasets/tokenize_dataset.py:31-34]() | [swebench/inference/make_datasets/utils.py:65-86]()

## Data Transformation: From Issue to Code

The inference system bridges the gap between a natural language issue and a code patch by transforming the problem through several stages.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P_STMT["problem_statement<br/>(Issue Description)"]
    end

    subgraph "Retrieval & Context"
        BM25["make_index()<br/>search()"]
        FILES["file_contents<br/>(Relevant Code Entities)"]
    end

    subgraph "Prompt Space"
        ST_2["prompt_style_2()"]
        T_INP["text_inputs<br/>(Prompt String)"]
    end

    subgraph "Code Entity Space"
        GEN["model.generate()"]
        DIFF["model_patch<br/>(Unified Diff)"]
    end

    P_STMT --> BM25
    BM25 --> FILES
    FILES --> ST_2
    P_STMT --> ST_2
    ST_2 --> T_INP
    T_INP --> GEN
    GEN --> DIFF
```

**Diagram: Transformation from NL to Code Patch**

Sources: [swebench/inference/run_live.py:69-158]() | [swebench/inference/make_datasets/create_instance.py:127-136]()

## Summary of Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Llama Runner** | `swebench/inference/run_llama.py` | Orchestrates local Llama inference and sharding. |
| **API Runner** | `swebench/inference/run_api.py` | Orchestrates OpenAI/Anthropic inference and cost tracking. |
| **Live Runner** | `swebench/inference/run_live.py` | Handles real-time GitHub issues with retrieval. |
| **Flash Attention** | `swebench/inference/llamao/modeling_flash_llama.py` | Optimized Llama implementation for long context. |
| **Patch Utils** | `swebench/inference/make_datasets/utils.py` | Functions for `extract_diff` and `repair_patch`. |
| **Prompting** | `swebench/inference/make_datasets/create_instance.py` | Logic for building LLM prompts from task data. |

Sources: [swebench/inference/run_llama.py:1-24]() | [swebench/inference/run_api.py:1-29]() | [swebench/inference/run_live.py:1-45]() | [swebench/inference/make_datasets/utils.py:1-21]() | [swebench/inference/make_datasets/create_instance.py:1-18]()

---

