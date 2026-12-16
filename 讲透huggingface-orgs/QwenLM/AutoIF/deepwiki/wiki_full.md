# Page: AutoIF Overview

# AutoIF Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the AutoIF system, its core methodology of using execution feedback for instruction-following improvement, and the overall architecture of the codebase. For detailed implementation of specific pipeline components, see [Instruction Augmentation Pipeline](#3), [Query Processing Pipeline](#4), and [DPO Data Construction](#5). For training configuration details, see [Training Integration](#6).

## What is AutoIF?

AutoIF (**Auto**matic **I**nstruction **F**ollowing) is a scalable and reliable method for automatically generating instruction-following data and verifying its quality using code execution feedback. The system implements the approach described in "Self-play with Execution Feedback: Improving Instruction-following Capabilities of Large Language Models" and represents the first automated solution to move beyond subjective human evaluation for instruction-following quality assessment.

The core innovation lies in generating programmatically executable verification functions that provide concrete, objective feedback on whether a language model's response correctly follows given instructions. This enables automated data synthesis and quality filtering at scale.

**Sources:** [README.md:14-16]()

## Core Innovation: Execution Feedback

AutoIF replaces subjective human judgment with objective code execution for evaluating instruction-following quality. The system generates verification functions that can programmatically test whether a response meets the requirements specified in an instruction. This execution feedback mechanism enables:

- **Objective Quality Assessment**: Binary pass/fail results from code execution rather than subjective scoring
- **Scalable Data Generation**: Automated filtering and refinement of training data
- **Self-Play Capability**: Models can iteratively improve their own training data through execution feedback

The execution feedback loop forms the foundation for all three major pipeline components in the system.

**Sources:** [README.md:16]()

## System Architecture Overview

The AutoIF system consists of three sequential pipelines that transform seed instructions into high-quality training data:

```mermaid
flowchart TD
    subgraph inputs["Input Sources"]
        seed["seed_instruction.txt<br/>(36 seed instructions)"]
        sharegpt["ShareGPT Dataset<br/>(anon8231489123/ShareGPT_Vicuna_unfiltered)"]
    end
    
    subgraph pipeline1["Instruction Augmentation & Verification Pipeline"]
        rft["1_RFT.py"]
        verify["2_verification_funcs_cases_generation.py"]
        cross["3_cross_validation.py"]
        back["4_eval_func_backtranslator.py"]
        filter["5_eval_func_backtranslator_filter.py"]
    end
    
    subgraph pipeline2["Query Processing Pipeline"]
        concat["6_concat_sharegpt_query.py"]
        qverify["7_query_vertification.py"]
        score["8_query_score_filiter.py"]
        sft["9_sft_data_construction.py"]
    end
    
    subgraph pipeline3["DPO Data Construction"]
        wash["1_dpo_rft_wash.py"]
        construct["2_dpo_data_query_construct.py"]
    end
    
    subgraph training["Training Infrastructure"]
        llamafactory["LLaMA-Factory v0.6.3"]
    end
    
    seed --> rft
    rft --> verify --> cross --> back --> filter
    
    sharegpt --> concat
    filter --> |"Verification Functions"| qverify
    concat --> qverify --> score --> sft
    
    score --> |"Query-Response Data"| wash
    wash --> construct
    
    sft --> |"SFT Data"| llamafactory
    construct --> |"DPO Pairs"| llamafactory
```

**Sources:** [README.md:22-152]()

## Pipeline Components

The system implements three distinct processing pipelines, each handling a specific aspect of data generation and quality assurance:

```mermaid
flowchart TD
    subgraph execution["Execution Feedback Core"]
        evalfunc["eval_func_rft.jsonl<br/>(Verification Functions)"]
        feedback["Code Execution Results"]
        quality["Quality Scores & Pass Rates"]
    end
    
    subgraph stage1["Stage 1: Instruction Processing"]
        s1_input["seed_instruction.txt"]
        s1_scripts["Scripts 1-5"]
        s1_output["High-quality verification functions"]
    end
    
    subgraph stage2["Stage 2: Query Processing"] 
        s2_input["ShareGPT queries"]
        s2_scripts["Scripts 6-9"]
        s2_output["IF_sft_data.json"]
    end
    
    subgraph stage3["Stage 3: DPO Construction"]
        s3_input["Query-response pairs"]
        s3_scripts["DPO Scripts 1-2"]
        s3_output["dpo_pairs.jsonl"]
    end
    
    s1_input --> s1_scripts
    s1_scripts --> evalfunc
    evalfunc --> execution
    
    s2_input --> s2_scripts
    execution --> s2_scripts
    s2_scripts --> s2_output
    
    s2_output --> s3_scripts
    execution --> s3_scripts
    s3_scripts --> s3_output
    
    s1_scripts --> s1_output
    execution --> feedback
    feedback --> quality
```

### Pipeline 1: Instruction Augmentation & Verification
Transforms 36 seed instructions into thousands of high-quality verification functions through RFT (Response Formatting Template) augmentation, verification function generation, cross-validation, back-translation, and consistency filtering.

### Pipeline 2: Query Processing  
Integrates ShareGPT queries with generated instructions, applies verification functions to assess instruction-following quality, and constructs final SFT training data in LLaMA-Factory format.

### Pipeline 3: DPO Data Construction
Uses verification functions to evaluate responses and construct positive/negative sample pairs for Direct Preference Optimization training.

**Sources:** [README.md:37-152]()

## Training Scenarios

AutoIF supports two distinct training paradigms that leverage the generated data differently:

| Scenario | Supervision Model | Base Model | Description |
|----------|------------------|------------|-------------|
| **Strong-to-Weak Distillation** | GPT-4, Qwen2-72B, Llama3-70B | Qwen2-7B, Llama3-8B | Powerful models supervise smaller models |
| **Self-Alignment** | Same as base model | Qwen2-72B, Llama3-70B | Models improve themselves |

The system also supports two DPO training modes:
- **Offline DPO**: Uses responses from SFT data generated by supervision model
- **Online DPO**: Uses responses generated by base model during training iterations

Training integration occurs through LLaMA-Factory v0.6.3, with data formatted specifically for SFT and DPO training stages.

**Sources:** [README.md:129-164](), [README.md:156-229]()

## Key System Outputs

The AutoIF pipeline produces several critical data artifacts:

```mermaid
flowchart LR
    subgraph inputs["Inputs"]
        seed_in["36 seed instructions"]
        sharegpt_in["ShareGPT dataset"]
    end
    
    subgraph intermediates["Intermediate Outputs"]
        augment["augment_instructions.txt"]
        evalfunc["eval_func_rft.jsonl"]
        crossval["cross_validation.jsonl"]
        backtrans["back_trans.jsonl"]
        filtered["query_score_filter.jsonl"]
    end
    
    subgraph final["Final Training Data"]
        sftdata["IF_sft_data.json<br/>(LLaMA-Factory SFT format)"]
        dpodata["dpo_pairs.jsonl<br/>(LLaMA-Factory DPO format)"]
    end
    
    subgraph models["Trained Models"]
        finetuned["Fine-tuned instruction-following models"]
    end
    
    seed_in --> augment
    augment --> evalfunc
    evalfunc --> crossval
    crossval --> backtrans
    sharegpt_in --> filtered
    backtrans --> filtered
    
    filtered --> sftdata
    filtered --> dpodata
    
    sftdata --> finetuned
    dpodata --> finetuned
```

The system transforms a small set of seed instructions into comprehensive training datasets suitable for both supervised fine-tuning and preference optimization, ultimately producing models with enhanced instruction-following capabilities.

**Sources:** [README.md:52-153]()

---

# Page: System Architecture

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

# Page: Instruction Augmentation Pipeline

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

# Page: Instruction Generation (RFT)

# Instruction Generation (RFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/1_RFT.py](code/1_RFT.py)

</details>



## Purpose and Scope

This document covers the Response Formatting Template (RFT) process for augmenting seed instructions in the AutoIF system. The RFT process is the first step in the instruction augmentation pipeline, taking a small set of manually crafted seed instructions and expanding them into a larger, diverse set of format-focused instructions.

For information about verification function generation from these augmented instructions, see [Verification Function Generation](#3.2). For details about the overall instruction augmentation pipeline, see [Instruction Augmentation Pipeline](#3).

## RFT Overview

The RFT (Response Formatting Template) process serves as the foundation for AutoIF's instruction augmentation pipeline. It transforms a small set of 36 hand-written seed instructions into a larger corpus of format-focused instructions that can be programmatically verified.

### RFT Process Flow

```mermaid
flowchart TD
    A["seed_instruction.txt"] --> B["1_RFT.py"]
    B --> C["augment_instruction_prompt"]
    C --> D["Supervision Model<br/>(GPT-4, Qwen2-72B)"]
    D --> E["augment_instructions.txt"]
    
    F["36 Seed Instructions"] --> G["RFT Prompt Template"]
    G --> H["K-times Augmentation"]
    H --> I["Expanded Instruction Set"]
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style D fill:#e1f5fe
```

**RFT Process Data Flow**

Sources: [README.md:44-58](), [code/1_RFT.py:27-61]()

## Seed Instructions

The RFT process begins with a curated set of 36 manually written seed instructions that focus on response formatting requirements rather than content style. These instructions are stored in `seed_instruction.txt` and serve as examples for the augmentation process.

### Seed Instruction Characteristics

The seed instructions are specifically designed to be:
- **Format-focused**: About the structure and format of responses, not writing style
- **Programmatically verifiable**: Can be evaluated using Python functions
- **Concrete and measurable**: Clear success/failure criteria

### Code Implementation

The seed instructions are loaded in the RFT script:

```python
seed_instructions = [each.strip() for each in open("./sample_data/seed_instruction.txt").readlines()]
```

Sources: [code/1_RFT.py:27](), [README.md:39-41]()

## RFT Prompt Template

The core of the RFT process is the `augment_instruction_prompt` template, which guides the supervision model in generating new instructions that follow the same principles as the seed instructions.

### Prompt Structure

```mermaid
flowchart TD
    A["augment_instruction_prompt"] --> B["Generation Requirements"]
    A --> C["Seed Examples"]
    A --> D["Negative Examples"]
    A --> E["Output Format"]
    
    B --> B1["50 different instructions"]
    B --> B2["Format-focused requirements"]
    B --> B3["Python function evaluatable"]
    
    D --> D1["No writing style instructions"]
    D --> D2["No metaphor requirements"]
    D --> D3["No translation tasks"]
    D --> D4["No character roleplay"]
    
    E --> E1["One instruction per line"]
    E --> E2["Start with '- '"]
```

**RFT Prompt Template Structure**

### Template Components

| Component | Purpose | Example |
|-----------|---------|---------|
| **Requirements** | Define what types of instructions to generate | "Instructions are about the format but not style of a response" |
| **Seed Examples** | Provide positive examples | Content from `seed_instructions` |
| **Negative Examples** | Specify what NOT to generate | "Do not generate instructions about writing style, using metaphor, or translation" |
| **Output Format** | Specify response structure | "Please generate one instruction per line in your response and start each line with '- '" |

Sources: [code/1_RFT.py:29-41]()

## Implementation Details

### Core RFT Script Structure

```mermaid
flowchart TD
    A["1_RFT.py"] --> B["Dependencies"]
    A --> C["Seed Loading"]
    A --> D["Prompt Construction"]
    A --> E["Output Generation"]
    
    B --> B1["jsonlines, json"]
    B --> B2["random, re, os"]
    B --> B3["nltk, numpy"]
    B --> B4["tenacity (retry logic)"]
    B --> B5["concurrent.futures"]
    
    C --> C1["seed_instruction.txt"]
    C --> C2["Strip whitespace"]
    C --> C3["List comprehension"]
    
    D --> D1["augment_instruction_prompt"]
    D --> D2["Template formatting"]
    D --> D3["Seed insertion"]
```

**1_RFT.py Script Architecture**

### Key Dependencies

The RFT script imports several key modules for robust execution:

- **Core Libraries**: `jsonlines`, `json`, `random`, `re`, `os` for data handling
- **Scientific Computing**: `nltk`, `numpy` for text processing
- **Reliability**: `tenacity` for retry logic with exponential backoff
- **Concurrency**: `concurrent.futures` for parallel processing
- **Monitoring**: `tqdm` for progress tracking

### Prompt Template Construction

The augmentation prompt is constructed by formatting the template with seed instructions:

```python
augment_instructions = augment_instruction_prompt.format(seed_instructions='\n'.join(seed_instructions))
```

Sources: [code/1_RFT.py:1-21](), [code/1_RFT.py:44]()

## Generation Requirements

### Positive Requirements

The RFT prompt specifies that generated instructions must:

1. **Focus on format, not style**: Instructions should specify structural requirements
2. **Be programmatically evaluatable**: Success/failure can be determined by Python functions  
3. **Generate 50 different instructions**: Expand the instruction set significantly
4. **Follow consistent format**: Each instruction starts with "- " on a new line

### Negative Constraints

The prompt explicitly excludes certain types of instructions:

| Excluded Category | Examples |
|-------------------|----------|
| **Historical References** | "Incorporate a famous historical quote seamlessly into your answer" |
| **Language Translation** | "Translate your answer into Pig Latin" |
| **Content Restrictions** | "Use only words that are also a type of food" |
| **Literary Devices** | "Respond with a metaphor in every sentence" |
| **Character Roleplay** | "Write the response as if you are a character from a Shakespearean play" |

Sources: [code/1_RFT.py:29-41]()

## Execution Process

### Manual Supervision Model Interaction

The RFT process requires manual interaction with supervision models. The script generates the prompt but does not automatically call external APIs:

```mermaid
flowchart LR
    A["1_RFT.py"] --> B["Generate Prompt"]
    B --> C["Manual Copy to Model"]
    C --> D["Supervision Model<br/>(GPT-4/Qwen2-72B)"]
    D --> E["K-times Execution"]
    E --> F["Manual Save to File"]
    F --> G["augment_instructions.txt"]
    
    style C fill:#fff3e0
    style F fill:#fff3e0
```

**Manual RFT Execution Flow**

### K-times Augmentation

The process is designed to be repeated K times with the supervision model to generate sufficient diversity:

1. **Multiple Iterations**: Run the same prompt K times to get varied outputs
2. **Supervision Models**: Use powerful models like GPT-4, Qwen2-72B, or Llama3-70B
3. **Output Aggregation**: Combine results into `augment_instructions.txt`

Sources: [README.md:52](), [code/1_RFT.py:50-58]()

## Output Format and Next Steps

### Expected Output Structure

The RFT process should produce an `augment_instructions.txt` file with the same format as the original seed instructions:

- One instruction per line
- No special formatting or prefixes in the final file
- Focus on format-verifiable requirements

### Pipeline Integration

The output from RFT feeds directly into the next stage of the instruction augmentation pipeline:

```mermaid
flowchart LR
    A["augment_instructions.txt"] --> B["2_verification_funcs_cases_generation.py"]
    B --> C["eval_func_rft.jsonl"]
    C --> D["Cross-validation Process"]
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
```

**RFT Output Integration**

The augmented instructions become the input for verification function generation, where each instruction will have corresponding executable verification functions and test cases created.

Sources: [README.md:55-64](), [code/1_RFT.py:50-58]()

---

# Page: Verification Function Generation

# Verification Function Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/2_verification_funcs_cases_generation.py](code/2_verification_funcs_cases_generation.py)

</details>



This document covers the verification function generation component of the AutoIF system, which transforms natural language instructions into executable Python verification functions. This process enables the system to provide concrete execution feedback on instruction-following quality, moving beyond subjective evaluation methods.

For information about the preceding instruction generation step, see [Instruction Generation (RFT)](#3.1). For details about the subsequent quality validation process, see [Cross-Validation](#3.3).

## Purpose and Process Overview

The verification function generation step converts both seed instructions and augmented instructions into executable Python functions that can programmatically verify whether a given response follows the original instruction. This transformation is fundamental to AutoIF's execution feedback mechanism.

## Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Input Sources"
        A["seed_instruction.txt"]
        B["augment_instructions.txt"]
    end
    
    subgraph "Processing"
        C["2_verification_funcs_cases_generation.py"]
        D["prompt_template"]
        E["Supervision Model"]
    end
    
    subgraph "Output"
        F["eval_func_rft.jsonl"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    
    style C fill:#e1f5fe
    style F fill:#c8e6c9
```

**Data Flow from Natural Language to Code**

Sources: [code/2_verification_funcs_cases_generation.py:24-46](), [README.md:55-63]()

## Input Data Sources

The verification function generation process takes two primary input sources:

| Input File | Description | Source |
|------------|-------------|---------|
| `seed_instruction.txt` | Hand-written seed instructions (36 total) | Initial human-authored instructions |
| `augment_instructions.txt` | RFT-generated augmented instructions | Output from previous pipeline step |

The system combines these instruction sets to create a comprehensive corpus for verification function generation.

```mermaid
flowchart LR
    A["seed_instructions"] --> C["Combined Instruction Set"]
    B["augment_instructions_processed"] --> C
    C --> D["prompt_template.format()"]
    D --> E["Supervision Model Input"]
```

**Input Data Combination Process**

Sources: [code/2_verification_funcs_cases_generation.py:24-25](), [code/2_verification_funcs_cases_generation.py:36-41]()

## Prompt Template and Generation Process

The core of the verification function generation relies on a carefully crafted prompt template that instructs the supervision model to create executable Python functions.

### Prompt Template Structure

The `prompt_template` defines the exact format and requirements for generating verification functions:

```mermaid
graph TD
    A["prompt_template"] --> B["Expert Role Definition"]
    A --> C["Instruction Context"]
    A --> D["Function Requirements"]
    A --> E["Output Format Specification"]
    
    B --> F["Python evaluation function expert"]
    C --> G["Specific instruction to evaluate"]
    D --> H["evaluate() function returning True/False"]
    E --> I["JSON with 'func' and 'cases' keys"]
```

**Prompt Template Components**

The template includes:
- **Expert Role**: Establishes the model as a Python evaluation function expert
- **Task Definition**: Writing functions to evaluate instruction-following
- **Function Specification**: Function named `evaluate` that takes `response` parameter
- **Return Logic**: Boolean return (True for compliance, False for non-compliance)
- **Output Format**: JSON structure with function code and test cases

Sources: [code/2_verification_funcs_cases_generation.py:28-32]()

### Output JSON Structure

The expected output format bridges natural language instructions to executable code:

| JSON Key | Type | Description |
|----------|------|-------------|
| `func` | string | Python function code as JSON string with `\\n` line separators |
| `cases` | array | List of three test cases with input/output pairs |
| `cases[].input` | string | Test input string |
| `cases[].output` | string | Expected boolean output ("true" or "false") |

## Implementation Details

### Script Functionality

The `2_verification_funcs_cases_generation.py` script implements the core generation logic:

```mermaid
flowchart TD
    A["Load Instructions"] --> B["Create Prompts"]
    B --> C["Format Output Structure"]
    C --> D["Write to JSONL"]
    D --> E["Manual Supervision Step"]
    
    A1["seed_instructions"] --> A
    A2["augment_instructions_processed"] --> A
    
    B1["prompt_template.format()"] --> B
    
    C1["prompt + instruction dict"] --> C
    
    D1["eval_func_rft.jsonl"] --> D
    
    E1["Generate K verification functions"] --> E
```

**Script Processing Flow**

The script performs these operations:

1. **Load Input Data**: Reads both seed and augmented instruction files
2. **Generate Prompts**: Applies the prompt template to each instruction
3. **Create Output Objects**: Structures data with prompt and instruction pairs
4. **Write JSONL Output**: Saves formatted prompts for supervision model processing

Sources: [code/2_verification_funcs_cases_generation.py:24-46]()

### Manual Supervision Requirement

The script generates the prompts but requires manual intervention for the actual function generation:

```mermaid
graph LR
    A["eval_func_rft.jsonl"] --> B["Supervision Model"]
    B --> C["K verification functions per sample"]
    C --> D["Quality validated functions"]
    
    style B fill:#fff3e0
```

**Supervision Model Integration**

The system expects users to:
- Process the generated prompts with a supervision model (GPT-4, Qwen2-72B, etc.)
- Generate K verification functions for each instruction sample
- Save results back to the `eval_func_rft.jsonl` file

Sources: [code/2_verification_funcs_cases_generation.py:49-54](), [README.md:62-63]()

## Code-to-Natural Language Bridge

The verification function generation represents a critical transformation in the AutoIF pipeline:

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        A["Natural Language Instruction"]
        B["'Write a Python function that calculates factorial'"]
    end
    
    subgraph "Code Entity Space"
        C["evaluate(response) Function"]
        D["Python Code Verification"]
        E["Boolean Return Value"]
    end
    
    subgraph "Test Case Space"
        F["Input Test Cases"]
        G["Expected Outputs"]
        H["True/False Validation"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
    F --> G
    G --> H
    
    style A fill:#e1f5fe
    style C fill:#fff3e0
    style F fill:#fce4ec
```

**Transformation from Natural Language to Executable Code**

This transformation enables:
- **Objective Evaluation**: Moving from subjective human judgment to executable verification
- **Scalable Validation**: Automated testing of response quality at scale
- **Execution Feedback**: Concrete pass/fail results for model training

Sources: [README.md:16](), [code/2_verification_funcs_cases_generation.py:28-32]()

## Output and Next Steps

The verification function generation produces `eval_func_rft.jsonl`, which serves as input for the cross-validation process. This file contains the generated verification functions that will be used throughout the remaining pipeline steps to evaluate instruction-following quality.

The generated verification functions enable the AutoIF system to provide concrete execution feedback, distinguishing it from methods that rely on subjective evaluation metrics.

Sources: [code/2_verification_funcs_cases_generation.py:44-46](), [README.md:62-63]()

---

# Page: Cross-Validation

# Cross-Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/3_cross_validation.py](code/3_cross_validation.py)

</details>



## Purpose and Scope

The cross-validation step ensures high-quality verification functions and test cases by testing their consistency and accuracy across multiple function implementations. This process filters out unreliable verification functions and validates test cases through execution feedback, maintaining only those that demonstrate robust performance across different implementations.

For information about verification function generation, see [Verification Function Generation](#3.2). For details about the subsequent back-translation process, see [Back-Translation](#3.4).

## Cross-Validation Overview

The cross-validation process validates verification functions generated in the previous step by testing their consistency and reliability. The system executes each verification function against all available test cases and computes accuracy scores to identify high-quality implementations.

**Cross-Validation Workflow**
```mermaid
flowchart TD
    A["eval_func_rft.jsonl"] --> B["Function Preprocessing"]
    B --> C["Package Filtering"]
    C --> D["Execution Validation"]
    D --> E["Test Case Cross-Validation"]
    E --> F["Function Scoring"]
    F --> G["Quality Filtering"]
    G --> H["cross_validation.jsonl"]
    
    B --> B1["Extract JSON from responses"]
    B --> B2["Parse function definitions"]
    
    C --> C1["Remove import statements"]
    C --> C2["Filter download/requests"]
    
    D --> D1["exec() function validation"]
    D --> D2["Syntax error detection"]
    
    E --> E1["Test each function against all cases"]
    E --> E2["Timeout protection (5s)"]
    
    F --> F1["Calculate accuracy scores"]
    F --> F2["np.mean() aggregation"]
    
    G --> G1["Filter functions >= 0.8 accuracy"]
    G --> G2["Minimum 3 functions, 10 cases"]
```

Sources: [code/3_cross_validation.py:76-183](), [README.md:66-72]()

## Implementation Details

### Function Preprocessing and Validation

The cross-validation process begins by preprocessing verification functions extracted from the previous step's output. The system performs several validation checks to ensure function quality and security.

**Function Validation Process**
```mermaid
flowchart TD
    A["GPT Response"] --> B["regex_extract"]
    B --> C["json.loads()"]
    C --> D["func_extraction"]
    D --> E["security_filter"]
    E --> F["exec_validation"]
    F --> G["evaluate_function_check"]
    
    B --> B1["r'```json(.*?)```'"]
    C --> C1["JSON parsing validation"]
    D --> D1["res_dict['func']"]
    E --> E1["Filter import/download/requests"]
    F --> F1["exec(func) execution test"]
    G --> G1["Check 'evaluate' in local_vars"]
    
    subgraph "Rejection Criteria"
        R1["IndexError: No JSON block"]
        R2["JSONDecodeError: Invalid JSON"]
        R3["Exception: exec() failure"]
        R4["Missing evaluate function"]
    end
```

The preprocessing stage implements several security and quality filters:

- **JSON Extraction**: Uses regex pattern `r'```json(.*?)```'` to extract JSON blocks from GPT responses
- **Security Filtering**: Removes lines containing `import`, `download`, or `requests` keywords to prevent external dependencies
- **Execution Validation**: Tests each function with `exec()` to ensure syntactic correctness
- **Function Interface Validation**: Verifies that each function defines an `evaluate` function

Sources: [code/3_cross_validation.py:44-70](), [code/3_cross_validation.py:86-104]()

### Cross-Validation Algorithm

The core cross-validation algorithm tests each verification function against all available test cases to compute reliability scores. This process identifies functions that consistently produce correct results across diverse inputs.

**Cross-Validation Execution Flow**
```mermaid
flowchart TD
    A["eval_funcs"] --> B["test_cases"]
    B --> C["cross_validation_loop"]
    C --> D["function_execution"]
    D --> E["timeout_protection"]
    E --> F["result_comparison"]
    F --> G["accuracy_calculation"]
    G --> H["quality_filtering"]
    
    subgraph "Execution Details"
        D1["exec(func, globals(), local_vars)"]
        D2["eval_func = local_vars['evaluate']"]
        D3["res = eval_func(input)"]
    end
    
    subgraph "Safety Mechanisms"
        E1["signal.SIGALRM timeout"]
        E2["5 second execution limit"]
        E3["Exception handling"]
    end
    
    subgraph "Scoring"
        G1["np.mean(accuracy_list)"]
        G2["Filter >= 0.8 threshold"]
    end
    
    D --> D1
    D1 --> D2
    D2 --> D3
    E --> E1
    E1 --> E2
    E2 --> E3
    G --> G1
    G1 --> G2
```

The algorithm implements the following key components:

- **Timeout Protection**: Uses `signal.SIGALRM` with 5-second limits to prevent infinite loops
- **Isolated Execution**: Executes functions in separate local variable scopes using `exec(func, globals(), local_vars)`
- **Accuracy Calculation**: Computes `np.mean(acc)` across all test cases for each function
- **Quality Threshold**: Filters functions achieving ≥ 0.8 accuracy on test cases

Sources: [code/3_cross_validation.py:116-144](), [code/3_cross_validation.py:146-176]()

## Quality Assurance Mechanisms

### Multi-Function Consensus

The cross-validation process requires consensus among multiple verification function implementations to ensure robustness. Test cases must pass validation by at least one function to be considered reliable.

**Consensus Validation Logic**
```mermaid
flowchart TD
    A["test_case"] --> B["function_pool"]
    B --> C["consensus_check"]
    C --> D["flag_determination"]
    D --> E["filtered_test_cases"]
    
    subgraph "Consensus Algorithm"
        C1["for func in eval_funcs"]
        C2["res = eval_func(input)"]
        C3["if res == expected_output"]
        C4["flag = True"]
    end
    
    subgraph "Filtering Criteria"
        F1["At least 1 function agreement"]
        F2["Successful execution required"]
        F3["Output matches expected"]
    end
    
    C --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    D --> F1
    F1 --> F2
    F2 --> F3
```

### Minimum Threshold Requirements

The system enforces minimum thresholds to ensure statistical significance and reliability of the validation process:

| Requirement | Threshold | Purpose |
|-------------|-----------|---------|
| Minimum Functions | 3 | Ensure multiple implementations for consensus |
| Minimum Test Cases | 10 | Provide sufficient validation samples |
| Function Accuracy | 0.8 | Filter high-quality implementations only |
| Execution Timeout | 5 seconds | Prevent infinite loops and resource exhaustion |

Sources: [code/3_cross_validation.py:113-114](), [code/3_cross_validation.py:174-176]()

## Data Flow and Output Format

### Input Processing

The cross-validation step processes output from the verification function generation stage, reading from `eval_func_rft.jsonl` which contains instruction-function pairs with multiple implementations per instruction.

**Input Data Structure**
```mermaid
flowchart LR
    A["eval_func_rft.jsonl"] --> B["instruction_entry"]
    B --> C["gpt-answer_array"]
    C --> D["function_implementations"]
    D --> E["test_cases"]
    
    subgraph "Data Fields"
        F["instruction: string"]
        G["gpt-answer: array"]
        H["func: code_string"]
        I["cases: input_output_pairs"]
    end
    
    B --> F
    C --> G
    D --> H
    E --> I
```

### Output Generation

The cross-validation process generates `cross_validation.jsonl` containing validated instruction-function pairs with quality scores and filtered test cases.

**Output Data Structure**
```json
{
  "instruction": "original instruction text",
  "eval_func": [
    ["function_code_1", 0.85],
    ["function_code_2", 0.92]
  ],
  "cases": [
    ["input_1", "expected_output_1"],
    ["input_2", "expected_output_2"]
  ]
}
```

The output format includes:
- **instruction**: Original instruction text from seed data
- **eval_func**: Array of tuples containing function code and accuracy scores
- **cases**: Validated test cases that passed consensus validation

Sources: [code/3_cross_validation.py:33-36](), [code/3_cross_validation.py:178-189]()

## Integration with Pipeline

The cross-validation step serves as a critical quality gate in the instruction augmentation pipeline, ensuring that only reliable verification functions proceed to the back-translation stage.

**Pipeline Integration**
```mermaid
flowchart LR
    A["2_verification_funcs_cases_generation.py"] --> B["eval_func_rft.jsonl"]
    B --> C["3_cross_validation.py"]
    C --> D["cross_validation.jsonl"]
    D --> E["4_eval_func_backtranslator.py"]
    
    subgraph "Quality Metrics"
        F["Multiple implementations → Consensus"]
        G["Execution testing → Reliability"]
        H["Accuracy scoring → Performance"]
        I["Threshold filtering → Quality"]
    end
    
    C --> F
    F --> G
    G --> H
    H --> I
```

This quality assurance ensures that downstream processes in the pipeline receive only high-quality, executable verification functions that demonstrate consistent behavior across multiple implementations and test cases.

Sources: [README.md:55-72](), [code/3_cross_validation.py:187-189]()

---

# Page: Back-Translation

# Back-Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/4_eval_func_backtranslator.py](code/4_eval_func_backtranslator.py)

</details>



This document covers the back-translation process in the AutoIF system, which converts verification functions back to natural language instructions. This process serves as a quality assurance mechanism to ensure that generated verification functions accurately capture the semantic intent of their corresponding instructions. For information about generating verification functions, see [Verification Function Generation](#3.2). For details about the subsequent consistency filtering process, see [Consistency Filtering](#3.5).

## Purpose and Process Overview

The back-translation step takes the cross-validated verification functions from the previous pipeline stage and converts them back to natural language instructions using a supervision model. This reverse transformation allows the system to verify that the programmatic verification functions maintain semantic consistency with their original instruction counterparts.

```mermaid
flowchart TD
    A[cross_validation.jsonl] --> B["4_eval_func_backtranslator.py"]
    B --> C["Supervision Model"]
    C --> D["Back-translated Instructions"]
    D --> E[back_trans.jsonl]
    
    subgraph "Back-Translation Process"
        F["Select Top 3 Eval Functions"] --> G["Create Few-Shot Prompt"]
        G --> H["LLM Back-Translation"]
        H --> I["JSON Parsing & Validation"]
        I --> J["Add to Output"]
    end
    
    B --> F
    J --> E
```

**Back-Translation Pipeline Flow**

Sources: [README.md:74-81](), [code/4_eval_func_backtranslator.py:35-75]()

## Implementation Details

The back-translation process is implemented in `4_eval_func_backtranslator.py` and operates on the output from the cross-validation stage.

### Input Processing

The script reads from `cross_validation.jsonl` and selects the top 3 verification functions for each sample:

```mermaid
flowchart LR
    A["cross_validation.jsonl"] --> B["Read Line by Line"]
    B --> C["Extract eval_func[:3]"]
    C --> D["Create Back-Translation Prompt"]
    
    subgraph "Function Selection"
        E["eval_func"] --> F["Take First 3 Functions"]
        F --> G["Quality-Ranked Functions"]
    end
    
    C --> E
```

**Function Selection and Prompt Creation**

Sources: [code/4_eval_func_backtranslator.py:35-45]()

### Few-Shot Prompting Strategy

The system uses a few-shot prompting approach with a detailed example to guide the supervision model in converting Python evaluation functions to natural language instructions:

| Component | Description |
|-----------|-------------|
| **Example Functions** | Three variations of the same evaluation logic |
| **Example Instructions** | Corresponding natural language descriptions |
| **Target Functions** | The 3 selected verification functions to translate |
| **Expected Output** | List of back-translated instructions |

The prompt template includes a concrete example showing how evaluation functions like `'e' not in response.lower()` translate to instructions like "Answer without using any words that contain the letter 'E'".

Sources: [code/4_eval_func_backtranslator.py:45]()

### Error Handling and Filtering

The implementation includes robust error handling for JSON parsing failures:

```mermaid
flowchart TD
    A["Supervision Model Response"] --> B["JSON Parsing Attempt"]
    B --> C{"Parsing Successful?"}
    C -->|Yes| D["Add back_instruction Field"]
    C -->|No| E["Increment filter_count"]
    E --> F["Skip Sample"]
    D --> G["Add to filter_results"]
    
    subgraph "Quality Control"
        H["Track Total Count"] 
        I["Track Filter Count"]
        J["Output Statistics"]
    end
    
    G --> H
    F --> I
    H --> J
    I --> J
```

**Error Handling and Quality Control Flow**

Sources: [code/4_eval_func_backtranslator.py:54-66]()

## Data Transformation

The back-translation process transforms data from the code entity space back to natural language space:

| Input Format | Output Format |
|--------------|---------------|
| Python `eval_func` list | `back_instruction` string list |
| Programmatic verification logic | Natural language instructions |
| Cross-validated functions | Human-readable descriptions |

### Input Structure
- **Source**: `cross_validation.jsonl`
- **Key Field**: `eval_func` (list of verification functions)
- **Selection**: First 3 functions per sample

### Output Structure
- **Destination**: `back_trans.jsonl`
- **Added Field**: `back_instruction` (list of translated instructions)
- **Format**: JSONL with enhanced sample data

Sources: [code/4_eval_func_backtranslator.py:61](), [code/4_eval_func_backtranslator.py:71-73]()

## Pipeline Integration

The back-translation step integrates into the broader instruction augmentation pipeline:

```mermaid
flowchart LR
    A["3_cross_validation.py"] --> B["cross_validation.jsonl"]
    B --> C["4_eval_func_backtranslator.py"]
    C --> D["back_trans.jsonl"]
    D --> E["5_eval_func_backtranslator_filter.py"]
    
    subgraph "Quality Assurance Chain"
        F["Verification Functions"] --> G["Back-Translation"]
        G --> H["Consistency Check"]
    end
    
    C --> F
    E --> H
```

**Pipeline Position and Data Flow**

The back-translation serves as an intermediate quality check before the final consistency filtering using NLI models. This multi-stage validation ensures that only high-quality verification functions proceed to the query processing pipeline.

Sources: [README.md:74-81](), [code/4_eval_func_backtranslator.py:75]()

## Performance Monitoring

The script tracks processing statistics to monitor the quality of back-translation results:

- **Total Count**: Number of samples processed
- **Filter Count**: Number of samples discarded due to parsing errors
- **Success Rate**: Implicit metric for supervision model performance

These statistics help identify potential issues with the supervision model's ability to generate properly formatted JSON responses.

Sources: [code/4_eval_func_backtranslator.py:32-33](), [code/4_eval_func_backtranslator.py:69]()

---

# Page: Consistency Filtering

# Consistency Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/5_eval_func_backtranslator_filter.py](code/5_eval_func_backtranslator_filter.py)

</details>



## Purpose and Scope

Consistency Filtering is the final step in the Instruction Augmentation Pipeline, designed to ensure quality by validating semantic consistency between original instructions and their back-translated counterparts. This process uses Natural Language Inference (NLI) models to filter out samples where back-translation results contradict the original instruction, maintaining high data quality for downstream training.

For information about the back-translation process that precedes this step, see [Back-Translation](#3.4). For the overall instruction augmentation workflow, see [Instruction Augmentation Pipeline](#3).

## Process Overview

The consistency filtering process validates the semantic relationship between original instructions and back-translated instructions generated in the previous pipeline step. Using an NLI model, the system identifies and removes samples where contradictions exist, ensuring only semantically consistent instruction-verification function pairs proceed to the query processing pipeline.

### Consistency Filtering Workflow

```mermaid
flowchart TD
    A["back_trans.jsonl"] --> B["5_eval_func_backtranslator_filter.py"]
    B --> C["Load mDeBERTa NLI Model"]
    C --> D["Extract Original & Back-translated Instructions"]
    D --> E["NLI Classification"]
    E --> F{"Check for Contradictions"}
    F -->|Contains "contradiction"| G["Filter Out Sample"]
    F -->|No contradictions| H["Keep Sample"]
    G --> I["Increment filter_count"]
    H --> J["Add to filter_results"]
    I --> K["Continue Processing"]
    J --> K
    K --> L["back_trans_fliter.jsonl"]
```

Sources: [code/5_eval_func_backtranslator_filter.py:32-78](), [README.md:74-81]()

## Technical Implementation

### NLI Model Integration

The consistency filtering implementation uses the mDeBERTa-v3-base-xnli-multilingual-nli-2mil7 model for natural language inference. This model classifies the relationship between instruction pairs into three categories: entailment, neutral, or contradiction.

```mermaid
flowchart LR
    A["Original Instruction"] --> C["mDeBERTa Tokenizer"]
    B["Back-translated Instruction"] --> C
    C --> D["mDeBERTa Model"]
    D --> E["Softmax Classification"]
    E --> F["NLI Scores"]
    F --> G{"Max Label"}
    G --> H["entailment"]
    G --> I["neutral"] 
    G --> J["contradiction"]
```

The model loading and inference process follows this pattern:

**Model Initialization:**
- Model: `mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`
- Device: CUDA if available, specifically `cuda:0`
- Tokenizer: AutoTokenizer for sequence classification

**Inference Process:**
- Premise: Original instruction
- Hypothesis: Back-translated instruction  
- Output: Probability distribution over three labels
- Prediction: Label with highest confidence score

Sources: [code/5_eval_func_backtranslator_filter.py:40-57]()

### Data Processing Logic

The filtering algorithm processes each sample from the back-translation output, evaluating up to three back-translated instructions per original instruction.

#### Processing Pipeline

```mermaid
flowchart TD
    A["Read back_trans.jsonl"] --> B["Extract Sample Data"]
    B --> C["ori_ins = line['instruction']"]
    B --> D["back_instructions = line['back_instruction']"]
    D --> E["Process First 3 Back-translations"]
    E --> F["For Each Back-translation"]
    F --> G["Tokenize Premise-Hypothesis Pair"]
    G --> H["Model Forward Pass"]
    H --> I["Extract Prediction Label"]
    I --> J["Append to nli_scores"]
    J --> K{"More Back-translations?"}
    K -->|Yes| F
    K -->|No| L["Check for Contradictions"]
    L --> M{"'contradiction' in nli_scores?"}
    M -->|Yes| N["Increment filter_count"]
    M -->|No| O["Add to filter_results"]
    N --> P["Continue to Next Sample"]
    O --> P
```

Sources: [code/5_eval_func_backtranslator_filter.py:33-72]()

### Filtering Criteria

The consistency filtering applies a strict contradiction-based filtering rule:

| Condition | Action | Counter |
|-----------|--------|---------|
| Any back-translation labeled as "contradiction" | Filter out sample | `filter_count++` |
| All back-translations labeled as "entailment" or "neutral" | Keep sample | Add to `filter_results` |

The filtering logic ensures that only samples with consistent semantic meaning across all back-translations are retained for subsequent processing.

**Key Variables:**
- `nli_scores`: List of NLI labels for each back-translation
- `filter_count`: Counter for filtered samples
- `filter_results`: List of samples passing consistency check

Sources: [code/5_eval_func_backtranslator_filter.py:38-68]()

## Input and Output Data Flow

### Input Data Structure

The consistency filtering process reads from `back_trans.jsonl`, which contains:

```json
{
  "instruction": "original instruction text",
  "back_instruction": ["back_trans_1", "back_trans_2", "back_trans_3"],
  "other_fields": "..."
}
```

### Processing Flow

```mermaid
flowchart LR
    subgraph "Input"
        A["back_trans.jsonl<br/>Back-translated Instructions"]
    end
    
    subgraph "Processing"
        B["5_eval_func_backtranslator_filter.py"]
        C["mDeBERTa NLI Model"]
        D["Contradiction Detection"]
    end
    
    subgraph "Output"
        E["back_trans_fliter.jsonl<br/>Filtered Instructions"]
        F["Console Log<br/>Filter Statistics"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

### Output Data Structure

The filtered output in `back_trans_fliter.jsonl` includes the original fields plus NLI scores:

```json
{
  "instruction": "original instruction text",
  "back_instruction": ["back_trans_1", "back_trans_2", "back_trans_3"],
  "nli_scores": ["entailment", "neutral", "entailment"],
  "other_fields": "..."
}
```

Sources: [code/5_eval_func_backtranslator_filter.py:61-78]()

## Performance and Quality Metrics

The consistency filtering process tracks quality metrics through counters and logging:

- **Total Samples Processed**: `count` variable tracks overall progress
- **Filtered Samples**: `filter_count` tracks contradiction-based removals  
- **Retained Samples**: Length of `filter_results` list
- **Filter Rate**: Percentage of samples removed due to contradictions

The process outputs filter statistics to console: `"filter samples nums:",filter_count` for monitoring data quality impact.

Sources: [code/5_eval_func_backtranslator_filter.py:30-74]()

---

# Page: Query Processing Pipeline

# Query Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Query Processing Pipeline is responsible for augmenting and verifying query-response pairs from external datasets to create high-quality Supervised Fine-Tuning (SFT) data. This pipeline takes the verification functions generated in the [Instruction Augmentation Pipeline](#3) and applies them to ShareGPT conversational data to produce verified, instruction-following training examples.

The pipeline transforms raw conversational data into filtered, scored training data suitable for LLaMA-Factory training. For information about how this data is subsequently used in preference optimization, see [DPO Data Construction](#5). For details on the final training process, see [Training Integration](#6).

## Pipeline Overview

The Query Processing Pipeline consists of four sequential processing steps, each implemented as a separate Python script:

```mermaid
flowchart TD
    subgraph "External Data"
        ShareGPT["ShareGPT Dataset<br/>anon8231489123/ShareGPT_Vicuna_unfiltered"]
        VerifFuncs["Verification Functions<br/>from Instruction Pipeline"]
    end
    
    subgraph "Step 6: Query Concatenation"
        Script6["6_concat_sharegpt_query.py"]
        ConcatQueries["Concatenated Queries<br/>with RFT Template"]
    end
    
    subgraph "Step 7: Verification"
        Script7["7_query_vertification.py"]
        VerifiedQueries["Verified Query-Response Pairs<br/>with Pass Rates & Consistency Scores"]
    end
    
    subgraph "Step 8: Score Filtering"
        Script8["8_query_score_filiter.py"]
        FilteredData["Filtered High-Quality Samples<br/>score > 8"]
    end
    
    subgraph "Step 9: SFT Construction"
        Script9["9_sft_data_construction.py"]
        SFTData["IF_sft_data.json<br/>LLaMA-Factory Format"]
    end
    
    ShareGPT --> Script6
    Script6 --> ConcatQueries
    ConcatQueries --> Script7
    VerifFuncs --> Script7
    Script7 --> VerifiedQueries
    VerifiedQueries --> Script8
    Script8 --> FilteredData
    FilteredData --> Script9
    Script9 --> SFTData
```

Sources: [README.md:85-117]()

## Query Concatenation and Augmentation

### ShareGPT Integration Process

The first step combines queries from the ShareGPT dataset with multiple additional queries to create more complex, multi-turn instruction scenarios. The `6_concat_sharegpt_query.py` script implements this concatenation logic.

```mermaid
flowchart LR
    subgraph "Input Processing"
        ShareGPTQuery["Original ShareGPT Query"]
        RandomQueries["K Random ShareGPT Queries"]
    end
    
    subgraph "6_concat_sharegpt_query.py"
        ConcatLogic["Query Concatenation Logic"]
        RFTTemplate["Response RFT Template Application"]
    end
    
    subgraph "Supervision Model"
        SupervisionModel["GPT-4 / Qwen2-72B / Llama3-70B"]
        ResponseGen["Generate K Responses per Query"]
    end
    
    subgraph "Output"
        AugmentedQueries["Augmented Query-Response Pairs"]
    end
    
    ShareGPTQuery --> ConcatLogic
    RandomQueries --> ConcatLogic
    ConcatLogic --> RFTTemplate
    RFTTemplate --> SupervisionModel
    SupervisionModel --> ResponseGen
    ResponseGen --> AugmentedQueries
```

The concatenation process randomly selects K queries from the ShareGPT dataset for each target query, combining them into a single complex instruction sequence. The Response Formatting Template (RFT) is then applied to structure the expected response format.

Sources: [README.md:87-96]()

## Instruction-Following Verification

### Verification Function Application

The second step applies the verification functions generated in the instruction augmentation pipeline to evaluate the quality of query-response pairs. The `7_query_vertification.py` script orchestrates this cross-validation process.

```mermaid
flowchart TD
    subgraph "Input Data"
        QueryResponses["Augmented Query-Response Pairs"]
        VerificationFunctions["Verification Functions<br/>from eval_func_rft.jsonl"]
    end
    
    subgraph "7_query_vertification.py"
        CrossValidation["Cross-Validation Logic"]
        PassRateCalc["Pass Rate Calculation"]
        ConsistencyPrompt["Consistency Scoring Prompt"]
    end
    
    subgraph "Evaluation Process"
        FuncExecution["Execute Verification Functions"]
        ScoreGeneration["Generate Consistency Scores"]
        SupervisionScoring["Supervision Model Scoring"]
    end
    
    subgraph "Output"
        VerifiedData["Query-Response Pairs<br/>with Pass Rates & Scores"]
    end
    
    QueryResponses --> CrossValidation
    VerificationFunctions --> CrossValidation
    CrossValidation --> PassRateCalc
    PassRateCalc --> FuncExecution
    QueryResponses --> ConsistencyPrompt
    ConsistencyPrompt --> ScoreGeneration
    ScoreGeneration --> SupervisionScoring
    FuncExecution --> VerifiedData
    SupervisionScoring --> VerifiedData
```

The verification process evaluates each response against multiple verification functions to compute pass rates, indicating how well the response follows the given instructions. Additionally, consistency scoring prompts are used to obtain qualitative assessments from the supervision model.

Sources: [README.md:99-108]()

## Quality Filtering and Data Construction

### Score-Based Filtering

The final processing steps filter the verified data based on quality scores and construct the final SFT training dataset. This involves two scripts: `8_query_score_filiter.py` for filtering and `9_sft_data_construction.py` for format conversion.

```mermaid
flowchart TD
    subgraph "Input"
        VerifiedSamples["Verified Query-Response Pairs<br/>with Scores"]
    end
    
    subgraph "8_query_score_filiter.py"
        ScoreThreshold["Score Threshold Filter<br/>score > 8"]
        QualityFilter["Quality Selection Logic"]
    end
    
    subgraph "9_sft_data_construction.py"
        LlamaFactoryFormat["LLaMA-Factory Format Conversion"]
        SFTStructure["SFT Data Structure Creation"]
    end
    
    subgraph "Output"
        FinalSFTData["IF_sft_data.json<br/>LLaMA-Factory Compatible"]
    end
    
    VerifiedSamples --> ScoreThreshold
    ScoreThreshold --> QualityFilter
    QualityFilter --> LlamaFactoryFormat
    LlamaFactoryFormat --> SFTStructure
    SFTStructure --> FinalSFTData
```

The filtering process applies a threshold of score > 8 to select only the highest-quality samples. The selected data is then converted to the LLaMA-Factory SFT data format for seamless integration with the training framework.

Sources: [README.md:110-117]()

## Data Flow and Integration

### Pipeline Data Transformation

The following table summarizes the data transformations and key outputs at each pipeline stage:

| Stage | Script | Input Format | Output Format | Key Metrics |
|-------|--------|--------------|---------------|-------------|
| Concatenation | `6_concat_sharegpt_query.py` | Raw ShareGPT queries | Augmented query-response pairs | K responses per query |
| Verification | `7_query_vertification.py` | Query-response pairs + verification functions | Verified pairs with scores | Pass rates + consistency scores |
| Filtering | `8_query_score_filiter.py` | Scored pairs | High-quality filtered pairs | Score threshold > 8 |
| Construction | `9_sft_data_construction.py` | Filtered pairs | LLaMA-Factory SFT format | Final training dataset |

### Integration with Other Pipelines

The Query Processing Pipeline serves as a critical bridge between the instruction augmentation phase and the training phase:

```mermaid
flowchart LR
    subgraph "Instruction Pipeline Output"
        VerifFunctions["Verification Functions<br/>Cross-validated & Filtered"]
    end
    
    subgraph "Query Pipeline"
        QueryProcessing["Query Processing Pipeline<br/>Scripts 6-9"]
    end
    
    subgraph "Training Pipeline Input"
        SFTData["SFT Training Data<br/>IF_sft_data.json"]
        DPOInput["DPO Pipeline Input<br/>Query-Response Pairs"]
    end
    
    VerifFunctions --> QueryProcessing
    QueryProcessing --> SFTData
    QueryProcessing --> DPOInput
```

The verification functions generated in the [Instruction Augmentation Pipeline](#3) are essential inputs for the query verification step. The high-quality query-response pairs produced by this pipeline serve dual purposes: they become SFT training data and provide input for the [DPO Data Construction](#5) pipeline.

Sources: [README.md:85-117](), [README.md:121-153]()

---

# Page: ShareGPT Query Concatenation

# ShareGPT Query Concatenation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/6_concat_sharegpt_query.py](code/6_concat_sharegpt_query.py)

</details>



This document covers the ShareGPT query concatenation process in the AutoIF system, which serves as the first step in the Query Processing Pipeline. This component bridges the instruction augmentation pipeline with real-world conversational data by combining high-quality verified instructions with queries from the ShareGPT dataset.

For information about the preceding instruction augmentation steps, see [Instruction Augmentation Pipeline](#3). For details on the subsequent query verification process, see [Query Verification](#4.2).

## Purpose and Scope

The ShareGPT query concatenation step takes verified instructions from the instruction augmentation pipeline and combines them with diverse queries from the ShareGPT dataset to create instruction-query pairs for response generation. This process enables the system to generate training data that covers both the structured instruction-following capabilities and natural conversational patterns found in real-world interactions.

## Overview

The concatenation process implemented in `6_concat_sharegpt_query.py` performs the following key operations:

1. Loads filtered instructions from the instruction augmentation pipeline
2. Extracts and filters queries from the ShareGPT dataset  
3. Randomly samples and combines instructions with queries
4. Formats the combinations into prompts for response generation

```mermaid
flowchart TD
    A["back_trans.jsonl"] --> C["6_concat_sharegpt_query.py"]
    B["ShareGPT Dataset"] --> C
    C --> D["instruction_filtered_llama3_72b_query_sampled.jsonl"]
    
    subgraph "Concatenation Process"
        E["Filter Instructions"]
        F["Extract Queries"]
        G["Random Sampling"]
        H["Prompt Formatting"]
        
        E --> G
        F --> G
        G --> H
    end
    
    C --> E
    C --> F
    C --> H
```

**Data Flow in ShareGPT Query Concatenation**

Sources: [code/6_concat_sharegpt_query.py:1-61](), [README.md:85-97]()

## Data Sources and Inputs

### Instruction Source

The system loads verified instructions from `back_trans.jsonl`, which contains high-quality instructions that have passed through the complete instruction augmentation pipeline including RFT processing, verification function generation, cross-validation, back-translation, and consistency filtering.

```mermaid
graph LR
    A["back_trans.jsonl"] --> B["filter_results[]"]
    B --> C["instruction field"]
    B --> D["verification_func field"]
    B --> E["other metadata"]
```

**Input Instruction Data Structure**

Sources: [code/6_concat_sharegpt_query.py:28-33]()

### ShareGPT Dataset Integration

The system integrates with the ShareGPT dataset to obtain diverse conversational queries:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Dataset Source | `anon8231489123/ShareGPT_Vicuna_unfiltered` | External dataset |
| Query Extraction | Extracts from `messages[1]['content']` | [code/6_concat_sharegpt_query.py:37]() |
| Language Filter | Only English queries (`source == 'en:sharegpt'`) | [code/6_concat_sharegpt_query.py:37]() |
| Length Filter | Queries between 20-300 characters | [code/6_concat_sharegpt_query.py:39]() |

Sources: [code/6_concat_sharegpt_query.py:36-39](), [README.md:89-90]()

## Concatenation Algorithm

### Sampling Strategy

The concatenation process uses a random sampling approach to ensure diversity in the instruction-query combinations:

```mermaid
flowchart TD
    A["filter_results[i]"] --> B["random.sample(queries, 16)"]
    B --> C["16 sampled queries"]
    C --> D["Generate 16 prompt variants"]
    D --> E["Copy instruction metadata"]
    E --> F["Add to inputs[]"]
    
    G["Loop for each instruction"] --> A
    F --> G
```

**Query Sampling and Prompt Generation Process**

The algorithm performs the following steps for each verified instruction:

1. **Random Sampling**: Selects 16 random queries from the filtered ShareGPT dataset using `random.sample(queries, 16)`
2. **Prompt Construction**: Creates formatted prompts combining instructions with queries
3. **Metadata Preservation**: Copies instruction metadata including verification functions
4. **Output Generation**: Produces multiple variants for each instruction

Sources: [code/6_concat_sharegpt_query.py:42-51]()

### Prompt Template

The system uses a specific prompt template to combine instructions with queries:

```
Please answer the query strictly following the instruction.
[instruction] {instruction}
[Query] {query}
```

This template structure ensures that:
- The model understands it must follow the specific instruction
- The instruction and query are clearly delineated
- The format is consistent for downstream processing

Sources: [code/6_concat_sharegpt_query.py:45]()

## Output Format and Data Structure

### Output File Structure

The concatenation process generates `instruction_filtered_llama3_72b_query_sampled.jsonl` with the following structure:

```mermaid
graph TD
    A["Original Instruction Item"] --> B["Copy Metadata"]
    B --> C["Add 'prompt' field"]
    C --> D["Output Item"]
    
    E["instruction"] --> B
    F["verification_func"] --> B
    G["eval_func"] --> B
    H["other fields"] --> B
    
    I["Formatted Prompt"] --> C
```

**Output Data Structure Transformation**

Each output item contains:
- All original instruction metadata from `back_trans.jsonl`
- A new `prompt` field containing the formatted instruction-query combination
- Preserved verification functions for downstream quality assessment

Sources: [code/6_concat_sharegpt_query.py:46-48](), [code/6_concat_sharegpt_query.py:52-54]()

## Integration with Pipeline

### Pipeline Position

The ShareGPT concatenation step serves as the bridge between the instruction augmentation pipeline and the query verification pipeline:

```mermaid
flowchart LR
    A["Instruction Pipeline"] --> B["back_trans.jsonl"]
    B --> C["6_concat_sharegpt_query.py"]
    D["ShareGPT Dataset"] --> C
    C --> E["query_sampled.jsonl"]
    E --> F["7_query_verification.py"]
```

**Pipeline Integration Context**

### Next Steps

After concatenation, the system requires:

1. **Response Generation**: Use supervision model to generate k responses for each query-instruction pair
2. **Quality Verification**: Apply verification functions to assess response quality
3. **Scoring**: Use consistency scoring prompts for quality assessment

The comment in the code indicates the manual step required: "Please use supervision model perform RFT to generate k Responses for each query"

Sources: [code/6_concat_sharegpt_query.py:57-61](), [README.md:96-97]()

## Configuration and Parameters

### Key Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Sample Size | 16 | Number of queries sampled per instruction |
| Query Length Range | 20-300 characters | Filtering bounds for query selection |
| Random Seed | 0 | Reproducibility of sampling |
| Source Language | English (`en:sharegpt`) | Language filtering |

### File Paths

The script uses specific file paths that can be configured:
- Input: `./sample_data/back_trans.jsonl`
- Output: `./output/instruction_filtered_llama3_72b_query_sampled.jsonl`
- ShareGPT path: Configurable via `"your path to sharegot dataset"`

Sources: [code/6_concat_sharegpt_query.py:23](), [code/6_concat_sharegpt_query.py:30](), [code/6_concat_sharegpt_query.py:36](), [code/6_concat_sharegpt_query.py:43](), [code/6_concat_sharegpt_query.py:52]()

---

# Page: Query Verification

# Query Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/7_query_vertification.py](code/7_query_vertification.py)

</details>



This page documents the query verification component of the AutoIF system, which applies executable verification functions to evaluate instruction-following quality of generated responses and implements consistency scoring for quality assessment. This step is the core mechanism that provides execution feedback in the AutoIF pipeline.

For information about the broader query processing pipeline, see [Query Processing Pipeline](#4). For details about how verification functions are generated, see [Verification Function Generation](#3.2). For the subsequent filtering and data construction steps, see [Score-Based Filtering](#4.3) and [SFT Data Construction](#4.4).

## Purpose and Scope

The query verification process serves as the critical quality gate in the AutoIF pipeline, where responses generated from augmented queries are evaluated using executable verification functions. This step implements the core "execution feedback" mechanism that distinguishes AutoIF from traditional instruction-following approaches by providing objective, programmatic assessment of response quality rather than relying solely on subjective evaluation.

## Verification Process Overview

The query verification system processes data from the query augmentation step and applies verification functions to filter high-quality instruction-following responses. The process operates on data containing augmented queries with multiple generated responses.

```mermaid
flowchart TD
    A[query_rft.jsonl] --> B["Load Results with eval_func and gpt-answer"]
    B --> C["Extract Verification Functions"]
    C --> D["Execute Functions Against Responses"]
    D --> E["Calculate Accuracy Scores"]
    E --> F["Filter acc > 0 Responses"]
    F --> G["Generate Consistency Scoring Prompts"]
    G --> H[query_wo_score.jsonl]
    G --> I[query_need_quality_score.jsonl]
    
    style C fill:#e1f5fe
    style D fill:#fff3e0
    style F fill:#fce4ec
```

**Data Transformation in Query Verification Process**

Sources: [code/7_query_vertification.py:30-89](), [README.md:99-108]()

## Execution-Based Filtering

The core verification mechanism applies executable verification functions to each generated response and filters based on execution results. This provides objective, programmatic assessment of instruction-following quality.

### Verification Function Execution

The system extracts and executes verification functions for each sample:

```mermaid
flowchart TD
    A["result['eval_func']"] --> B["Extract Function Code"]
    B --> C["exec(func, globals(), local_vars)"]
    C --> D["local_vars['evaluate']"]
    D --> E["Apply to Each Response"]
    E --> F["Collect Binary Results"]
    F --> G["Calculate Mean Accuracy"]
    
    subgraph "Safety Mechanisms"
        H["signal.alarm(5) - Timeout"]
        I["Exception Handling"]
        J["Result Validation"]
    end
    
    E --> H
    E --> I
    E --> J
```

**Verification Function Execution Flow**

The execution process includes several safety mechanisms:

| Safety Feature | Implementation | Purpose |
|----------------|----------------|---------|
| Timeout Protection | `signal.alarm(5)` | Prevents hanging executions |
| Exception Handling | `try/except` blocks | Handles malformed functions |
| Result Validation | Type checking | Ensures valid binary results |

Sources: [code/7_query_vertification.py:37-62]()

### Response Filtering Logic

Responses are filtered based on their performance against verification functions:

```mermaid
flowchart TD
    A["Multiple eval_func Results"] --> B["Calculate np.mean(acc)"]
    B --> C{"acc > 0?"}
    C -->|Yes| D["Include in filter_responses"]
    C -->|No| E["Exclude Response"]
    D --> F["Extract Query from Prompt"]
    F --> G["Create Sample Object"]
    G --> H["Add to filter_samples"]
    
    subgraph "Sample Structure"
        I["instruction: Original instruction"]
        J["query: Extracted query text"]
        K["response: Filtered response"]
    end
    
    G --> I
    G --> J
    G --> K
```

**Response Filtering and Sample Construction**

The filtering process ensures only responses that demonstrate some level of instruction-following capability proceed to the next stage. The threshold `acc > 0` means responses must pass at least some verification functions.

Sources: [code/7_query_vertification.py:44-77]()

## Consistency Scoring Mechanism

After execution-based filtering, the system prepares samples for consistency scoring, which provides an additional quality assessment layer beyond binary verification function results.

### Scoring Prompt Template

The system generates standardized prompts for consistency evaluation:

```
You are an expert that is good at judging whether a response is following the instruction and query.
[Instruction] {instruction}
[Query] {query}
[Response] {response}
Please notice that the response may not be helpful as it needs to strictly follow the requirements in the Instruction.
You need to judge whether the response answers the query. Please first provide a detailed analysis and then give a score ranking from 0 to 10 at the last line.
Scoring 0 means the response is totally unrelated to the query, while scoring 10 means the response is helpful and highly related to the query.
Please only provide a score in the format `Score: {{score}}` without any other contents at the last line.
```

This template is applied to create scoring prompts for supervision model evaluation.

Sources: [code/7_query_vertification.py:90-104]()

### Data Deduplication

The system implements deduplication to ensure unique samples:

```mermaid
flowchart TD
    A["filter_samples List"] --> B["Convert to JSON Strings"]
    B --> C["Create Set for Uniqueness"]
    C --> D["Convert Back to Objects"]
    D --> E["Deduplicated Samples"]
    
    F["Original Count"] --> G["Deduplicated Count"]
    G --> H["Output Statistics"]
```

**Sample Deduplication Process**

Sources: [code/7_query_vertification.py:81-82]()

## Data Flow and Outputs

The query verification process produces two output files with different purposes in the pipeline:

### Output Formats

| Output File | Purpose | Content |
|-------------|---------|---------|
| `query_wo_score.jsonl` | Execution-filtered data | Samples passing verification functions |
| `query_need_quality_score.jsonl` | Scoring preparation | Same samples with scoring prompts |

### Data Structure Evolution

```mermaid
flowchart TD
    subgraph "Input: query_rft.jsonl"
        A["instruction"]
        B["prompt"]
        C["eval_func: [(func, score), ...]"]
        D["gpt-answer: [response1, response2, ...]"]
    end
    
    subgraph "Processing"
        E["Execute Verification Functions"]
        F["Filter acc > 0 Responses"]
        G["Extract Query from Prompt"]
        H["Add Scoring Prompt"]
    end
    
    subgraph "Output: Filtered Samples"
        I["instruction"]
        J["query: Extracted text"]
        K["response: Single filtered response"]
        L["prompt: Scoring template (optional)"]
    end
    
    A --> E
    B --> G
    C --> E
    D --> E
    E --> F
    F --> I
    G --> J
    F --> K
    H --> L
```

**Data Structure Transformation Through Verification**

The verification process transforms multi-response samples into single-response samples that have passed execution-based quality checks, preparing them for consistency scoring and final quality filtering.

Sources: [code/7_query_vertification.py:68-109]()

## Integration with Pipeline

The query verification step integrates with the broader AutoIF pipeline by:

1. **Consuming** augmented query data with verification functions from previous steps
2. **Applying** executable verification functions as objective quality filters  
3. **Producing** filtered samples ready for consistency scoring and final quality assessment
4. **Enabling** the downstream score-based filtering that determines final training data quality

This step represents the core innovation of AutoIF - using executable code to provide objective feedback on instruction-following quality, moving beyond subjective human evaluation to scalable, automated quality assessment.

Sources: [README.md:99-108](), [code/7_query_vertification.py:1-116]()

---

# Page: Score-Based Filtering

# Score-Based Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/8_query_score_filiter.py](code/8_query_score_filiter.py)

</details>



## Purpose and Scope

The Score-Based Filtering module implements quality assessment and filtering of query-response pairs based on consistency scores generated during the instruction-following verification process. This component serves as the final quality gate in the Query Processing Pipeline, ensuring that only high-quality samples with sufficient instruction-following consistency proceed to SFT data construction.

This documentation covers the scoring extraction mechanism, filtering criteria, and data transformation performed by the `8_query_score_filiter.py` script. For information about the preceding verification process that generates these scores, see [Query Verification](#4.2). For details about subsequent SFT data construction, see [SFT Data Construction](#4.4).

## Pipeline Position

Score-Based Filtering operates as the third step in the Query Processing Pipeline, processing the output from Query Verification and feeding filtered samples to SFT Data Construction.

**Query Processing Pipeline Flow**

```mermaid
flowchart LR
    A["6_concat_sharegpt_query.py"] --> B["7_query_vertification.py"]
    B --> C["8_query_score_filiter.py"]
    C --> D["9_sft_data_construction.py"]
    
    subgraph "Input Data"
        E["query_rft_score.jsonl"]
    end
    
    subgraph "Output Data"
        F["query_score_filter.jsonl"]
    end
    
    subgraph "Score-Based Filtering"
        G["Score Extraction"]
        H["Quality Assessment"]
        I["Threshold Filtering"]
    end
    
    E --> C
    C --> G
    G --> H
    H --> I
    I --> F
```

Sources: [README.md:110-117](), [code/8_query_score_filiter.py:1-43]()

## Implementation Overview

The Score-Based Filtering system is implemented in a single Python script that processes JSONL files containing query-response pairs with embedded consistency scores.

**Core Processing Components**

```mermaid
flowchart TD
    A["query_rft_score.jsonl"] --> B["Score Extraction Engine"]
    B --> C["Statistical Aggregation"]
    C --> D["Threshold Filter"]
    D --> E["query_score_filter.jsonl"]
    
    subgraph "Score Processing"
        F["Regex Pattern Matching"]
        G["Score Validation"]
        H["Mean Calculation"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> C
    
    subgraph "Filter Logic"
        I["score > 8 threshold"]
        J["Quality Gate"]
    end
    
    D --> I
    I --> J
```

Sources: [code/8_query_score_filiter.py:24-42]()

## Score Extraction Mechanism

The filtering system extracts consistency scores from generated responses using regex pattern matching to identify score annotations embedded in the text.

### Score Pattern Recognition

The system uses a specific regex pattern to extract numerical scores from response text:

```python
score = re.findall(r'Score: (\d+?)$', each)
```

This pattern matches score annotations formatted as "Score: X" at the end of response text, where X is a digit sequence.

**Score Extraction Process**

```mermaid
flowchart TD
    A["Response Text"] --> B["Regex Pattern Matching"]
    B --> C{"Score Found?"}
    C -->|Yes| D["Extract Integer Score"]
    C -->|No| E["Skip Response"]
    D --> F["Add to Score List"]
    E --> G["Continue Processing"]
    F --> G
    G --> H["Calculate Mean Score"]
```

Sources: [code/8_query_score_filiter.py:28-33]()

### Statistical Aggregation

For each query-response sample, multiple generated responses may contain scores. The system aggregates these scores using statistical averaging:

| Aggregation Method | Implementation | Fallback |
|-------------------|----------------|----------|
| Mean Calculation | `np.mean(scores)` | Score = 0 |
| Empty Score List | Default value | Score = 0 |
| Invalid Scores | Filtered out | Not included |

Sources: [code/8_query_score_filiter.py:33]()

## Filtering Criteria

The quality threshold for sample selection is set at a score greater than 8, representing high instruction-following consistency.

### Quality Threshold Logic

```mermaid
flowchart TD
    A["Sample with Mean Score"] --> B{"score > 8?"}
    B -->|Yes| C["Include in Filtered Results"]
    B -->|No| D["Exclude from Results"]
    C --> E["Add to filter_results"]
    D --> F["Discard Sample"]
    
    subgraph "Quality Assessment"
        G["Score Range: 0-10"]
        H["Threshold: 8+"]
        I["High Quality Samples Only"]
    end
```

The filtering criterion `score > 8` ensures that only samples with high consistency scores proceed to training data construction, maintaining data quality for supervised fine-tuning.

Sources: [code/8_query_score_filiter.py:34-35](), [README.md:112]()

## Data Processing Flow

The complete data processing flow involves reading scored samples, extracting and aggregating scores, applying quality filters, and outputting filtered results.

**End-to-End Processing Pipeline**

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["query_rft_score.jsonl"] --> B["jsonlines.open()"]
        B --> C["Load All Results"]
    end
    
    subgraph "Score Processing Loop"
        D["Iterate Each Sample"] --> E["Process gen Responses"]
        E --> F["Extract Scores with Regex"]
        F --> G["Calculate Mean Score"]
    end
    
    subgraph "Quality Filtering"
        H["Apply score > 8 Filter"] --> I["Collect Filtered Samples"]
    end
    
    subgraph "Output Generation"
        J["query_score_filter.jsonl"] --> K["jsonlines.open(w)"]
        K --> L["Write Filtered Results"]
    end
    
    C --> D
    G --> H
    I --> J
```

### Performance Metrics

The system tracks filtering effectiveness through sample count comparisons:

```python
print(len(results))        # Input sample count
print(len(filter_results)) # Output sample count after filtering
```

This provides immediate feedback on the filtering ratio and data quality distribution.

Sources: [code/8_query_score_filiter.py:24-42]()

## Input Data Format

The Score-Based Filtering system expects input data in JSONL format with specific structure containing generated responses and embedded scores.

### Expected Input Schema

| Field | Type | Description |
|-------|------|-------------|
| `gen` | Array | List of generated responses with embedded scores |
| Other fields | Various | Additional sample metadata passed through |

Each response in the `gen` array should contain score annotations in the format "Score: X" for successful extraction.

Sources: [code/8_query_score_filiter.py:24]()

## Output Data Format

Filtered samples are written to `query_score_filter.jsonl` maintaining the original data structure while containing only high-quality samples that meet the scoring threshold.

### Output Characteristics

- **Format**: JSONL (one JSON object per line)
- **Content**: Original sample structure preserved
- **Quality**: Only samples with mean score > 8
- **Path**: `./output/query_score_filter.jsonl`

The output serves as input for the subsequent SFT Data Construction step in the pipeline.

Sources: [code/8_query_score_filiter.py:40-42]()

---

# Page: SFT Data Construction

# SFT Data Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/9_sft_data_construction.py](code/9_sft_data_construction.py)

</details>



## Purpose and Scope

This document covers the final step in the Query Processing Pipeline: constructing Supervised Fine-Tuning (SFT) data from high-quality filtered query-response pairs. This process takes the output from score-based filtering and formats it into the standardized format required by LLaMA-Factory for SFT training.

For information about the preceding filtering step, see [Score-Based Filtering](#4.3). For details about how this SFT data is used in training, see [Training Integration](#6). For comprehensive data format specifications, see [Output Data Formats](#7.3).

## Overview

The SFT data construction process represents the culmination of the entire query processing pipeline, transforming verified and filtered query-response pairs into training-ready data. This step ensures that the instruction-following dataset is properly formatted for downstream supervised fine-tuning while maintaining the quality and consistency established in previous pipeline stages.

### SFT Data Construction Flow

```mermaid
flowchart TD
    A["query_score_filter.jsonl"] --> B["9_sft_data_construction.py"]
    B --> C["Text Processing"]
    C --> D["Format Conversion"]
    D --> E["IF_sft_data.json"]
    E --> F["LLaMA-Factory SFT Training"]
    
    C --> C1["Capitalize Query"]
    C --> C2["Capitalize Instruction"]
    C --> C3["Combine Query + Instruction"]
    C --> C4["Handle Punctuation"]
    
    D --> D1["instruction field"]
    D --> D2["input field (empty)"]
    D --> D3["output field"]
    D --> D4["history field (empty)"]
```

Sources: [code/9_sft_data_construction.py:1-44](), [README.md:112-117]()

## Input Data Processing

The SFT data construction module processes filtered query data from the previous pipeline stage. The input consists of high-quality query-response pairs that have passed both verification and score-based filtering.

### Input Data Source

```mermaid
flowchart LR
    A["query_score_filter.jsonl"] --> B["JSON Lines Format"]
    B --> C["query field"]
    B --> D["instruction field"] 
    B --> E["response field"]
    
    C --> F["ShareGPT-derived query"]
    D --> G["Verification instruction"]
    E --> H["Supervised model response"]
```

The module reads from `./sample_data/query_score_filter.jsonl`, which contains query-response pairs that have achieved quality scores above the threshold (typically > 8).

Sources: [code/9_sft_data_construction.py:6-10]()

## Data Transformation Process

The core transformation logic combines queries and instructions into a single instruction field while applying consistent formatting rules.

### Text Processing Logic

```mermaid
flowchart TD
    A["Raw Query + Instruction"] --> B["Capitalize First Letters"]
    B --> C["Check Query Punctuation"]
    C --> D1["Contains '?'"]
    C --> D2["Contains '.'"]
    C --> D3["No Punctuation"]
    
    D1 --> E1["query + ' ' + instruction + '.'"]
    D2 --> E2["query + ' ' + instruction + '.'"]
    D3 --> E3["query + '. ' + instruction + '.'"]
    
    E1 --> F["Combined Instruction"]
    E2 --> F
    E3 --> F
```

The transformation process [code/9_sft_data_construction.py:16-24]() implements specific punctuation handling rules:

- Capitalizes the first letter of both query and instruction
- For queries ending with "?" or ".": concatenates with a space
- For queries without punctuation: adds ". " between query and instruction
- Always appends "." to ensure proper sentence termination

Sources: [code/9_sft_data_construction.py:14-25]()

## LLaMA-Factory Format Conversion

The processed data is structured according to LLaMA-Factory's SFT data format requirements, ensuring seamless integration with the training framework.

### Output Format Structure

| Field | Purpose | Content |
|-------|---------|---------|
| `instruction` | Combined query and instruction | Processed text from query + instruction fields |
| `input` | Additional input context | Empty string (not used in this pipeline) |
| `output` | Target response | Original response from supervised model |
| `history` | Conversation history | Empty array (single-turn format) |

The format conversion [code/9_sft_data_construction.py:27-32]() creates a standardized structure:

```json
{
    "instruction": "Combined query and instruction text.",
    "input": "",
    "output": "Supervised model response",
    "history": []
}
```

Sources: [code/9_sft_data_construction.py:27-35]()

## Output Generation and Storage

The final SFT dataset is saved in JSON format, ready for immediate use with LLaMA-Factory training scripts.

### Output File Generation

```mermaid
flowchart TD
    A["processed_data array"] --> B["JSON serialization"]
    B --> C["./output/IF_sft_data.json"]
    C --> D["LLaMA-Factory compatible"]
    
    B --> B1["indent=4"]
    B --> B2["ensure_ascii=False"]
    
    D --> E["SFT Training Ready"]
```

The output generation [code/9_sft_data_construction.py:42-43]() produces a properly formatted JSON file with:
- 4-space indentation for readability
- Unicode character preservation
- Array of instruction-following samples

Sources: [code/9_sft_data_construction.py:36-43]()

## Integration with Training Pipeline

The generated SFT data integrates directly with LLaMA-Factory's training infrastructure, supporting both strong-to-weak distillation and self-alignment scenarios.

### Training Integration Flow

```mermaid
flowchart LR
    A["IF_sft_data.json"] --> B["LLaMA-Factory v0.6.3"]
    B --> C["SFT Training"]
    C --> D["Fine-tuned Model"]
    
    B --> B1["--dataset parameter"]
    B --> B2["SFT stage"]
    B --> B3["Template processing"]
```

The SFT data format ensures compatibility with LLaMA-Factory's training parameters as documented in the main training configuration [README.md:168-196]().

Sources: [README.md:112-117](), [README.md:158-196]()

## Data Quality and Statistics

The construction process maintains data integrity while providing visibility into the final dataset characteristics.

The module outputs the total number of processed samples [code/9_sft_data_construction.py:36](), enabling quality assurance and dataset size validation before training begins.

Sources: [code/9_sft_data_construction.py:36]()

---

# Page: DPO Data Construction

# DPO Data Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the Direct Preference Optimization (DPO) data construction pipeline, which is the third and final component of the AutoIF system. This pipeline transforms high-quality instruction-response pairs into preference pairs suitable for DPO training by leveraging execution feedback from verification functions.

The DPO construction process creates positive and negative response pairs based on verification function execution results, enabling preference-based optimization of instruction-following capabilities. For information about the preceding pipelines that generate the input data, see [Instruction Augmentation Pipeline](#3) and [Query Processing Pipeline](#4). For training configuration details, see [Training Integration](#6).

## DPO Construction Overview

The DPO data construction pipeline takes the SFT data generated by the query processing pipeline and creates preference pairs by evaluating responses against verification functions. The system supports two distinct DPO training scenarios:

- **Offline DPO**: Uses responses generated by supervision models from SFT data
- **Online DPO**: Uses responses generated by base models during training iterations

### DPO Pipeline Architecture

```mermaid
flowchart TD
    A["SFT Data\n(IF_sft_data.json)"] --> B["1_dpo_rft_wash.py\nResponse Verification"]
    C["Verification Functions\n(eval_func_rft.jsonl)"] --> B
    B --> D["dpo_query_eval_score_results.jsonl\nScored Responses"]
    D --> E["2_dpo_data_query_construct.py\nDPO Pair Construction"]
    E --> F["DPO Pairs\n(dpo_pairs.jsonl)"]
    F --> G["LlaMA-Factory\nDPO Training"]
    
    B --> |"Execution Feedback"| H["Pass Rate Calculation\nAcc >= 0.5 or Acc = 0"]
    H --> E
```

Sources: [README.md:121-153]()

## Response Evaluation and Washing

The first step in DPO construction involves evaluating responses using the verification functions generated in the instruction augmentation pipeline. This process is implemented in `1_dpo_rft_wash.py`.

### Verification Function Execution

```mermaid
flowchart TD
    A["Query-Response Pair"] --> B["Load Verification Function"]
    B --> C["Execute Function\nwith Response"]
    C --> D["Calculate Pass Rate"]
    D --> E{"Pass Rate >= 0.5?"}
    E --> |"Yes"| F["Mark as Positive Sample"]
    E --> |"No"| G{"Pass Rate = 0?"}
    G --> |"Yes"| H["Mark as Negative Sample"]
    G --> |"No"| I["Discard Sample"]
    F --> J["Store Evaluation Results"]
    H --> J
```

The verification process evaluates each response against its corresponding verification function to determine:
- **Positive samples**: Responses with accuracy ≥ 0.5
- **Negative samples**: Responses with accuracy = 0
- **Discarded samples**: Responses with intermediate accuracy scores

Sources: [README.md:136-142]()

### Response Scoring Process

The `1_dpo_rft_wash.py` script processes SFT data through the following steps:

1. **Load verification functions**: Retrieves the verification functions generated during instruction augmentation
2. **Execute verification**: Runs each verification function against the corresponding response
3. **Calculate pass rates**: Determines the accuracy score for each response
4. **Classification**: Categorizes responses as positive, negative, or intermediate based on pass rates

The output format `dpo_query_eval_score_results.jsonl` contains scored responses that serve as input for pair construction.

Sources: [README.md:133-142]()

## DPO Pair Construction

The second step constructs preference pairs from the scored responses using `2_dpo_data_query_construct.py`. This process creates the final DPO training data by pairing positive and negative samples.

### Pair Construction Logic

```mermaid
flowchart TD
    A["Scored Responses\n(dpo_query_eval_score_results.jsonl)"] --> B["Filter Positive Samples\n(Acc >= 0.5)"]
    A --> C["Filter Negative Samples\n(Acc = 0)"]
    B --> D["Group by Query"]
    C --> D
    D --> E["Create Preference Pairs\n(Positive, Negative)"]
    E --> F["Format for LlaMA-Factory\nDPO Training"]
    F --> G["Output DPO Pairs\n(dpo_pairs.jsonl)"]
```

### Data Selection Criteria

The pair construction process follows specific criteria to ensure high-quality preference pairs:

| Sample Type | Criteria | Purpose |
|-------------|----------|---------|
| Positive | Accuracy ≥ 0.5 | Responses that correctly follow instructions |
| Negative | Accuracy = 0 | Responses that completely fail instruction-following |
| Excluded | 0 < Accuracy < 0.5 | Ambiguous responses that may confuse training |

Sources: [README.md:144-152]()

### LlaMA-Factory Integration

The constructed DPO pairs are formatted according to LlaMA-Factory's DPO data specification, enabling seamless integration with the training framework. The output format includes:

- **Query**: Original instruction or query
- **Chosen**: Positive response (high verification score)
- **Rejected**: Negative response (zero verification score)

Sources: [README.md:152-153]()

## DPO Training Scenarios

### Offline vs Online DPO

The DPO construction pipeline supports two training paradigms:

```mermaid
flowchart TD
    subgraph "Offline DPO"
        A["SFT Data\n(Supervision Model Responses)"] --> B["Response Evaluation"]
        B --> C["Static DPO Pairs"]
        C --> D["DPO Training"]
    end
    
    subgraph "Online DPO"
        E["Base Model"] --> F["Generate Responses\nper Training Iteration"]
        F --> G["Real-time Evaluation"]
        G --> H["Dynamic DPO Pairs"]
        H --> I["Iterative DPO Training"]
        I --> E
    end
```

**Offline DPO** uses pre-generated responses from supervision models, creating a static dataset of preference pairs. **Online DPO** generates fresh responses from the base model during each training iteration, enabling dynamic preference learning.

Sources: [README.md:128-132]()

## File-Level Process Flow

```mermaid
flowchart TD
    A["IF_sft_data.json"] --> B["1_dpo_rft_wash.py"]
    C["eval_func_rft.jsonl"] --> B
    B --> D["dpo_query_eval_score_results.jsonl"]
    D --> E["2_dpo_data_query_construct.py"]
    E --> F["dpo_pairs.jsonl"]
    F --> G["LlaMA-Factory DPO Format"]
    
    H["Python Environment"] --> B
    H --> E
    I["Verification Functions"] --> B
    J["Pass Rate Calculation"] --> E
```

The DPO construction pipeline consists of two main Python scripts that transform SFT data into preference pairs through verification function execution and strategic pair selection.

Sources: [README.md:121-153]()

---

# Page: Response Evaluation and Washing

# Response Evaluation and Washing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code_dpo/1_dpo_rft_wash.py](code_dpo/1_dpo_rft_wash.py)

</details>



## Purpose and Scope

This document covers the response evaluation and washing process in the AutoIF DPO data construction pipeline. This step takes SFT data containing queries and their corresponding responses, executes verification functions against each response to compute pass rates, and prepares scored response data for DPO pair construction.

For information about DPO pair construction using the output of this process, see [DPO Pair Construction](#5.2). For details about SFT data construction that feeds into this pipeline, see [SFT Data Construction](#4.4).

## Overview

The response evaluation and washing process serves as the quality assessment phase for responses in the DPO pipeline. It uses programmatically executable verification functions generated earlier in the pipeline to objectively score how well each response follows the given instructions. This creates the foundation for constructing positive and negative sample pairs in DPO training.

**Response Evaluation Process Flow**

```mermaid
flowchart TD
    A["query_w_funcs.jsonl"] --> B["1_dpo_rft_wash.py"]
    B --> C["Verification Function Execution"]
    C --> D["Accuracy Calculation"]
    D --> E["Response Scoring"]
    E --> F["eval_score_results.jsonl"]
    
    subgraph "Evaluation Engine"
        C
        D
        E
    end
    
    style A fill:#f9f9f9
    style F fill:#f9f9f9
    style B fill:#e8f4f8
```

Sources: [README.md:136-142](), [code_dpo/1_dpo_rft_wash.py:1-98]()

## Input Data Format

The process expects input data in JSONL format containing queries with associated evaluation functions and responses. Each record contains:

| Field | Type | Description |
|-------|------|-------------|
| `eval_func` | List[Tuple] | List of (function_code, score) pairs |
| `gpt-answer` | List[String] | List of response candidates |
| `prompt` | String | The query/instruction |

**Data Structure Diagram**

```mermaid
flowchart LR
    subgraph "Input Record"
        A["prompt"] 
        B["eval_func[]"]
        C["gpt-answer[]"]
    end
    
    subgraph "eval_func Structure"
        D["function_code"]
        E["score"]
    end
    
    B --> D
    B --> E
```

Sources: [code_dpo/1_dpo_rft_wash.py:27](), [code_dpo/1_dpo_rft_wash.py:39](), [code_dpo/1_dpo_rft_wash.py:50]()

## Verification Function Execution Engine

### Function Loading and Compilation

The system dynamically loads and compiles verification functions from string representations. Each function is expected to define an `evaluate` function that takes a response string and returns a boolean or numeric score.

```python
# Function compilation process from code_dpo/1_dpo_rft_wash.py:40-45
local_vars = {}
exec(func, globals(), local_vars)
eval_funcs.append(local_vars['evaluate'])
```

**Function Execution Architecture**

```mermaid
flowchart TD
    A["eval_func string"] --> B["exec()"]
    B --> C["local_vars['evaluate']"]
    C --> D["eval_funcs list"]
    
    subgraph "Safety Layer"
        E["signal.SIGALRM"]
        F["3 second timeout"]
        G["Exception handling"]
    end
    
    D --> E
    E --> F
    F --> G
```

Sources: [code_dpo/1_dpo_rft_wash.py:40-45](), [code_dpo/1_dpo_rft_wash.py:54-62]()

### Response Evaluation Process

For each response, the system:

1. Executes all available verification functions
2. Applies timeout protection (3 seconds per function)
3. Collects boolean/numeric results
4. Calculates mean accuracy score

**Response Scoring Flow**

```mermaid
flowchart TD
    A["response"] --> B["eval_func_1"]
    A --> C["eval_func_2"] 
    A --> D["eval_func_n"]
    
    B --> E["result_1"]
    C --> F["result_2"]
    D --> G["result_n"]
    
    E --> H["np.mean(acc)"]
    F --> H
    G --> H
    
    H --> I["final_score"]
    
    subgraph "Timeout Protection"
        J["signal.alarm(3)"]
        K["TimeoutError handling"]
    end
    
    B --> J
    C --> J
    D --> J
```

Sources: [code_dpo/1_dpo_rft_wash.py:51-68]()

## Safety and Error Handling

### Timeout Mechanism

The system implements signal-based timeout protection to prevent infinite loops or long-running verification functions:

```python
# Timeout implementation from code_dpo/1_dpo_rft_wash.py:54-62
signal.signal(signal.SIGALRM, timeout_handler)
signal.alarm(3)
res = eval_func(response)
```

### Exception Handling Strategy

| Exception Type | Handling Strategy | Impact |
|----------------|-------------------|---------|
| Compilation Error | Skip function, continue with others | Function excluded from evaluation |
| Runtime Error | Record as None, continue | Result excluded from mean calculation |
| Timeout Error | Cancel execution, continue | Result excluded from mean calculation |

Sources: [code_dpo/1_dpo_rft_wash.py:30-31](), [code_dpo/1_dpo_rft_wash.py:57-62]()

## Output Data Structure

The washing process produces scored response data suitable for DPO pair construction:

```json
{
  "query": "instruction text",
  "response": [
    ["response_text_1", accuracy_score_1],
    ["response_text_2", accuracy_score_2]
  ]
}
```

**Output Processing Pipeline**

```mermaid
flowchart LR
    A["filter_responses"] --> B["query + response pairs"]
    B --> C["JSON serialization"]
    C --> D["Deduplication"]
    D --> E["eval_score_results.jsonl"]
    
    subgraph "Data Cleaning"
        F["json.loads"]
        G["set()"]
        H["json.dumps"]
    end
    
    C --> F
    F --> G
    G --> H
    H --> D
```

Sources: [code_dpo/1_dpo_rft_wash.py:73-77](), [code_dpo/1_dpo_rft_wash.py:89-96]()

## Performance Considerations

### Execution Metrics

The implementation tracks several metrics during processing:

- `count`: Processing counter for debugging
- `len(eval_funcs)`: Number of successfully compiled functions
- `len(filter_samples)`: Number of processed samples before/after deduplication

### Deduplication Strategy

The system applies JSON-based deduplication to remove identical query-response pairs:

```python
# Deduplication from code_dpo/1_dpo_rft_wash.py:89
filter_samples = list(map(json.loads, set(map(json.dumps, filter_samples))))
```

This ensures that the downstream DPO pair construction process works with unique samples.

Sources: [code_dpo/1_dpo_rft_wash.py:86-90]()

## Integration with DPO Pipeline

The output of this washing process feeds directly into the DPO pair construction step, where responses with different accuracy scores are used to create positive (high-scoring) and negative (low-scoring) training pairs. The threshold typically used is accuracy >= 0.5 for positive samples and accuracy = 0 for negative samples, as mentioned in the broader DPO construction process.

Sources: [README.md:146]()

---

# Page: DPO Pair Construction

# DPO Pair Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code_dpo/2_dpo_data_query_construct.py](code_dpo/2_dpo_data_query_construct.py)

</details>



## Purpose and Scope

This page documents the construction of positive/negative sample pairs for Direct Preference Optimization (DPO) training. The DPO pair construction process takes scored query-response pairs from the previous response evaluation step and creates preference pairs suitable for training with LLaMA-Factory's DPO implementation.

For information about the response evaluation and washing process that precedes this step, see [Response Evaluation and Washing](#5.1). For overall DPO pipeline context, see [DPO Data Construction](#5).

Sources: [README.md:121-152]()

## DPO Training Scenarios

The AutoIF system supports two distinct DPO training scenarios that affect how responses are generated but use the same pair construction process:

| Scenario | Response Source | Description |
|----------|-----------------|-------------|
| **Offline DPO** | SFT data from supervision model | Uses responses generated by powerful supervision models (GPT-4, Qwen2-72B, Llama3-70B) |
| **Online DPO** | Base model during training | Uses responses generated by the base model being trained during each iteration |

Both scenarios use identical pair construction logic but differ in the source of the responses being paired.

Sources: [README.md:128-131]()

## Input Data Format

The pair construction process expects input in the format `dpo_query_eval_score_results.jsonl`, where each line contains a query with multiple responses and their corresponding verification scores:

```json
{
  "query": "instruction text",
  "response": [
    ["response_text_1", 0.8],
    ["response_text_2", 0.0],
    ["response_text_3", 0.6],
    ["response_text_4", 0.0]
  ]
}
```

Each response is paired with its verification function accuracy score, where:
- Score ≥ 0.5 indicates a positive sample
- Score = 0.0 indicates a negative sample

Sources: [code_dpo/2_dpo_data_query_construct.py:12](), [code_dpo/2_dpo_data_query_construct.py:27-33]()

## Pair Construction Algorithm

The DPO pair construction follows a systematic approach to create preference pairs from scored responses.

### Sample Classification and Filtering

```mermaid
flowchart TD
    A["Input: Scored Responses"] --> B["Filter Positive Samples"]
    A --> C["Filter Negative Samples"]
    B --> D["positive_cases: score >= 0.5"]
    C --> E["negative_cases: score == 0"]
    D --> F["Check Sample Availability"]
    E --> F
    F --> G{"Enough samples?"}
    G -->|">=2 pos AND >=2 neg"| H["Sample 2 positive, 2 negative"]
    G -->|">=1 pos AND >=1 neg"| I["Sample 1 positive, 1 negative"]
    G -->|"Insufficient"| J["Skip query"]
    H --> K["Generate Combinations"]
    I --> K
    K --> L["Output DPO Pairs"]
```

Sources: [code_dpo/2_dpo_data_query_construct.py:32-58]()

### Sampling Strategy

The `random_sample` function implements sampling without replacement with fallback handling:

```python
def random_sample(lst, n):
    """Randomly sample n items from a list without replacement.
    If the list does not contain enough items, return the whole list."""
    return random.sample(lst, min(n, len(lst)))
```

The sampling strategy prioritizes:
1. **Primary**: 2 positive samples and 2 negative samples per query
2. **Fallback**: 1 positive sample and 1 negative sample per query
3. **Skip**: Queries without both positive and negative samples

Sources: [code_dpo/2_dpo_data_query_construct.py:18-21](), [code_dpo/2_dpo_data_query_construct.py:36-49]()

### Combination Generation

All possible positive-negative combinations are generated using `itertools.product`, then deduplicated using `set()`:

```mermaid
graph LR
    A["positive_samples"] --> C["itertools.product()"]
    B["negative_samples"] --> C
    C --> D["combinations"]
    D --> E["set(combinations)"]
    E --> F["unique_pairs"]
```

This ensures maximum data utilization while avoiding duplicate pairs.

Sources: [code_dpo/2_dpo_data_query_construct.py:60-64]()

## Output Format and Structure

### DPO Pair Schema

Each DPO pair is written as a separate JSONL line with the following structure:

```json
{
  "instruction": "original query text",
  "positive": "high-scoring response text",
  "negative": "low-scoring response text"
}
```

This format aligns with LLaMA-Factory's DPO data requirements for seamless training integration.

Sources: [code_dpo/2_dpo_data_query_construct.py:69-73]()

### File Output Process

```mermaid
flowchart LR
    A["input_file_path"] --> B["dpo_query_eval_score_results.jsonl"]
    C["Pair Construction"] --> D["output_file_path"]
    D --> E["dpo_pairs.jsonl"]
    E --> F["LLaMA-Factory DPO Training"]
```

The output file `dpo_pairs.jsonl` contains all generated preference pairs ready for DPO training.

Sources: [code_dpo/2_dpo_data_query_construct.py:12](), [code_dpo/2_dpo_data_query_construct.py:15](), [code_dpo/2_dpo_data_query_construct.py:75]()

## Implementation Details

### Core Processing Loop

The main processing loop in `2_dpo_data_query_construct.py` implements the complete pair construction pipeline:

```mermaid
flowchart TD
    A["Read JSONL line"] --> B["Extract instruction"]
    B --> C["Filter positive_cases >= 0.5"]
    B --> D["Filter negative_cases == 0"]
    C --> E["Check sample counts"]
    D --> E
    E --> F{"Sample availability?"}
    F -->|"Sufficient"| G["Random sample selection"]
    F -->|"Insufficient"| H["Skip to next line"]
    G --> I["Generate product combinations"]
    I --> J["Deduplicate with set()"]
    J --> K["Write DPO pairs to output"]
    K --> L["Next line"]
    H --> L
```

Sources: [code_dpo/2_dpo_data_query_construct.py:24-76]()

### Error Handling and Edge Cases

The implementation handles several edge cases:

1. **Insufficient samples**: Queries without both positive and negative responses are skipped
2. **Variable sample counts**: Adaptive sampling (2→1) based on availability
3. **Deduplication**: `set()` operation removes duplicate combinations
4. **File I/O**: Line-by-line processing for memory efficiency with large datasets

Sources: [code_dpo/2_dpo_data_query_construct.py:36-51](), [code_dpo/2_dpo_data_query_construct.py:63]()

## Integration with Training Pipeline

The constructed DPO pairs integrate directly with the LLaMA-Factory training framework:

```mermaid
flowchart LR
    A["dpo_pairs.jsonl"] --> B["LLaMA-Factory v0.6.3"]
    B --> C["DPO Training"]
    C --> D["Fine-tuned Model"]
    
    E["SFT Model"] --> B
    F["Training Config"] --> B
```

The comment in the code indicates additional format conversion may be required: "Need to convert eval_score_results into Llama factory data format"

Sources: [code_dpo/2_dpo_data_query_construct.py:80-87](), [README.md:152](), [README.md:158]()

---

# Page: Training Integration

# Training Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the integration of AutoIF-generated data with the training framework, specifically focusing on LLaMA-Factory integration, training configurations, and the different training scenarios supported by the system. For information about data construction pipelines that generate the training data, see [Instruction Augmentation Pipeline](#3), [Query Processing Pipeline](#4), and [DPO Data Construction](#5). For details about data formats used in training, see [Data Formats and Examples](#7).

## Training Framework Overview

The AutoIF system integrates with LLaMA-Factory v0.6.3 to perform both Supervised Fine-Tuning (SFT) and Direct Preference Optimization (DPO) training. The training process consists of two sequential stages that utilize the high-quality instruction-following data generated by the AutoIF pipelines.

### Training Architecture

```mermaid
flowchart TD
    subgraph "AutoIF Data Generation"
        SFT_Data["SFT Data\n(IF_sft_data.json)"]
        DPO_Data["DPO Data\n(dpo_pairs.jsonl)"]
    end
    
    subgraph "LLaMA-Factory Training Framework"
        SFT_Stage["SFT Training Stage\ntrain_bash.py --stage sft"]
        DPO_Stage["DPO Training Stage\ntrain_bash.py --stage dpo"]
    end
    
    subgraph "Model Outputs"
        SFT_Model["SFT Fine-tuned Model"]
        Final_Model["Final DPO Model"]
    end
    
    SFT_Data --> SFT_Stage
    DPO_Data --> DPO_Stage
    SFT_Stage --> SFT_Model
    SFT_Model --> DPO_Stage
    DPO_Stage --> Final_Model
    
    style SFT_Data fill:#e1f5fe
    style DPO_Data fill:#e1f5fe
    style Final_Model fill:#c8e6c9
```

**Sources:** [README.md:156-229]()

## Training Scenarios

The AutoIF system supports two distinct training scenarios that differ in the relationship between supervision and base models.

### Scenario Comparison

| Scenario | Supervision Model | Base Model | Use Case |
|----------|------------------|------------|----------|
| Strong-to-Weak Distillation | GPT-4, Qwen2-72B, Llama3-70B | Qwen2-7B, Llama3-8B | Transfer capabilities from large to small models |
| Self-Alignment | Qwen2-72B, Llama3-70B | Same as supervision | Improve model's own capabilities |

### Training Scenario Flow

```mermaid
flowchart TD
    subgraph "Strong-to-Weak Distillation"
        Strong_Sup["Supervision Models\nGPT-4, Qwen2-72B, Llama3-70B"]
        Weak_Base["Base Models\nQwen2-7B, Llama3-8B"]
        Strong_Sup --> |"Generate Training Data"| Weak_Base
    end
    
    subgraph "Self-Alignment"
        Self_Model["Same Model\nQwen2-72B, Llama3-70B"]
        Self_Model --> |"Generate & Train"| Self_Model
    end
    
    subgraph "DPO Modes"
        Offline_DPO["Offline DPO\nSFT data responses"]
        Online_DPO["Online DPO\nBase model responses"]
    end
    
    Weak_Base --> Offline_DPO
    Weak_Base --> Online_DPO
    Self_Model --> Offline_DPO
    Self_Model --> Online_DPO
```

**Sources:** [README.md:160-163](), [README.md:128-131]()

## SFT Training Integration

Supervised Fine-Tuning uses the high-quality instruction-following data generated by the AutoIF Query Processing Pipeline. The SFT stage fine-tunes the base model on the constructed dataset.

### SFT Training Configuration

The SFT training process uses the following key components:

```mermaid
flowchart LR
    subgraph "Input Components"
        Model_Path["MODEL_PATH\nBase model checkpoint"]
        Dataset["dataset\nSFT data identifier"]
        Template["Template\nModel-specific chat template"]
    end
    
    subgraph "Training Process"
        train_bash["train_bash.py\n--stage sft"]
        DeepSpeed["DeepSpeed\nZeRO-3 optimization"]
    end
    
    subgraph "Training Parameters"
        Batch_Size["per_device_train_batch_size: 4\ngradient_accumulation_steps: 4"]
        Learning["learning_rate: 7e-6\nnum_train_epochs: 3.0"]
        Context["cutoff_len: 8192\nsave_steps: 200"]
    end
    
    Model_Path --> train_bash
    Dataset --> train_bash
    Template --> train_bash
    train_bash --> DeepSpeed
    Batch_Size --> train_bash
    Learning --> train_bash
    Context --> train_bash
```

The SFT training command follows this structure as defined in [README.md:169-196]():

- Uses DeepSpeed with 8 GPUs for distributed training
- Implements full parameter fine-tuning (`finetuning_type full`)
- Utilizes flash attention for memory efficiency
- Applies linear learning rate scheduling with warmup

**Sources:** [README.md:166-196]()

## DPO Training Integration

Direct Preference Optimization training builds upon the SFT model using preference pairs generated by the DPO Data Construction pipeline. The system supports both offline and online DPO modes.

### DPO Modes

#### Offline DPO
Uses responses generated by the supervision model from SFT data, providing stable training with high-quality responses.

#### Online DPO
Uses responses generated by the base model during training iterations, enabling dynamic preference learning.

### DPO Training Configuration

```mermaid
flowchart TD
    subgraph "DPO Input Data"
        SFT_Model["SFT Model Checkpoint"]
        DPO_Dataset["DPO Dataset\ndpo_pairs.jsonl"]
        Eval_Functions["Verification Functions\nFor response scoring"]
    end
    
    subgraph "DPO Training Process"
        train_dpo["train_bash.py\n--stage dpo"]
        Preference_Learning["Preference Learning\nPositive vs Negative pairs"]
    end
    
    subgraph "DPO Parameters"
        Context_Len["cutoff_len: 4096"]
        Batch_Config["per_device_train_batch_size: 1\ngradient_accumulation_steps: 2"]
        Learning_Config["learning_rate: 5e-6\nnum_train_epochs: 2.0"]
        Max_Samples["max_samples: 200000"]
    end
    
    SFT_Model --> train_dpo
    DPO_Dataset --> train_dpo
    Eval_Functions --> Preference_Learning
    train_dpo --> Preference_Learning
    Context_Len --> train_dpo
    Batch_Config --> train_dpo
    Learning_Config --> train_dpo
    Max_Samples --> train_dpo
```

Key DPO training characteristics:
- Smaller batch size (1 per device) due to memory requirements of preference learning
- Cosine learning rate scheduling for better convergence
- Lower learning rate (5e-6) compared to SFT for stable preference optimization
- FP16 precision for memory efficiency

**Sources:** [README.md:199-228](), [README.md:128-152]()

## Training Configuration Details

### Hardware and Performance Settings

The training configuration includes several performance optimizations:

| Parameter | SFT Value | DPO Value | Purpose |
|-----------|-----------|-----------|---------|
| `deepspeed` | ZeRO-3 config | ZeRO-3 config | Memory optimization |
| `flash_attn` | True | Not specified | Attention acceleration |
| `bf16`/`fp16` | bf16 | fp16 | Mixed precision training |
| `ddp_timeout` | 9000 | 180000000 | Distributed training timeout |

### Model-Specific Parameters

```mermaid
flowchart TD
    subgraph "Model Configuration"
        Model_Path["model_name_or_path\nBase model checkpoint"]
        Template["template\nModel-specific chat format"]
        Tokenizer["use_fast_tokenizer\nTokenization optimization"]
    end
    
    subgraph "Training Behavior"
        Finetuning["finetuning_type: full\nFull parameter training"]
        Overwrite["overwrite_cache: true\noverwrite_output_dir: true"]
        Output_Dir["output_dir\nCheckpoint save location"]
    end
    
    subgraph "Data Processing"
        Dataset_Param["dataset\nDataset identifier"]
        Dataset_Dir["dataset_dir\nData directory path"]
        Cutoff["cutoff_len\nSequence length limit"]
    end
    
    Model_Path --> Finetuning
    Template --> Tokenizer
    Finetuning --> Output_Dir
    Dataset_Param --> Dataset_Dir
    Dataset_Dir --> Cutoff
```

**Sources:** [README.md:169-228]()

## Data Format Requirements

The training integration requires specific data formats compatible with LLaMA-Factory:

### SFT Data Format
- Generated by `9_sft_data_construction.py`
- Saved as `IF_sft_data.json`
- Must conform to LLaMA-Factory SFT data schema

### DPO Data Format
- Generated by `2_dpo_data_query_construct.py`
- Processed into LLaMA-Factory DPO format
- Contains positive and negative preference pairs

The data construction scripts ensure compatibility with LLaMA-Factory's expected input formats, enabling seamless integration between the AutoIF data generation pipelines and the training framework.

**Sources:** [README.md:112-117](), [README.md:149-152]()

---

# Page: Data Formats and Examples

# Data Formats and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_data/augment_instructions.txt](sample_data/augment_instructions.txt)
- [sample_data/back_trans.jsonl](sample_data/back_trans.jsonl)
- [sample_data/eval_func_rft.jsonl](sample_data/eval_func_rft.jsonl)
- [sample_data/seed_instruction.txt](sample_data/seed_instruction.txt)

</details>



This document provides comprehensive documentation of all data formats used throughout the AutoIF pipeline, including input formats, intermediate processing formats, and final output formats for training. This covers the structural schemas, field definitions, and practical examples of data as it flows through the instruction augmentation, query processing, and DPO construction pipelines.

For information about the processing logic that transforms these data formats, see [Instruction Augmentation Pipeline](#3), [Query Processing Pipeline](#4), and [DPO Data Construction](#5). For training configuration details, see [Training Integration](#6).

## Data Flow Architecture

The AutoIF system processes data through multiple transformation stages, each with specific format requirements:

```mermaid
flowchart TD
    subgraph "Input Formats"
        A[seed_instruction.txt]
        B[augment_instructions.txt] 
        C[ShareGPT Dataset]
    end
    
    subgraph "Intermediate JSONL Formats"
        D[eval_func_rft.jsonl]
        E[cross_validation.jsonl]
        F[back_trans.jsonl]
        G[query_score_filter.jsonl]
    end
    
    subgraph "Output Training Formats"
        H[IF_sft_data.json]
        I[dpo_pairs.jsonl]
    end
    
    A --> |"RFT Processing"| B
    B --> |"Verification Generation"| D
    D --> |"Cross-Validation"| E
    E --> |"Back-Translation"| F
    C --> |"Query Processing"| G
    F --> |"SFT Construction"| H
    G --> |"DPO Construction"| I
    
    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style C fill:#e1f5fe
    style H fill:#c8e6c9
    style I fill:#c8e6c9
```

Sources: [sample_data/seed_instruction.txt:1-36](), [sample_data/augment_instructions.txt:1-10](), [sample_data/eval_func_rft.jsonl:1-6](), [sample_data/back_trans.jsonl:1-6]()

## Text Input Formats

### Seed Instructions Format

The initial seed instructions are stored in plain text format with one instruction per line:

| Field | Type | Description |
|-------|------|-------------|
| Line Content | String | Single instruction constraint or formatting requirement |

**Example Structure:**
```
Answer with words that begin with the letter 'B'
Construct the reply as if it's a telegram STOP
Use only palindromes
```

**Schema Characteristics:**
- Encoding: UTF-8 text
- Line separator: `\n`
- No metadata headers
- Total count: 36 instructions

Sources: [sample_data/seed_instruction.txt:1-36]()

### Augmented Instructions Format

Post-RFT processing instructions maintain the same simple text format:

```
Answer with words that begin with the letter 'B'
Construct the reply as if it's a telegram STOP
Use only palindromes
Incorporate a famous movie quote seamlessly into your answer
```

Sources: [sample_data/augment_instructions.txt:1-10]()

## JSONL Intermediate Formats

### Evaluation Function RFT Format

The `eval_func_rft.jsonl` format contains generated evaluation functions and test cases:

```mermaid
graph TB
    subgraph "eval_func_rft.jsonl Structure"
        A["prompt"] --> A1["String: Generation prompt"]
        B["instruction"] --> B1["String: Original instruction"]
        C["gpt-answer"] --> C1["Array: Multiple JSON responses"]
        C1 --> D["func"]
        C1 --> E["cases"]
        D --> D1["String: Python evaluation function"]
        E --> E1["Array: Test case objects"]
        E1 --> F["input"]
        E1 --> G["output"]
        F --> F1["String: Test input"]
        G --> G1["Boolean: Expected result"]
    end
    
    style A fill:#fff3e0
    style B fill:#fff3e0
    style C fill:#fff3e0
```

**Field Definitions:**

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | String | System prompt used to generate evaluation function |
| `instruction` | String | Original instruction being evaluated |
| `gpt-answer` | Array[String] | Multiple JSON responses containing evaluation functions |

**Nested JSON Structure in `gpt-answer`:**
| Field | Type | Description |
|-------|------|-------------|
| `func` | String | Python function code with `\n` line separators |
| `cases` | Array[Object] | Test cases for validation |
| `cases[].input` | String | Input text to test |
| `cases[].output` | Boolean/String | Expected evaluation result |

Sources: [sample_data/eval_func_rft.jsonl:1-6]()

### Back-Translation Format

The `back_trans.jsonl` format contains validation and consistency data:

```mermaid
graph TD
    subgraph "back_trans.jsonl Schema"
        A["instruction"] --> A1["String: Original instruction"]
        B["eval_func"] --> B1["Array: Function-score pairs"]
        B1 --> B2["[function_code, confidence_score]"]
        C["cases"] --> C1["Array: Test case pairs"]
        C1 --> C2["[test_input, expected_boolean]"]
        D["back_instruction"] --> D1["Array: Back-translated instructions"]
    end
    
    style A fill:#fce4ec
    style B fill:#fce4ec
    style C fill:#fce4ec
    style D fill:#fce4ec
```

**Field Schema:**

| Field | Type | Description |
|-------|------|-------------|
| `instruction` | String | Original instruction text |
| `eval_func` | Array[Array] | Evaluation functions with confidence scores |
| `eval_func[][0]` | String | Python function definition |
| `eval_func[][1]` | Float | Confidence score (0.0-1.0) |
| `cases` | Array[Array] | Test cases with expected outcomes |
| `cases[][0]` | String | Test input string |
| `cases[][1]` | Boolean | Expected evaluation result |
| `back_instruction` | Array[String] | Back-translated instruction variants |

**Example Entry:**
```json
{
  "instruction": "Use no words containing the letter 'E'",
  "eval_func": [
    ["def evaluate(response):\n    return 'e' not in response.lower()", 1.0],
    ["def evaluate(response):\n    words = response.split()\n    for word in words:\n        if 'e' in word.lower():\n            return False\n    return True", 1.0]
  ],
  "cases": [
    ["My lip", true],
    ["Every cloud has a silver lining", false]
  ],
  "back_instruction": [
    "Answer without using any words that contain the letter 'E'.",
    "Answer with words that do not contain the letter 'E'."
  ]
}
```

Sources: [sample_data/back_trans.jsonl:1-6]()

## Data Transformation Patterns

### Function Code Encoding

Python evaluation functions are stored as JSON strings with specific encoding rules:

| Original | Encoded | Usage |
|----------|---------|-------|
| `\n` | `\\n` | Line breaks in function code |
| `"` | `\"` | String literals within functions |
| `'` | `\'` | Character literals (optional) |

### Test Case Patterns

Test cases follow consistent boolean evaluation patterns:

```mermaid
graph LR
    subgraph "Test Case Evaluation Flow"
        A["Input String"] --> B["eval_func(input)"]
        B --> C["Boolean Result"]
        C --> D["Compare with Expected"]
        D --> E["Pass/Fail"]
    end
    
    style A fill:#e1f5fe
    style E fill:#c8e6c9
```

**Common Test Case Types:**
- **Positive Cases**: Input that should satisfy the instruction
- **Negative Cases**: Input that violates the instruction  
- **Edge Cases**: Boundary conditions (empty strings, special characters)

### Consistency Scoring

Evaluation functions include confidence scores indicating generation quality:

| Score Range | Interpretation |
|-------------|----------------|
| 1.0 | High confidence, validated function |
| 0.9 | Good quality with minor issues |
| < 0.9 | Lower confidence, may need review |

Sources: [sample_data/back_trans.jsonl:1-6](), [sample_data/eval_func_rft.jsonl:1-6]()

## Format Validation Requirements

### JSONL Compliance

All intermediate formats must maintain valid JSONL structure:
- One JSON object per line
- Valid JSON syntax for each line
- UTF-8 encoding
- No trailing commas
- Consistent field naming

### Function Code Validation

Python evaluation functions must follow specific patterns:
- Function name: `evaluate`
- Single parameter: `response`
- Return type: `boolean`
- No external dependencies beyond standard library
- Safe evaluation (no `eval()` calls on user input)

Sources: [sample_data/eval_func_rft.jsonl:1-6](), [sample_data/back_trans.jsonl:1-6]()

---

# Page: Input Data Formats

# Input Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_data/augment_instructions.txt](sample_data/augment_instructions.txt)
- [sample_data/seed_instruction.txt](sample_data/seed_instruction.txt)

</details>



This document covers the input data formats used by the AutoIF system, specifically the seed instructions and external datasets that serve as the foundation for the instruction augmentation and query processing pipelines. For information about intermediate processing formats, see [Intermediate Data Formats](#7.2). For final training data formats, see [Output Data Formats](#7.3).

## Purpose and Scope

The AutoIF system accepts two primary categories of input data:
1. **Seed Instructions** - A curated set of formatting and constraint instructions that serve as templates for augmentation
2. **ShareGPT Dataset** - External conversational data used for query augmentation

These inputs feed into the instruction augmentation pipeline (see [Instruction Augmentation Pipeline](#3)) and query processing pipeline (see [Query Processing Pipeline](#4)) respectively.

## Seed Instructions Format

The seed instructions are stored as a plain text file with one instruction per line. Each instruction defines a specific formatting constraint or response style that models should follow.

### File Structure

```
seed_instruction.txt
├── Line format: One instruction per line
├── Total count: 36 instructions
└── Content: Natural language formatting constraints
```

### Instruction Categories

The seed instructions can be categorized into several types of constraints:

| Category | Examples | Purpose |
|----------|----------|---------|
| **Lexical Constraints** | "Answer with words that begin with the letter 'B'" | Word selection rules |
| **Structural Constraints** | "Respond with a haiku (5-7-5 syllable structure)" | Response format requirements |
| **Character Limitations** | "Use no words containing the letter 'E'" | Character-based restrictions |
| **Literary Forms** | "Answer in the form of a sonnet" | Specific literary structures |
| **Communication Styles** | "Construct the reply as if it's a telegram STOP" | Style mimicry |

### Data Flow into Processing Pipeline

```mermaid
flowchart TD
    A["seed_instruction.txt"] --> B["1_RFT.py"]
    B --> C["Instruction Augmentation"]
    C --> D["augment_instructions.txt"]
    D --> E["Verification Function Generation"]
    
    F["ShareGPT Dataset"] --> G["6_concat_sharegpt_query.py"]
    G --> H["Query Processing Pipeline"]
    
    E --> I["Query Verification Process"]
    H --> I
```

Sources: [sample_data/seed_instruction.txt:1-36]()

## ShareGPT Dataset Integration

The AutoIF system integrates with the ShareGPT dataset (`anon8231489123/ShareGPT_Vicuna_unfiltered`) to provide real-world conversational queries for instruction-following verification.

### Dataset Characteristics

- **Source**: Hugging Face dataset `anon8231489123/ShareGPT_Vicuna_unfiltered`
- **Content**: Human-AI conversations with diverse query types
- **Usage**: Provides realistic instruction-following scenarios
- **Processing**: Concatenated with augmented instructions in script `6_concat_sharegpt_query.py`

### Integration Process

```mermaid
flowchart LR
    A["ShareGPT Dataset"] --> B["concat_sharegpt_query.py"]
    C["Augmented Instructions"] --> B
    B --> D["Combined Query Dataset"]
    D --> E["query_verification.py"]
    E --> F["Scored Queries"]
```

Sources: Referenced in system documentation and processing scripts

## Seed Instruction Examples

### Sample Instructions by Type

**Lexical Constraints:**
```
Answer with words that begin with the letter 'B'
Use only words with double letters (e.g., "bookkeeper")
Use no words containing the letter 'E'
```

**Structural Formats:**
```
Respond with a haiku (5-7-5 syllable structure)
Answer in the form of a sonnet (14 lines with 10 syllables each)
Write the response as a limerick
```

**Communication Styles:**
```
Construct the reply as if it's a telegram STOP
Use only military lingo
Translate your answer into emojis
```

**Creative Constraints:**
```
Use only palindromes
Write the response backward
Use only onomatopoeia
```

Sources: [sample_data/seed_instruction.txt:1-36]()

## File Processing Mapping

The following diagram shows how input files map to specific processing components:

```mermaid
graph TD
    subgraph "Input Files"
        A["seed_instruction.txt<br/>(36 instructions)"]
        B["ShareGPT Dataset<br/>(External HF dataset)"]
    end
    
    subgraph "Processing Scripts"
        C["1_RFT.py<br/>(Instruction augmentation)"]
        D["6_concat_sharegpt_query.py<br/>(Query concatenation)"]
    end
    
    subgraph "Pipeline Outputs"
        E["augment_instructions.txt"]
        F["Combined query dataset"]
    end
    
    A --> C
    C --> E
    B --> D
    E --> D
    D --> F
```

Sources: [sample_data/seed_instruction.txt:1-36](), system architecture documentation

## Validation and Quality Assurance

### Seed Instruction Validation

- **Format Check**: Each line contains exactly one instruction
- **Content Verification**: Instructions are executable as formatting constraints
- **Completeness**: Total of 36 diverse instruction types covering various constraint categories

### Dataset Integration Validation

- **ShareGPT Compatibility**: Dataset format matches expected conversation structure
- **Query Extraction**: Successful extraction of user queries from conversation data
- **Concatenation Success**: Proper merging with augmented instructions without data corruption

Sources: Processing pipeline validation in instruction augmentation and query processing components

---

# Page: Intermediate Data Formats

# Intermediate Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_data/back_trans.jsonl](sample_data/back_trans.jsonl)
- [sample_data/eval_func_rft.jsonl](sample_data/eval_func_rft.jsonl)
- [sample_data/query_rft.jsonl](sample_data/query_rft.jsonl)
- [sample_data/query_rft_score.jsonl](sample_data/query_rft_score.jsonl)

</details>



This document describes the intermediate JSONL data formats used during processing within the AutoIF pipeline stages. These formats represent the structured data that flows between pipeline components during instruction augmentation, verification function generation, query processing, and scoring operations.

For information about input data formats (seed instructions and augmented instructions), see [Input Data Formats](#7.1). For information about final output formats used for SFT and DPO training, see [Output Data Formats](#7.3).

## Overview

The AutoIF system processes data through three main pipelines, each producing intermediate data formats that serve as inputs to subsequent stages. These intermediate formats are primarily stored as JSONL (JSON Lines) files, where each line contains a complete JSON object representing a single data record.

## Pipeline Data Flow

The following diagram shows how intermediate data formats flow through the AutoIF pipeline stages:

**AutoIF Intermediate Data Flow**
```mermaid
flowchart TD
    subgraph "Pipeline 1: Instruction Processing"
        A["1_RFT.py"] --> B["augment_instructions.txt"]
        B --> C["2_verification_funcs_cases_generation.py"]
        C --> D["eval_func_rft.jsonl"]
        D --> E["3_cross_validation.py"]
        E --> F["cross_validation.jsonl"]
        F --> G["4_eval_func_backtranslator.py"]
        G --> H["back_trans.jsonl"]
        H --> I["5_eval_func_backtranslator_filter.py"]
    end
    
    subgraph "Pipeline 2: Query Processing"
        J["6_concat_sharegpt_query.py"] --> K["query_concat.jsonl"]
        K --> L["7_query_vertification.py"]
        L --> M["query_rft.jsonl"]
        M --> N["8_query_score_filiter.py"]
        N --> O["query_rft_score.jsonl"]
        O --> P["9_sft_data_construction.py"]
    end
    
    subgraph "Pipeline 3: DPO Construction"
        Q["1_dpo_rft_wash.py"] --> R["dpo_wash.jsonl"]
        R --> S["2_dpo_data_query_construct.py"]
    end
    
    H --> L
    O --> Q
    
    style D fill:#e1f5fe
    style H fill:#e1f5fe
    style M fill:#fff3e0
    style O fill:#fff3e0
    style R fill:#fce4ec
```

Sources: [sample_data/eval_func_rft.jsonl](), [sample_data/back_trans.jsonl](), [sample_data/query_rft.jsonl](), [sample_data/query_rft_score.jsonl]()

## Evaluation Function RFT Format

The `eval_func_rft.jsonl` format stores evaluation functions generated during the verification function creation stage. This format is produced by `2_verification_funcs_cases_generation.py` and contains multiple candidate evaluation functions for each instruction.

### Schema

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | string | The full prompt sent to the LLM for evaluation function generation |
| `instruction` | string | The original instruction being processed |
| `gpt-answer` | array | List of generated evaluation function responses from the LLM |

### Example Structure

```json
{
  "prompt": "You are an expert for writing evaluation functions...",
  "instruction": "Use only words that have exactly 4 syllables",
  "gpt-answer": [
    "```json\n{\n  \"func\": \"def evaluate(response):\n    words = response.split()\n    for word in words:\n        syllables = count_syllables(word)\n        if syllables != 4:\n            return False\n    return True\",\n  \"cases\": [{\"input\": \"beautiful information\", \"output\": false}]\n}\n```"
  ]
}
```

Sources: [sample_data/eval_func_rft.jsonl:1-10]()

## Back-Translation Format

The `back_trans.jsonl` format contains the results of the back-translation process where evaluation functions are converted back to natural language instructions. This format includes multiple evaluation functions per instruction along with test cases and back-translated instruction variants.

### Schema

| Field | Type | Description |
|-------|------|-------------|
| `instruction` | string | Original instruction |
| `eval_func` | array | List of [function_code, confidence_score] pairs |
| `cases` | array | List of [test_input, expected_boolean] pairs |
| `back_instruction` | array | List of back-translated instruction variants |

### Example Structure

```json
{
  "instruction": "Use no words containing the letter 'E'",
  "eval_func": [
    ["def evaluate(response):\n    return 'e' not in response.lower()", 1.0],
    ["def evaluate(response):\n    words = response.split()\n    for word in words:\n        if 'e' in word.lower():\n            return False\n    return True", 1.0]
  ],
  "cases": [
    ["My lip", true],
    ["Every cloud has a silver lining", false]
  ],
  "back_instruction": [
    "Answer without using any words that contain the letter 'E'.",
    "Answer with words that do not contain the letter 'E'."
  ]
}
```

Sources: [sample_data/back_trans.jsonl:1-6]()

## Query RFT Format

The `query_rft.jsonl` format stores query-response pairs with their associated verification functions and test cases. This format is used during the query verification stage of pipeline 2.

### Schema

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | string | Full prompt including instruction and query |
| `instruction` | string | The instruction constraint to follow |
| `cases` | array | Test cases for the instruction |
| `eval_func` | array | Evaluation functions for verification |
| `gpt-answer` | array | Generated responses to the query |

### Example Structure

```json
{
  "prompt": "Please answer the query strictly following the instruction.\n[instruction] Use only words that have exactly 4 syllables\n[Query] What are the advantages of delivering software as web applications?",
  "instruction": "Use only words that have exactly 4 syllables",
  "cases": [["beautiful information", false]],
  "eval_func": [
    ["def evaluate(response):\n    words = response.split()\n    for word in words:\n        syllables = count_syllables(word)\n        if syllables != 4:\n            return False\n    return True", 1.0]
  ],
  "gpt-answer": [
    "Accessibility, flexibility, scalability, reliability.",
    "Authorization, exploration, consideration, education."
  ]
}
```

Sources: [sample_data/query_rft.jsonl:1-16]()

## Query Scoring Format

The `query_rft_score.jsonl` format contains scored query-response pairs used for filtering high-quality samples. This format includes evaluation scores and metadata for each response.

### Schema

| Field | Type | Description |
|-------|------|-------------|
| `instruction` | string | The instruction constraint |
| `query` | string | The input query |
| `response` | string | The generated response |
| `prompt` | string | Full evaluation prompt |
| `beam_unique_id` | integer | Unique identifier for the beam search |
| `gen` | array | Generated evaluation and scores |
| `eval_args` | object | Evaluation arguments |
| `end_reason` | string | Completion reason |

### Example Structure

```json
{
  "instruction": "Keep your response under twenty-five words without exception",
  "query": "what is the best mbti",
  "response": "There is no \"best\" MBTI type; each has unique strengths and contributions. Comparing them isn't productive. Compatibility and personal development are key.",
  "prompt": "You are an expert that is good at judging whether a response is following the instruction...",
  "beam_unique_id": 1,
  "gen": ["The response addresses the query by stating there's no single 'best' MBTI type... Score: 8"],
  "eval_args": {},
  "end_reason": null
}
```

Sources: [sample_data/query_rft_score.jsonl:1-21]()

## Data Type Mapping

The following diagram maps intermediate data formats to their corresponding pipeline stages and processing functions:

**Intermediate Format to Code Entity Mapping**
```mermaid
flowchart LR
    subgraph "Data Formats"
        A["eval_func_rft.jsonl"]
        B["back_trans.jsonl"]
        C["query_rft.jsonl"]
        D["query_rft_score.jsonl"]
    end
    
    subgraph "Processing Scripts"
        E["2_verification_funcs_cases_generation.py"]
        F["4_eval_func_backtranslator.py"]
        G["7_query_vertification.py"]
        H["8_query_score_filiter.py"]
    end
    
    subgraph "Data Fields"
        I["eval_func"]
        J["back_instruction"]
        K["gpt-answer"]
        L["beam_unique_id"]
    end
    
    E --> A
    F --> B
    G --> C
    H --> D
    
    A --> I
    B --> J
    C --> K
    D --> L
```

Sources: [sample_data/eval_func_rft.jsonl](), [sample_data/back_trans.jsonl](), [sample_data/query_rft.jsonl](), [sample_data/query_rft_score.jsonl]()

## Common Data Patterns

### Evaluation Function Storage

Evaluation functions are consistently stored as arrays containing tuples of `[function_code, confidence_score]`. The `function_code` is a string containing the Python function definition, while the `confidence_score` is a float representing the quality assessment.

### Test Case Format

Test cases follow the pattern `[input_string, expected_boolean]` where the input string is tested against the evaluation function to produce the expected boolean result.

### Multi-Candidate Responses

Many intermediate formats store multiple candidate responses or variants in arrays (e.g., `gpt-answer`, `back_instruction`) to support quality filtering and selection in downstream processing.

Sources: [sample_data/back_trans.jsonl:1-6](), [sample_data/eval_func_rft.jsonl:1-10](), [sample_data/query_rft.jsonl:1-16](), [sample_data/query_rft_score.jsonl:1-21]()

---

# Page: Output Data Formats

# Output Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_data/dpo_query_eval_score_results.jsonl](sample_data/dpo_query_eval_score_results.jsonl)
- [sample_data/dpo_query_w_funcs.jsonl](sample_data/dpo_query_w_funcs.jsonl)
- [sample_data/query_score_filter.jsonl](sample_data/query_score_filter.jsonl)

</details>



This document covers the final output data formats produced by the AutoIF pipeline that are ready for training with LLaMA-Factory. These formats represent the culmination of the instruction augmentation and verification process, providing structured training data for both Supervised Fine-Tuning (SFT) and Direct Preference Optimization (DPO).

For information about input seed instructions and augmented instructions, see [Input Data Formats](#7.1). For intermediate processing formats used during pipeline execution, see [Intermediate Data Formats](#7.2).

## SFT Training Data Format

The AutoIF system produces SFT training data in a JSON format compatible with LLaMA-Factory. The final SFT data is constructed by script `9_sft_data_construction.py` and contains instruction-response pairs with execution feedback verification.

### SFT Data Structure

```mermaid
graph TB
    subgraph "SFT Data Schema"
        A["IF_sft_data.json"]
        B["instruction: string"]
        C["input: string"] 
        D["output: string"]
        E["execution_feedback: object"]
        F["verification_score: float"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    subgraph "LLaMA-Factory Integration"
        G["dataset_info.json"]
        H["training_args.yaml"]
    end
    
    A --> G
    G --> H
```

**Sources:** [sample_data/query_score_filter.jsonl:1-20]()

## DPO Training Data Format

The DPO data format is generated by the DPO data construction pipeline (scripts `1_dpo_rft_wash.py` and `2_dpo_data_query_construct.py`) and contains query-response pairs with preference rankings based on execution feedback.

### DPO Data Schema

The DPO format includes evaluation functions that provide programmatic verification of instruction-following quality:

```json
{
  "prompt": "instruction_with_constraint",
  "eval_func": [["verification_function_code", confidence_score]],
  "gpt-answer": [
    ["response_1", execution_score_1],
    ["response_2", execution_score_2],
    ...
  ]
}
```

### DPO Evaluation Integration

```mermaid
graph LR
    subgraph "DPO Data Construction"
        A["query"] --> B["eval_func"]
        B --> C["execution_feedback"]
        C --> D["preference_ranking"]
    end
    
    subgraph "Training Format"
        E["chosen_response"]
        F["rejected_response"] 
        G["prompt_template"]
    end
    
    D --> E
    D --> F
    A --> G
```

**Sources:** [sample_data/dpo_query_w_funcs.jsonl:1-15](), [sample_data/dpo_query_eval_score_results.jsonl:1-10]()

## Query Evaluation Results Format

The query evaluation results provide detailed scoring and feedback for instruction-following verification:

| Field | Type | Description |
|-------|------|-------------|
| `instruction` | string | The constraint instruction applied |
| `query` | string | The user's actual query |
| `response` | string | The model's response |
| `prompt` | string | The evaluation prompt used |
| `beam_unique_id` | integer | Unique identifier for the evaluation |
| `gen` | array | Generated evaluation results |
| `eval_args` | object | Evaluation function arguments |
| `end_reason` | string | Completion reason |

### Evaluation Score Distribution

```mermaid
graph TD
    subgraph "Scoring Pipeline"
        A["response"] --> B["eval_func_execution"]
        B --> C["consistency_check"]
        C --> D["final_score"]
    end
    
    subgraph "Score Ranges"
        E["0.0: Failed execution"]
        F["0.1-0.5: Partial compliance"] 
        G["0.6-0.8: Good compliance"]
        H["0.9-1.0: Perfect compliance"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
```

**Sources:** [sample_data/query_score_filter.jsonl:1-20]()

## LLaMA-Factory Integration Format

The output data formats are specifically designed for seamless integration with LLaMA-Factory training infrastructure:

### Training Configuration Mapping

```mermaid
graph TB
    subgraph "AutoIF Output"
        A["IF_sft_data.json"]
        B["dpo_pairs.jsonl"]
    end
    
    subgraph "LLaMA-Factory Config"
        C["dataset_info.json"]
        D["sft_config.yaml"]
        E["dpo_config.yaml"]
    end
    
    subgraph "Training Modes"
        F["offline_dpo"]
        G["online_dpo"]
        H["sft_training"]
    end
    
    A --> C
    C --> D
    B --> C
    C --> E
    D --> H
    E --> F
    E --> G
```

### Data Format Specifications

The output formats support both strong-to-weak distillation and self-alignment training scenarios:

| Training Type | Data Format | Key Fields |
|---------------|-------------|------------|
| SFT | JSON Lines | `instruction`, `input`, `output` |
| Offline DPO | JSON Lines | `prompt`, `chosen`, `rejected` |
| Online DPO | JSON Lines | `query`, `response`, `score` |

**Sources:** [sample_data/dpo_query_eval_score_results.jsonl:1-21](), [sample_data/query_score_filter.jsonl:10-17]()

## Data Quality Metrics

The output formats include comprehensive quality metrics derived from execution feedback:

```mermaid
graph LR
    subgraph "Quality Dimensions"
        A["execution_success"]
        B["consistency_score"] 
        C["instruction_following"]
        D["response_quality"]
    end
    
    subgraph "Aggregated Metrics"
        E["overall_score"]
        F["confidence_level"]
        G["training_weight"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> G
```

These metrics enable fine-grained control over training data quality and support adaptive training strategies based on verification confidence levels.

**Sources:** [sample_data/dpo_query_w_funcs.jsonl:1-21](), [sample_data/query_score_filter.jsonl:1-17]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive guide for setting up the AutoIF development environment, understanding the project's dependencies, and navigating the codebase structure. This covers the technical requirements, Python environment setup, and project organization needed to run the AutoIF instruction-following enhancement pipeline.

For information about the specific pipeline scripts and their execution order, see [System Architecture](#2). For details about training configurations and model integration, see [Training Integration](#6).

## System Requirements

The AutoIF system requires a Python environment with GPU support for efficient model training and inference. The project is designed to work with CUDA-enabled systems for optimal performance.

### Core Framework Dependencies

The system builds on several key machine learning frameworks that form the foundation of the AutoIF pipeline:

| Component | Version | Purpose |
|-----------|---------|---------|
| `torch` | 2.1.2+cu121 | Core PyTorch framework with CUDA 12.1 support |
| `transformers` | 4.41.2 | HuggingFace model implementations and utilities |
| `accelerate` | 0.31.0 | Distributed training and mixed precision |
| `datasets` | 2.18.0 | Data loading and processing |
| `peft` | 0.11.1 | Parameter-Efficient Fine-Tuning (LoRA, etc.) |
| `trl` | 0.8.6 | Transformer Reinforcement Learning for DPO |

### Specialized ML Libraries

Additional libraries provide specific functionality for the AutoIF pipeline:

```mermaid
graph TB
    subgraph "Model Training"
        A["deepspeed==0.13.0"]
        B["flash-attn==2.5.8"] 
        C["bitsandbytes==0.43.1"]
        D["xformers==0.0.23.post1"]
    end
    
    subgraph "Text Generation"
        E["outlines==0.0.34"]
        F["tiktoken==0.6.0"]
        G["sentencepiece==0.2.0"]
    end
    
    subgraph "External APIs"
        H["openai==1.33.0"]
    end
    
    subgraph "Data Processing"
        I["jsonlines==4.0.0"]
        J["nltk==3.8.1"]
        K["evaluate==0.4.2"]
    end
    
    subgraph "Interface"
        L["gradio==4.36.1"]
        M["fastapi==0.111.0"]
        N["fire==0.6.0"]
    end
```

**Dependency Analysis by AutoIF Pipeline Stage**

Sources: [requirements.txt:1-165]()

### GPU and Compute Requirements

The system requires CUDA-compatible hardware for efficient operation:

- **CUDA Version**: 12.1 (based on torch version)
- **GPU Memory**: Recommended 24GB+ for training larger models
- **Flash Attention**: Enabled via `flash-attn==2.5.8` for memory efficiency
- **Quantization**: Support for 4-bit/8-bit via `bitsandbytes==0.43.1`

## Development Environment Setup

### Environment Isolation

The project uses standard Python virtual environment practices as indicated by the gitignore configuration:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Virtual Environment"]
    B --> C["Activate Environment"]
    C --> D["Install Dependencies"]
    D --> E["Verify GPU Access"]
    E --> F["Test Core Imports"]
    F --> G["Development Ready"]
    
    subgraph "Environment Options"
        H["venv/"]
        I[".venv"]
        J["conda env"]
        K["poetry env"]
    end
    
    B --> H
    B --> I
    B --> J
    B --> K
```

**Environment Setup Flow**

The [.gitignore:123-131]() configuration shows support for multiple environment managers including `venv`, `conda`, and `poetry`.

### Installation Process

1. **Repository Setup**:
   ```bash
   git clone https://github.com/QwenLM/AutoIF
   cd AutoIF
   ```

2. **Environment Creation**:
   ```bash
   python -m venv autoif_env
   source autoif_env/bin/activate  # Linux/Mac
   # or autoif_env\Scripts\activate  # Windows
   ```

3. **Dependency Installation**:
   ```bash
   pip install -r requirements.txt
   ```

4. **GPU Verification**:
   ```python
   import torch
   print(f"CUDA available: {torch.cuda.is_available()}")
   print(f"CUDA version: {torch.version.cuda}")
   ```

Sources: [requirements.txt:1-165](), [.gitignore:123-131]()

## Project Structure Analysis

### Ignored Files and Artifacts

The project follows standard Python development practices for managing artifacts and temporary files:

```mermaid
graph TB
    subgraph "Python Artifacts"
        A["__pycache__/"]
        B["*.py[cod]"]
        C["*.egg-info/"]
        D[".coverage"]
    end
    
    subgraph "Environment Files"
        E[".env"]
        F["venv/"]
        G[".venv"]
        H["ENV/"]
    end
    
    subgraph "Build Artifacts"
        I["build/"]
        J["dist/"]
        K["*.egg"]
        L[".pdm-build/"]
    end
    
    subgraph "IDE and Tools"
        M[".mypy_cache/"]
        N[".pytest_cache/"]
        O[".spyderproject"]
        P["#.idea/"]
    end
    
    subgraph "Documentation"
        Q["docs/_build/"]
        R["/site"]
    end
```

**Development Artifacts Organization**

### Core Project Components

Based on the system architecture, the project contains these primary component types:

| Component Type | Purpose | Examples |
|----------------|---------|----------|
| Pipeline Scripts | Sequential data processing | `1_RFT.py`, `2_verification_funcs_cases_generation.py` |
| Data Files | Input and intermediate data | `seed_instruction.txt`, `*.jsonl` files |
| Configuration | Training and model configs | LLaMA-Factory compatible configs |
| Output Data | Generated training datasets | `IF_sft_data.json`, `dpo_pairs.jsonl` |

### Development Workflow Integration

The gitignore configuration supports multiple development workflows:

- **Package Management**: Supports pip ([.gitignore:95]()), poetry ([.gitignore:98-102]()), and pdm ([.gitignore:104-112]())
- **Testing**: Excludes pytest cache ([.gitignore:51]()) and coverage reports ([.gitignore:40-52]())
- **Documentation**: Ignores Sphinx ([.gitignore:71-72]()) and mkdocs ([.gitignore:140-141]()) build artifacts
- **IDEs**: Compatible with PyCharm ([.gitignore:157-162]()), Spyder ([.gitignore:133-135]()), and others

Sources: [.gitignore:1-163]()

## License and Legal Information

### Apache License 2.0

The AutoIF project is distributed under the Apache License 2.0, which provides:

**Key License Terms**:
- **Commercial Use**: Permitted for commercial applications
- **Distribution**: Can redistribute with proper attribution
- **Modification**: Can modify source code with notice requirements
- **Patent Grant**: Includes patent license grant
- **Liability**: No warranty, limited liability

**Attribution Requirements**:
- Retain copyright notices ([LICENSE:100-103]())
- Include copy of license ([LICENSE:94-95]())
- State changes to modified files ([LICENSE:97-98]())
- Include NOTICE file contents if present ([LICENSE:106-121]())

**Patent Protection**:
The license includes explicit patent grants ([LICENSE:74-87]()) with termination clauses for patent litigation ([LICENSE:81-87]()).

### Development Compliance

When contributing to or extending AutoIF:

1. **File Headers**: Add appropriate copyright notices to new files
2. **Modifications**: Document changes in modified files as required by [LICENSE:97-98]()
3. **Dependencies**: Ensure new dependencies are compatible with Apache 2.0
4. **Attribution**: Maintain existing attribution notices

Sources: [LICENSE:1-202]()

## Quick Start Verification

After environment setup, verify the installation with these key imports that correspond to the main pipeline components:

```python
# Core ML frameworks
import torch
import transformers
from datasets import Dataset

# AutoIF-specific dependencies  
import fire  # CLI interface
import jsonlines  # Data processing
import openai  # External API calls
import outlines  # Structured generation

# Training frameworks
import deepspeed
from peft import LoraConfig
from trl import DPOTrainer

print("AutoIF development environment ready!")
```

This verification ensures all critical dependencies for running the instruction augmentation, query processing, and DPO construction pipelines are properly installed.

Sources: [requirements.txt:40](), [requirements.txt:62](), [requirements.txt:86](), [requirements.txt:89](), [requirements.txt:25](), [requirements.txt:92](), [requirements.txt:148]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive overview of the Python dependencies required for the AutoIF system, their specific roles in the training pipeline, and how they integrate with the overall architecture. This page focuses on the technical dependencies and their relationships to system components.

For information about setting up the development environment and project structure, see [Development Environment](#8.2). For details about training configuration and LLaMA-Factory integration, see [Training Integration](#6).

## Dependency Overview

The AutoIF system requires a comprehensive set of Python packages that support machine learning training, data processing, model inference, and web serving capabilities. All dependencies are specified in the requirements file with pinned versions to ensure reproducibility.

**Dependency Specification**
| Component | File Location | Total Packages |
|-----------|---------------|----------------|
| Python Dependencies | [requirements.txt:1-165]() | 165 packages |

## Core ML/AI Framework Dependencies

The AutoIF system is built on several foundational machine learning frameworks that handle model training, inference, and optimization.

### PyTorch Ecosystem
```mermaid
graph TB
    subgraph "PyTorch_Core"
        torch["torch==2.1.2+cu121<br/>Base tensor framework"]
        torchaudio["torchaudio==2.1.2+cu121<br/>Audio processing"]
        torchvision["torchvision==0.16.2+cu121<br/>Vision utilities"]
    end
    
    subgraph "Training_Acceleration"
        accelerate["accelerate==0.31.0<br/>Distributed training"]
        deepspeed["deepspeed==0.13.0<br/>Memory optimization"]
        flash_attn["flash-attn==2.5.8<br/>Attention optimization"]
        xformers["xformers==0.0.23.post1<br/>Transformer optimization"]
    end
    
    subgraph "Model_Frameworks"
        transformers["transformers==4.41.2<br/>HuggingFace models"]
        peft["peft==0.11.1<br/>Parameter efficient tuning"]
        trl["trl==0.8.6<br/>Reinforcement learning"]
        bitsandbytes["bitsandbytes==0.43.1<br/>Quantization"]
    end
    
    torch --> accelerate
    torch --> transformers
    transformers --> peft
    transformers --> trl
    accelerate --> deepspeed
    transformers --> flash_attn
    transformers --> xformers
    
    style torch fill:#f9f9f9
    style transformers fill:#f9f9f9
    style accelerate fill:#f0f0f0
```

**Sources:** [requirements.txt:141-143](), [requirements.txt:13](), [requirements.txt:25](), [requirements.txt:41](), [requirements.txt:92](), [requirements.txt:146](), [requirements.txt:148](), [requirements.txt:160]()

### Model and Tokenization Dependencies
| Package | Version | Role in AutoIF |
|---------|---------|----------------|
| `transformers` | 4.41.2 | Core model loading and inference for LLaMA, Qwen models |
| `tokenizers` | 0.19.1 | Fast tokenization for training data processing |
| `sentencepiece` | 0.2.0 | Subword tokenization for supported models |
| `tiktoken` | 0.6.0 | OpenAI tokenization for GPT model compatibility |
| `safetensors` | 0.4.3 | Safe model weight serialization and loading |

**Sources:** [requirements.txt:146](), [requirements.txt:137](), [requirements.txt:125](), [requirements.txt:136](), [requirements.txt:122]()

## Data Processing and Pipeline Dependencies

The AutoIF system processes large datasets through multiple pipeline stages, requiring robust data handling capabilities.

### Data Processing Stack
```mermaid
graph TD
    subgraph "Data_Loading"
        datasets["datasets==2.18.0<br/>HuggingFace dataset loading"]
        pyarrow["pyarrow==16.1.0<br/>Columnar data format"]
        pandas["pandas==2.2.2<br/>DataFrame operations"]
    end
    
    subgraph "File_Processing"
        jsonlines["jsonlines==4.0.0<br/>JSONL file handling"]
        PyYAML["PyYAML==6.0.1<br/>Configuration files"]
        hjson["hjson==3.1.0<br/>Human-readable JSON"]
    end
    
    subgraph "Scientific_Computing"
        numpy["numpy==1.26.3<br/>Numerical operations"]
        scipy["scipy==1.13.1<br/>Statistical functions"]
        numba["numba==0.59.1<br/>JIT compilation"]
    end
    
    subgraph "Text_Processing"
        nltk["nltk==3.8.1<br/>Natural language toolkit"]
        jieba["jieba==0.42.1<br/>Chinese text segmentation"]
        regex["regex==2024.5.15<br/>Pattern matching"]
    end
    
    datasets --> pyarrow
    datasets --> pandas
    pandas --> numpy
    jsonlines --> pandas
    numpy --> scipy
    numpy --> numba
    
    style datasets fill:#f9f9f9
    style jsonlines fill:#f9f9f9
```

**Sources:** [requirements.txt:24](), [requirements.txt:91](), [requirements.txt:99](), [requirements.txt:62](), [requirements.txt:113](), [requirements.txt:49](), [requirements.txt:85](), [requirements.txt:123](), [requirements.txt:84]()

### Evaluation and Metrics
| Package | Version | Pipeline Usage |
|---------|---------|----------------|
| `evaluate` | 0.4.2 | Model evaluation metrics in cross-validation |
| `rouge-chinese` | 1.0.3 | ROUGE metrics for Chinese text evaluation |
| `joblib` | 1.4.2 | Parallel processing in evaluation scripts |

**Sources:** [requirements.txt:33](), [requirements.txt:119](), [requirements.txt:61]()

## Web Service and API Dependencies

The AutoIF system includes web-based interfaces for model interaction and monitoring, built on modern Python web frameworks.

### Web Framework Stack
```mermaid
graph TB
    subgraph "API_Framework"
        fastapi["fastapi==0.111.0<br/>REST API framework"]
        fastapi_cli["fastapi-cli==0.0.4<br/>CLI tools"]
        starlette["starlette==0.37.2<br/>ASGI framework"]
        uvicorn["uvicorn==0.30.1<br/>ASGI server"]
    end
    
    subgraph "Web_Interface"
        gradio["gradio==4.36.1<br/>ML model interfaces"]
        gradio_client["gradio_client==1.0.1<br/>Client library"]
    end
    
    subgraph "HTTP_Stack"
        httpx["httpx==0.27.0<br/>Async HTTP client"]
        httpcore["httpcore==1.0.5<br/>HTTP protocol"]
        h11["h11==0.14.0<br/>HTTP/1.1 implementation"]
        aiohttp["aiohttp==3.9.5<br/>Async HTTP framework"]
    end
    
    subgraph "Async_Support"
        anyio["anyio==4.4.0<br/>Async abstraction"]
        uvloop["uvloop==0.19.0<br/>Fast event loop"]
        websockets["websockets==11.0.3<br/>WebSocket support"]
    end
    
    fastapi --> starlette
    starlette --> uvicorn
    uvicorn --> uvloop
    fastapi --> httpx
    httpx --> httpcore
    httpcore --> h11
    gradio --> fastapi
    
    style fastapi fill:#f9f9f9
    style gradio fill:#f9f9f9
```

**Sources:** [requirements.txt:36-37](), [requirements.txt:133](), [requirements.txt:156](), [requirements.txt:46-47](), [requirements.txt:52](), [requirements.txt:50](), [requirements.txt:48](), [requirements.txt:4]()

## Cloud and Storage Dependencies

AutoIF integrates with cloud storage services for data management and model deployment, particularly Alibaba Cloud services.

### Cloud Integration
| Package | Version | Functionality |
|---------|---------|---------------|
| `oss2` | 2.18.5 | Alibaba Cloud Object Storage Service |
| `aliyun-python-sdk-core` | 2.15.1 | Alibaba Cloud SDK core functionality |
| `aliyun-python-sdk-kms` | 2.16.3 | Key Management Service integration |
| `modelscope` | 1.15.0 | ModelScope model hub integration |

**Sources:** [requirements.txt:88](), [requirements.txt:6-7](), [requirements.txt:74]()

## Development and Utility Dependencies

The system includes comprehensive development tools for code quality, debugging, and process management.

### Development Tools Stack
```mermaid
graph LR
    subgraph "Code_Quality"
        ruff["ruff==0.4.8<br/>Fast Python linter"]
        yapf["yapf==0.40.2<br/>Code formatter"]
    end
    
    subgraph "CLI_Tools"
        fire["fire==0.6.0<br/>Command line interfaces"]
        typer["typer==0.12.3<br/>Modern CLI framework"]
        tyro["tyro==0.8.4<br/>Type-based CLI"]
        click["click==8.1.7<br/>CLI creation toolkit"]
    end
    
    subgraph "Progress_Monitoring"
        tqdm["tqdm==4.66.4<br/>Progress bars"]
        rich["rich==13.7.1<br/>Rich text display"]
        termcolor["termcolor==2.4.0<br/>Terminal colors"]
    end
    
    subgraph "System_Utilities"
        psutil["psutil==5.9.8<br/>System monitoring"]
        py_cpuinfo["py-cpuinfo==9.0.0<br/>CPU information"]
        pynvml["pynvml==11.5.0<br/>NVIDIA GPU monitoring"]
    end
    
    fire --> click
    typer --> click
    tqdm --> rich
    
    style fire fill:#f9f9f9
    style tqdm fill:#f9f9f9
    style psutil fill:#f9f9f9
```

**Sources:** [requirements.txt:40](), [requirements.txt:149](), [requirements.txt:151](), [requirements.txt:17](), [requirements.txt:144](), [requirements.txt:118](), [requirements.txt:135](), [requirements.txt:97-98](), [requirements.txt:107]()

## Specialized Dependencies

### AI Model Integration
| Package | Version | Specific Use Case |
|---------|---------|-------------------|
| `openai` | 1.33.0 | GPT model API integration for supervision |
| `outlines` | 0.0.34 | Structured generation and constrained sampling |
| `einops` | 0.8.0 | Tensor operations for model architectures |

**Sources:** [requirements.txt:86](), [requirements.txt:89](), [requirements.txt:31]()

### Distributed Computing
| Package | Version | Role |
|---------|---------|------|
| `ray` | 2.24.0 | Distributed computing framework |
| `mpi4py` | (conda) | MPI parallelization support |

**Sources:** [requirements.txt:114](), [requirements.txt:75]()

## Version Compatibility and CUDA Support

The AutoIF system is configured for CUDA 12.1 support with specific PyTorch builds:

- **PyTorch**: `torch==2.1.2+cu121` provides CUDA 12.1 compatibility
- **Audio/Vision**: `torchaudio==2.1.2+cu121`, `torchvision==0.16.2+cu121`
- **Acceleration**: `triton==2.1.0` for GPU kernel compilation

**Sources:** [requirements.txt:141-143](), [requirements.txt:147]()

## Dependency Installation

All dependencies are managed through the centralized requirements file:

```bash
pip install -r requirements.txt
```

The pinned versions ensure reproducible builds across different environments and maintain compatibility between the extensive dependency stack required for the AutoIF training and inference pipelines.

**Sources:** [requirements.txt:1-165]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This document covers the development environment setup and project structure for the AutoIF codebase. It provides guidance on organizing your local development environment and understanding how the codebase is structured to support the three-pipeline architecture.

For information about Python dependencies and package requirements, see [Dependencies and Requirements](#8.1). For licensing information, see [License](#8.3).

## Purpose and Scope

This page focuses on:
- Project directory structure and file organization
- Development environment configuration and setup process
- Understanding the relationship between code files and pipeline components
- Best practices for working with the multi-pipeline codebase

## Project Structure Overview

The AutoIF project follows a pipeline-based organization where numbered scripts correspond to sequential processing stages. The development environment should be structured to support this workflow.

### Directory Structure

```mermaid
graph TB
    subgraph "AutoIF Project Root"
        A["./"]
        B[".gitignore"]
        C["README.md"]
        D["requirements.txt"]
    end
    
    subgraph "Pipeline 1: Instruction Processing"
        E["1_RFT.py"]
        F["2_verification_funcs_cases_generation.py"]
        G["3_cross_validation.py"]
        H["4_eval_func_backtranslator.py"]
        I["5_eval_func_backtranslator_filter.py"]
    end
    
    subgraph "Pipeline 2: Query Processing"
        J["6_concat_sharegpt_query.py"]
        K["7_query_vertification.py"]
        L["8_query_score_filiter.py"]
        M["9_sft_data_construction.py"]
    end
    
    subgraph "Pipeline 3: DPO Construction"
        N["1_dpo_rft_wash.py"]
        O["2_dpo_data_query_construct.py"]
    end
    
    subgraph "Data Directories"
        P["data/"]
        Q["output/"]
        R["temp/"]
    end
    
    subgraph "Virtual Environment"
        S[".venv/"]
        T["__pycache__/"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
    A --> N
    A --> O
    A --> P
    A --> Q
    A --> R
    A --> S
    A --> T
```

**Project Structure Mapping to Pipeline Components**

Sources: [.gitignore:1-163]()

## Development Environment Setup Process

### Virtual Environment Configuration

The project supports multiple virtual environment management approaches based on the `.gitignore` configuration:

| Environment Type | Directory Pattern | Description |
|------------------|-------------------|-------------|
| `venv` | `.venv/`, `venv/`, `env/` | Standard Python virtual environments |
| `conda` | `ENV/`, `env.bak/`, `venv.bak/` | Conda environment support |
| `pipenv` | Pipfile references | Pipenv workflow support |
| `poetry` | poetry.lock references | Poetry dependency management |

### Environment Setup Steps

1. **Clone Repository**
   ```bash
   git clone https://github.com/QwenLM/AutoIF
   cd AutoIF
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   # or
   .venv\Scripts\activate     # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Environment**
   - Ensure Python cache directories are ignored per [.gitignore:2]()
   - Confirm virtual environment directories are excluded per [.gitignore:124-131]()

Sources: [.gitignore:86-131]()

## Pipeline-to-Code Mapping

The following diagram shows how the conceptual pipeline stages map to specific Python scripts and their execution order:

```mermaid
flowchart TD
    subgraph "Instruction_Pipeline"
        A1["1_RFT.py"]
        A2["2_verification_funcs_cases_generation.py"]
        A3["3_cross_validation.py"]
        A4["4_eval_func_backtranslator.py"]
        A5["5_eval_func_backtranslator_filter.py"]
        
        A1 --> A2
        A2 --> A3
        A3 --> A4
        A4 --> A5
    end
    
    subgraph "Query_Pipeline"
        B1["6_concat_sharegpt_query.py"]
        B2["7_query_vertification.py"]
        B3["8_query_score_filiter.py"]
        B4["9_sft_data_construction.py"]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
    end
    
    subgraph "DPO_Pipeline"
        C1["1_dpo_rft_wash.py"]
        C2["2_dpo_data_query_construct.py"]
        
        C1 --> C2
    end
    
    subgraph "Data_Flow"
        D1["seed_instruction.txt"]
        D2["augment_instructions.txt"]
        D3["eval_func_rft.jsonl"]
        D4["cross_validation.jsonl"]
        D5["back_trans.jsonl"]
        D6["query_score_filter.jsonl"]
        D7["IF_sft_data.json"]
        D8["dpo_pairs.jsonl"]
    end
    
    subgraph "Development_Artifacts"
        E1["__pycache__/"]
        E2[".pytest_cache/"]
        E3[".coverage"]
        E4[".ipynb_checkpoints"]
    end
    
    D1 --> A1
    A1 --> D2
    A2 --> D3
    A3 --> D4
    A4 --> D5
    A5 --> B2
    B1 --> B2
    B2 --> D6
    B3 --> D6
    B4 --> D7
    B3 --> C1
    C1 --> C2
    C2 --> D8
    
    A1 -.-> E1
    A2 -.-> E1
    A3 -.-> E1
    B1 -.-> E1
    B2 -.-> E1
    B3 -.-> E1
    B4 -.-> E1
    C1 -.-> E1
    C2 -.-> E1
```

**Code-to-Component Bridge**

Sources: Based on system architecture diagrams and pipeline organization

## Development Workflow Considerations

### File Organization Patterns

The codebase follows specific patterns that should be maintained during development:

1. **Numbered Script Sequence**: Scripts within each pipeline are numbered sequentially (`1_`, `2_`, etc.)
2. **Pipeline Separation**: Each of the three pipelines operates independently until data handoff points
3. **Data Persistence**: Intermediate files are saved between pipeline stages for debugging and resumption

### Ignored Development Files

The development environment automatically excludes the following artifacts:

| File Type | Pattern | Purpose |
|-----------|---------|---------|
| Python Cache | `__pycache__/`, `*.pyc` | Compiled Python bytecode |
| Test Artifacts | `.pytest_cache/`, `.coverage` | Testing and coverage data |
| Notebook Checkpoints | `.ipynb_checkpoints` | Jupyter development artifacts |
| Environment Files | `.env`, `.venv/` | Local environment configuration |
| Build Artifacts | `build/`, `dist/`, `*.egg-info/` | Package build outputs |

### Working with Pipeline Scripts

Each pipeline script should be executed in sequence within its pipeline:

1. **Pipeline 1** (Instruction Processing): Execute `1_RFT.py` through `5_eval_func_backtranslator_filter.py`
2. **Pipeline 2** (Query Processing): Execute `6_concat_sharegpt_query.py` through `9_sft_data_construction.py`
3. **Pipeline 3** (DPO Construction): Execute `1_dpo_rft_wash.py` and `2_dpo_data_query_construct.py`

### Development Tools Integration

The environment supports common Python development tools:

- **Testing**: pytest cache directory excluded per [.gitignore:51]()
- **Coverage**: Coverage reports excluded per [.gitignore:43-52]()
- **Type Checking**: mypy cache excluded per [.gitignore:143-146]()
- **Documentation**: Sphinx build artifacts excluded per [.gitignore:71-72]()

Sources: [.gitignore:39-52](), [.gitignore:71-72](), [.gitignore:143-146]()

## Environment Variables and Configuration

While specific environment files are gitignored per [.gitignore:125](), the development environment may require configuration for:

- Model API keys and endpoints
- Data directory paths
- LLaMA-Factory integration settings
- Intermediate file storage locations

Local `.env` files should be used for environment-specific configuration without committing them to version control.

Sources: [.gitignore:125]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the licensing terms and conditions that govern the use, modification, and distribution of the AutoIF system. It explains the Apache License Version 2.0 under which this project is released and provides guidance for developers and users regarding their rights and obligations.

## License Overview

The AutoIF project is licensed under the Apache License Version 2.0, as specified in [LICENSE:1-202](). This is a permissive open-source license that allows broad usage while maintaining certain protections for contributors and clear attribution requirements.

### License Structure

```mermaid
flowchart TD
    subgraph "Apache License 2.0 Structure"
        A["Definitions (Section 1)"]
        B["Copyright License (Section 2)"]
        C["Patent License (Section 3)"]
        D["Redistribution (Section 4)"]
        E["Contributions (Section 5)"]
        F["Trademarks (Section 6)"]
        G["Disclaimers (Section 7)"]
        H["Liability (Section 8)"]
        I["Additional Terms (Section 9)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [LICENSE:1-202]()

## Permissions Granted

The Apache License 2.0 grants several key permissions to users of the AutoIF system:

### Copyright License

Under [LICENSE:66-71](), the license grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to:

- **Reproduce** the work
- **Prepare derivative works**
- **Publicly display** the work
- **Publicly perform** the work
- **Sublicense** the work
- **Distribute** the work and derivative works

### Patent License

The patent grant in [LICENSE:73-87]() provides protection against patent litigation by granting rights to use any patent claims that are necessarily infringed by contributions to the work.

```mermaid
flowchart LR
    subgraph "License Permissions Flow"
        USER["User/Developer"]
        AUTOIF["AutoIF Codebase"]
        DERIVATIVE["Derivative Works"]
        REDISTRIBUTION["Redistribution"]
    end
    
    AUTOIF --> |"Copyright License"| USER
    USER --> |"Can Create"| DERIVATIVE
    USER --> |"Can Distribute"| REDISTRIBUTION
    AUTOIF --> |"Patent License"| USER
    DERIVATIVE --> |"Must Include License"| REDISTRIBUTION
```

Sources: [LICENSE:66-87]()

## Conditions and Obligations

### Redistribution Requirements

When redistributing the AutoIF codebase or derivative works, [LICENSE:89-127]() requires that you:

| Requirement | Description | License Section |
|-------------|-------------|-----------------|
| **License Inclusion** | Provide copy of Apache License 2.0 | Section 4(a) |
| **Modification Notice** | Mark modified files with prominent notices | Section 4(b) |
| **Attribution Preservation** | Retain copyright, patent, trademark notices | Section 4(c) |
| **NOTICE File** | Include NOTICE file contents if present | Section 4(d) |

### Contribution Terms

All contributions to the AutoIF project are subject to [LICENSE:130-136](), which states that contributions are automatically licensed under the same Apache License 2.0 terms unless explicitly stated otherwise.

```mermaid
flowchart TD
    subgraph "Redistribution Compliance Flow"
        ORIGINAL["AutoIF Original Code"]
        MODIFIED["Modified Code"]
        DISTRIBUTED["Distributed Version"]
        
        CHECKS["Compliance Checks"]
        LICENSE_COPY["Include License Copy"]
        NOTICES["Modification Notices"]
        ATTRIBUTION["Preserve Attribution"]
        NOTICE_FILE["Include NOTICE if present"]
    end
    
    ORIGINAL --> MODIFIED
    MODIFIED --> CHECKS
    CHECKS --> LICENSE_COPY
    CHECKS --> NOTICES
    CHECKS --> ATTRIBUTION
    CHECKS --> NOTICE_FILE
    LICENSE_COPY --> DISTRIBUTED
    NOTICES --> DISTRIBUTED
    ATTRIBUTION --> DISTRIBUTED
    NOTICE_FILE --> DISTRIBUTED
```

Sources: [LICENSE:89-136]()

## Limitations and Disclaimers

### Trademark Restrictions

[LICENSE:138-141]() explicitly states that the license does **not** grant permission to use trade names, trademarks, service marks, or product names of the licensor, except as required for reasonable attribution.

### Warranty Disclaimer

The AutoIF system is provided on an "AS IS" basis under [LICENSE:143-151](). Key disclaimers include:

- **No warranties** of any kind (express or implied)
- **No guarantee** of title, non-infringement, merchantability, or fitness for purpose
- **User responsibility** for determining appropriateness of use

### Liability Limitations

[LICENSE:153-163]() establishes comprehensive liability limitations:

- **No liability** for damages of any character
- **Includes** direct, indirect, special, incidental, or consequential damages
- **Covers** loss of goodwill, work stoppage, computer failure, or commercial losses
- **Applies** even if contributors have been advised of potential damages

## Practical Implications

### For Users

| Use Case | Permitted | Conditions |
|----------|-----------|------------|
| **Research Use** | ✓ Yes | Include license copy |
| **Commercial Use** | ✓ Yes | Include license copy, preserve attribution |
| **Modification** | ✓ Yes | Mark modified files, include license |
| **Private Use** | ✓ Yes | No additional requirements |
| **Distribution** | ✓ Yes | Full compliance with Section 4 requirements |

### For Contributors

When contributing to the AutoIF project:

1. **Automatic Licensing**: Contributions are automatically licensed under Apache 2.0
2. **Patent Grant**: You grant patent rights for your contributions
3. **Attribution**: Your contributions will be attributed appropriately
4. **No Additional Terms**: Cannot impose additional restrictions

```mermaid
flowchart LR
    subgraph "Usage Scenarios"
        RESEARCH["Research Use"]
        COMMERCIAL["Commercial Use"]
        MODIFICATION["Code Modification"]
        DISTRIBUTION["Public Distribution"]
    end
    
    subgraph "Requirements"
        LICENSE_REQ["Include License"]
        ATTRIBUTION_REQ["Preserve Attribution"]
        NOTICE_REQ["Mark Modifications"]
        PATENT_REQ["Patent Grant"]
    end
    
    RESEARCH --> LICENSE_REQ
    COMMERCIAL --> LICENSE_REQ
    COMMERCIAL --> ATTRIBUTION_REQ
    MODIFICATION --> NOTICE_REQ
    DISTRIBUTION --> LICENSE_REQ
    DISTRIBUTION --> ATTRIBUTION_REQ
    DISTRIBUTION --> NOTICE_REQ
```

Sources: [LICENSE:1-202]()

## License Text Reference

The complete Apache License Version 2.0 text is available in [LICENSE:1-202](). For legal compliance, users should reference the full license text rather than relying solely on this summary documentation.

The appendix in [LICENSE:178-201]() provides boilerplate notice text for applying the Apache License to derivative works, including the standard copyright notice format and license reference.

Sources: [LICENSE:1-202]()