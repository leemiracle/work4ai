<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/AutoIF · page 2 System Architecture · fetched 2026-11-18 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Self-play_with_Execution_Feedback_Improving_Instruction-following_Capabilities_of_Large_Language Models.pdf](Self-play_with_Execution_Feedback_Improving_Instruction-following_Capabilities_of_Large_Language Models.pdf)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the AutoIF system architecture, detailing the core mechanisms for self-play with execution feedback, the multi-stage pipeline design, and integration patterns with training frameworks. This covers the overall system design, data flow, and architectural principles that enable automated instruction-following data generation and verification.

For specific implementation details of individual pipeline stages, see [Instruction Augmentation Pipeline](#3), [Query Processing Pipeline](#4), and [DPO Data Construction](#5). For training configurations and model integration specifics, see [Training Integration](#6).

## Core Architectural Principles

AutoIF implements a novel approach to instruction-following data generation based on three foundational principles:

| Principle | Implementation | Key Benefits |
|-----------|----------------|--------------|
| **Execution Feedback** | Programmatic verification functions that provide concrete pass/fail feedback | Objective quality assessment, scalable validation |
| **Self-Play Data Generation** | Models generate their own training data through iterative refinement | Reduced human annotation dependency, continuous improvement |
| **Multi-Stage Quality Assurance** | Cross-validation, back-translation, and consistency filtering | High-quality data output, reduced noise |

The system operates through three sequential pipelines that transform seed instructions into high-quality training data suitable for both Supervised Fine-Tuning (SFT) and Direct Preference Optimization (DPO).

**Sources:** [README.md:11-21]()

## Self-Play Mechanism with Execution Feedback

### Execution Feedback Loop Architecture

```mermaid
flowchart TD
    A["Instruction Input"] --> B["LLM Response Generation"]
    B --> C["verification_funcs_cases_generation.py"]
    C --> D["Programmatic Verification Function"]
    D --> E["exec() Function Call"]
    E --> F["Pass/Fail Result"]
    F --> G["Quality Score Calculation"]
    G --> H["cross_validation.py"]
    H --> I["Data Filtering Decision"]
    I --> |"Pass"| J["Accept Sample"]
    I --> |"Fail"| K["Reject Sample"]
    J --> L["Training Data Pool"]
    L --> |"Iterative Improvement"| B
```

The execution feedback mechanism transforms subjective instruction-following assessment into objective, programmatically verifiable criteria. Each instruction generates corresponding verification functions that can be executed against model responses to produce binary pass/fail results.

**Sources:** [README.md:55-73](), [README.md:99-108]()

### Verification Function Generation Process

```mermaid
flowchart LR
    A["Seed Instructions<br/>seed_instruction.txt"] --> B["1_RFT.py<br/>Response Formatting Template"]
    B --> C["augment_instructions.txt<br/>Augmented Instructions"]
    C --> D["2_verification_funcs_cases_generation.py<br/>Function Generator"]
    D --> E["eval_func_rft.jsonl<br/>Executable Functions"]
    E --> F["3_cross_validation.py<br/>Quality Validator"]
    F --> G["cross_validation.jsonl<br/>Validated Functions"]
```

The system generates verification functions that encode instruction requirements as executable Python code, enabling automated quality assessment at scale.

**Sources:** [README.md:44-81]()

## Pipeline Architecture

### Three-Stage Pipeline Design

AutoIF implements three sequential pipelines that progressively refine data quality:

```mermaid
flowchart TD
    subgraph P1["Pipeline 1: Instruction Processing"]
        A1["1_RFT.py"] --> A2["2_verification_funcs_cases_generation.py"]
        A2 --> A3["3_cross_validation.py"] 
        A3 --> A4["4_eval_func_backtranslator.py"]
        A4 --> A5["5_eval_func_backtranslator_filter.py"]
    end
    
    subgraph P2["Pipeline 2: Query Processing"]
        B1["6_concat_sharegpt_query.py"] --> B2["7_query_vertification.py"]
        B2 --> B3["8_query_score_filiter.py"]
        B3 --> B4["9_sft_data_construction.py"]
    end
    
    subgraph P3["Pipeline 3: DPO Construction"]
        C1["1_dpo_rft_wash.py"] --> C2["2_dpo_data_query_construct.py"]
    end
    
    A5 --> |"Verification Functions"| B2
    B4 --> |"SFT Data"| SFT["LLaMA-Factory SFT"]
    B3 --> |"Query-Response Pairs"| C1
    C2 --> |"DPO Pairs"| DPO["LLaMA-Factory DPO"]
```

**Sources:** [README.md:37-153]()

### Data Flow and Transformations

The following table details the data transformations across pipeline stages:

| Stage | Input Format | Processing Script | Output Format | Key Transformation |
|-------|-------------|------------------|---------------|-------------------|
| Instruction Augmentation | `seed_instruction.txt` | `1_RFT.py` | `augment_instructions.txt` | 36 seeds → K augmented instructions |
| Verification Generation | `augment_instructions.txt` | `2_verification_funcs_cases_generation.py` | `eval_func_rft.jsonl` | Instructions → executable verification functions |
| Cross Validation | `eval_func_rft.jsonl` | `3_cross_validation.py` | `cross_validation.jsonl` | Function validation and quality scoring |
| Back Translation | `cross_validation.jsonl` | `4_eval_func_backtranslator.py` | `back_trans.jsonl` | Functions → reconstructed instructions |
| Consistency Filtering | `back_trans.jsonl` | `5_eval_func_backtranslator_filter.py` | Filtered functions | NLI-based consistency validation |
| Query Concatenation | ShareGPT dataset | `6_concat_sharegpt_query.py` | Query combinations | Random K-query concatenation |
| Query Verification | Query combinations | `7_query_vertification.py` | Scored responses | Verification function application |
| Score Filtering | Scored responses | `8_query_score_filiter.py` | `query_score_filter.jsonl` | Score > 8 threshold filtering |
| SFT Construction | `query_score_filter.jsonl` | `9_sft_data_construction.py` | `IF_sft_data.json` | LLaMA-Factory SFT format |
| DPO Washing | SFT data | `1_dpo_rft_wash.py` | Response evaluations | Verification function scoring |
| DPO Pair Construction | Response evaluations | `2_dpo_data_query_construct.py` | `dpo_pairs.jsonl` | Positive (Acc≥0.5) / Negative (Acc=0) pairs |

**Sources:** [README.md:44-153]()

## Training Integration Architecture

### LLaMA-Factory Integration Points

```mermaid
flowchart TD
    subgraph AutoIF["AutoIF Data Generation"]
        A["9_sft_data_construction.py"] --> B["IF_sft_data.json"]
        C["2_dpo_data_query_construct.py"] --> D["dpo_pairs.jsonl"]
    end
    
    subgraph LF["LLaMA-Factory v0.6.3"]
        E["SFT Training Module"] 
        F["DPO Training Module"]
        G["train_bash.py"]
    end
    
    subgraph Config["Training Configurations"]
        H["Strong-to-Weak Distillation<br/>GPT-4/Qwen2-72B → Qwen2-7B/Llama3-8B"]
        I["Self-Alignment<br/>Same Model as Supervisor & Base"]
    end
    
    B --> E
    D --> F
    G --> E
    G --> F
    H --> G
    I --> G
```

The system outputs data in LLaMA-Factory compatible formats, enabling seamless integration with existing training infrastructure while supporting both distillation and self-alignment scenarios.

**Sources:** [README.md:156-229]()

### Training Mode Architecture

| Training Mode | Supervision Model | Base Model | DPO Data Source | Key Configuration |
|---------------|------------------|------------|-----------------|-------------------|
| **Strong-to-Weak Distillation** | GPT-4, Qwen2-72B, Llama3-70B | Qwen2-7B, Llama3-8B | SFT model responses | Cross-model knowledge transfer |
| **Self-Alignment** | Same as base model | Qwen2-72B, Llama3-70B | Self-generated responses | Iterative self-improvement |
| **Offline DPO** | Any supervision model | Any base model | Pre-generated SFT data | Static preference pairs |
| **Online DPO** | Any supervision model | Any base model | Real-time base model responses | Dynamic preference generation |

**Sources:** [README.md:129-164]()

## System Dependencies and External Interfaces

### Core Dependency Architecture

```mermaid
graph TD
    subgraph External["External Dependencies"]
        A["Python 3.9"]
        B["PyTorch 2.1.2+cu121"]
        C["Transformers 4.41.2"]
        D["ShareGPT Dataset<br/>anon8231489123/ShareGPT_Vicuna_unfiltered"]
        E["mDeBERTa NLI Model<br/>MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7"]
    end
    
    subgraph AutoIF["AutoIF Core System"]
        F["Pipeline Scripts 1-9"]
        G["DPO Scripts 1-2"]
        H["Verification Function Executor"]
        I["Data Format Converters"]
    end
    
    subgraph Training["Training Framework"]
        J["LLaMA-Factory v0.6.3"]
        K["DeepSpeed Integration"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> G
    F --> I
    G --> I
    I --> J
    J --> K
```

**Sources:** [README.md:25-35](), [README.md:76-77](), [README.md:89-91](), [README.md:158-159]()

### Interface Specifications

The system defines clear interfaces between components:

| Interface | Format | Purpose | Example |
|-----------|--------|---------|---------|
| **Seed Input** | Plain text | Initial instruction set | `seed_instruction.txt` |
| **JSONL Processing** | Line-delimited JSON | Intermediate data exchange | `eval_func_rft.jsonl` |
| **LLaMA-Factory SFT** | JSON array format | Training data input | `IF_sft_data.json` |
| **LLaMA-Factory DPO** | JSON preference pairs | Preference optimization data | `dpo_pairs.jsonl` |
| **Verification Functions** | Executable Python code | Quality assessment | `exec()` compatible functions |

The modular design ensures each pipeline stage operates independently while maintaining data consistency through standardized formats.

**Sources:** [README.md:39-153]()

---

