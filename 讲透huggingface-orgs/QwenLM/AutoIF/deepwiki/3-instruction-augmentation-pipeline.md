<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/AutoIF · page 3 Instruction Augmentation Pipeline · fetched 2026-11-18 -->

# Instruction Augmentation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Instruction Augmentation Pipeline is the first major component of the AutoIF system, responsible for transforming a small set of seed instructions into a comprehensive collection of high-quality, verified instruction-following data. This pipeline consists of five sequential scripts that implement the core self-play mechanism with execution feedback.

This document covers scripts 1-5 of the AutoIF system, which handle instruction augmentation, verification function generation, cross-validation, back-translation, and consistency filtering. For information about query processing and ShareGPT integration, see [Query Processing Pipeline](#4). For DPO data construction, see [DPO Data Construction](#5).

## Pipeline Overview

The Instruction Augmentation Pipeline implements a sophisticated five-stage process that begins with 36 hand-written seed instructions and produces verified evaluation functions suitable for instruction-following assessment. Each stage builds upon the previous one, creating a robust quality assurance mechanism through execution feedback.

```mermaid
flowchart TD
    subgraph "Input"
        SEED["seed_instruction.txt<br/>(36 seed instructions)"]
    end
    
    subgraph "Stage 1: Instruction Augmentation"
        RFT["1_RFT.py<br/>Response Formatting Template"]
        AUG_OUT["augment_instructions.txt"]
    end
    
    subgraph "Stage 2: Verification Generation" 
        VERIF["2_verification_funcs_cases_generation.py<br/>Generate verification functions"]
        EVAL_OUT["eval_func_rft.jsonl"]
    end
    
    subgraph "Stage 3: Quality Validation"
        CROSS["3_cross_validation.py<br/>Cross-validate pass rates"]
        CROSS_OUT["cross_validation.jsonl"]
    end
    
    subgraph "Stage 4: Back-Translation"
        BACK["4_eval_func_backtranslator.py<br/>Convert funcs to instructions"]
        BACK_OUT["back_trans.jsonl"]
    end
    
    subgraph "Stage 5: Consistency Filtering"
        FILTER["5_eval_func_backtranslator_filter.py<br/>mDeBERTa NLI filtering"]
        FINAL["Filtered verification functions"]
    end
    
    SEED --> RFT
    RFT --> AUG_OUT
    AUG_OUT --> VERIF
    VERIF --> EVAL_OUT
    EVAL_OUT --> CROSS
    CROSS --> CROSS_OUT
    CROSS_OUT --> BACK
    BACK --> BACK_OUT
    BACK_OUT --> FILTER
    FILTER --> FINAL
```

Sources: [README.md:37-82]()

## Script Execution Architecture

The pipeline follows a strict sequential execution pattern where each script depends on the output of the previous stage. The execution feedback mechanism is implemented through programmatic verification functions that provide concrete quality assessment.

```mermaid
flowchart LR
    subgraph "Execution Sequence"
        S1["1_RFT.py"]
        S2["2_verification_funcs_cases_generation.py"]
        S3["3_cross_validation.py"]
        S4["4_eval_func_backtranslator.py"]
        S5["5_eval_func_backtranslator_filter.py"]
    end
    
    subgraph "Data Dependencies"
        D1["seed_instruction.txt"]
        D2["augment_instructions.txt"]
        D3["eval_func_rft.jsonl"]
        D4["cross_validation.jsonl"]
        D5["back_trans.jsonl"]
    end
    
    subgraph "External Models"
        LLM["Supervision Model<br/>(GPT-4, Qwen2-72B)"]
        NLI["mDeBERTa-v3-base-xnli"]
    end
    
    D1 --> S1
    S1 --> D2
    D2 --> S2
    S2 --> D3
    D3 --> S3
    S3 --> D4
    D4 --> S4
    S4 --> D5
    D5 --> S5
    
    LLM --> S1
    LLM --> S2
    LLM --> S4
    NLI --> S5
```

Sources: [README.md:44-81]()

## Data Transformation Flow

The pipeline transforms data through multiple quality enhancement stages, with each stage adding verification capabilities and filtering mechanisms.

| Stage | Input Format | Processing | Output Format | Quality Mechanism |
|-------|--------------|------------|---------------|-------------------|
| 1 | Plain text seed instructions | RFT prompting | Augmented instructions | Supervised model generation |
| 2 | Augmented instructions | Verification function generation | JSONL with eval functions | K functions per sample |
| 3 | Eval functions | Cross-validation execution | Pass rate validation | Execution feedback |
| 4 | Verified functions | Back-translation | Instruction reconstruction | Consistency checking |
| 5 | Back-translated data | NLI filtering | Final verified functions | mDeBERTa consistency scoring |

Sources: [README.md:44-81]()

## Key Processing Components

### RFT (Response Formatting Template) Processing

The `1_RFT.py` script implements the Response Formatting Template mechanism that concatenates seed instructions with structured prompts to generate augmented instruction variants. This process uses a supervision model to perform k-shot generation from the original 36 seed instructions.

### Verification Function Generation

The `2_verification_funcs_cases_generation.py` script creates executable verification functions for each instruction. These functions serve as the core of the execution feedback mechanism, enabling programmatic assessment of instruction-following quality rather than relying on subjective evaluation.

### Cross-Validation Quality Control

The `3_cross_validation.py` script implements a cross-validation mechanism that executes verification functions against responses to ensure high pass rates. This stage filters out low-quality verification functions that may be ambiguous or incorrectly specified.

### Back-Translation Consistency

The `4_eval_func_backtranslator.py` and `5_eval_func_backtranslator_filter.py` scripts implement a back-translation consistency check. Verification functions are converted back to natural language instructions, then filtered using mDeBERTa NLI models to ensure semantic consistency between original and reconstructed instructions.

Sources: [README.md:44-81]()

## Integration with AutoIF System

The Instruction Augmentation Pipeline produces verified evaluation functions that are consumed by the Query Processing Pipeline in scripts 6-9. The quality-assured verification functions enable reliable assessment of instruction-following capabilities throughout the entire AutoIF training process.

```mermaid
flowchart TB
    subgraph "Pipeline 1 Output"
        VERIFIED["Verified Verification Functions<br/>from 5_eval_func_backtranslator_filter.py"]
    end
    
    subgraph "Pipeline 2 Consumption"
        QUERY_VERIF["7_query_vertification.py<br/>Uses verification functions"]
        SCORE_FILTER["8_query_score_filiter.py<br/>Score-based filtering"]
    end
    
    subgraph "Pipeline 3 Consumption"
        DPO_WASH["1_dpo_rft_wash.py<br/>Response verification"]
    end
    
    VERIFIED --> QUERY_VERIF
    VERIFIED --> DPO_WASH
    QUERY_VERIF --> SCORE_FILTER
```

Sources: [README.md:85-153]()

The pipeline establishes the foundation for scalable, reliable instruction-following data generation by creating programmatically verifiable quality metrics that replace subjective human evaluation with concrete execution feedback.

---

