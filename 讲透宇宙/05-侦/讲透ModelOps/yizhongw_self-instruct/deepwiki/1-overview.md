<!-- source: DeepWiki mcp.deepwiki.com · repo yizhongw/self-instruct · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/pipeline.JPG](docs/pipeline.JPG)

</details>



This document introduces the Self-Instruct framework, a methodology for aligning language models with natural language instructions through self-generated data. Self-Instruct allows for improving instruction-following capabilities in language models without relying on extensive manual annotation.

For detailed information about the system architecture, see [System Architecture](#2). For specifics about individual components, see [Core Components](#3).

## What is Self-Instruct?

Self-Instruct is an iterative bootstrapping framework that leverages a language model's own capabilities to generate instruction-following data for fine-tuning. Starting with a small set of seed tasks, the system prompts the language model to generate diverse instructions and corresponding input-output instances. These generations are filtered for quality and uniqueness, then used to fine-tune the model, creating a virtuous cycle of improvement in instruction-following capabilities.

The framework was introduced in the paper "Self-Instruct: Aligning Language Model with Self Generated Instructions" and represents an innovative approach to language model alignment without extensive human annotation.

```mermaid
flowchart TD
    A["Seed Tasks"] --> B["Instruction Generation"]
    B --> C["Classification Detection"]
    C --> D["Instance Generation"]
    D --> E["Data Preparation"]
    E --> F["Fine-tuning"]
    F --> G["Improved Instruction-Following LM"]
    G -.-> B
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Sources: [README.md:1-19]()

## System Components and Data Flow

Self-Instruct consists of several core components that work together in a pipeline to generate instruction data. The process begins with seed tasks and moves through instruction generation, classification detection, instance generation, data preparation, and finally to fine-tuning.

```mermaid
graph TD
    subgraph "Code Components"
        BI["bootstrap_instructions.py"]
        IC["identify_clf_or_not.py"]
        GI["generate_instances.py"]
        PF["prepare_for_finetuning.py"]
        FT["finetune_gpt3.sh"]
    end
    
    subgraph "Shell Scripts"
        GIS["generate_instructions.sh"]
        CLS["is_clf_or_not.sh"]
        INS["generate_instances.sh"]
        PRS["prepare_for_finetuning.sh"]
    end
    
    subgraph "Data Files"
        ST["seed_tasks.jsonl"]
        MI["machine_generated_instructions.jsonl"]
        CL["is_clf_or_not_*.jsonl"]
        MG["machine_generated_instances.jsonl"]
        FD["gpt3_finetuning_data.jsonl"]
    end
    
    ST --> BI
    BI --> MI
    MI --> IC
    IC --> CL
    MI --> GI
    CL --> GI
    GI --> MG
    MG --> PF
    ST -.-> PF
    CL --> PF
    PF --> FD
    FD --> FT
    
    GIS --> BI
    CLS --> IC
    INS --> GI
    PRS --> PF
```

Sources: [README.md:39-53]()

## Data Generation and Fine-tuning Process

The Self-Instruct process follows these key steps:

1. **Instruction Generation**: Using seed tasks to prompt the language model to generate new and diverse instructions.
2. **Classification Detection**: Identifying whether generated instructions represent classification tasks.
3. **Instance Generation**: Creating input-output instances for each instruction.
4. **Data Preparation**: Filtering, processing, and reformatting the generated data.
5. **Fine-tuning**: Using the prepared data to fine-tune the language model.

```mermaid
sequenceDiagram
    participant ST as "seed_tasks.jsonl"
    participant BI as "bootstrap_instructions.py"
    participant IC as "identify_clf_or_not.py"
    participant GI as "generate_instances.py"
    participant PF as "prepare_for_finetuning.py"
    participant FT as "finetune_gpt3.sh"
    
    ST->>BI: Seed instructions
    BI->>IC: Generated instructions
    Note over BI,IC: machine_generated_instructions.jsonl
    IC->>GI: Classification information
    Note over IC,GI: is_clf_or_not_*.jsonl
    GI->>PF: Generated instances
    Note over GI,PF: machine_generated_instances.jsonl
    ST-->>PF: Optional seed data
    PF->>FT: Formatted training data
    Note over PF,FT: gpt3_finetuning_data.jsonl
    FT->>FT: Fine-tuned model
```

Sources: [README.md:39-53]()

## Dataset and Evaluation

Self-Instruct provides:

1. A dataset of 52,000 instructions with 82,000 instance inputs and outputs generated through the Self-Instruct process.
2. A set of 252 expert-written tasks for evaluation, focused on user-oriented applications.

The generated data can be used for:
- Fine-tuning language models to improve instruction-following capabilities
- Evaluating instruction-following capabilities of different models
- Research on instruction-based learning and alignment

| Resource | Description | Location |
|----------|-------------|----------|
| Generated Instruction Data | 52K instructions with 82K instances | `data/gpt3-generations/batch_221203/all_instances_82K.jsonl` |
| Formatted Fine-tuning Data | Clean GPT3 format (prompt + completion) | `data/finetuning/self_instruct_221203` |
| Evaluation Tasks | 252 expert-written user-oriented tasks | See human_eval directory |

Sources: [README.md:25-33]()

## Repository Structure

The repository is organized into several key directories and scripts:

```mermaid
graph TD
    subgraph "Main Scripts"
        GI["generate_instructions.sh"]
        IC["is_clf_or_not.sh"]
        GIN["generate_instances.sh"]
        PF["prepare_for_finetuning.sh"]
        FT["finetune_gpt3.sh"]
    end
    
    subgraph "Core Modules"
        BI["self_instruct/bootstrap_instructions.py"]
        ICN["self_instruct/identify_clf_or_not.py"]
        GIS["self_instruct/generate_instances.py"]
        PFT["self_instruct/prepare_for_finetuning.py"]
    end
    
    subgraph "Data"
        SD["data/seed_tasks.jsonl"]
        FD["data/finetuning/"]
        GD["data/gpt3-generations/"]
    end
    
    subgraph "Evaluation"
        HE["human_eval/"]
    end
    
    GI --> BI
    IC --> ICN
    GIN --> GIS
    PF --> PFT
    
    BI --> GD
    ICN --> GD
    GIS --> GD
    PFT --> FD
    
    SD --> BI
    FD --> FT
```

Sources: [README.md:36-53]()

## Implementation Details

Self-Instruct is implemented primarily in Python and uses the OpenAI API to access GPT-3 for text generation. The system is designed to be modular, allowing for easy modification and extension.

Key implementation aspects:
- Integration with OpenAI's GPT-3 API for instruction and instance generation
- Python modules for data processing and preparation
- Shell scripts for orchestrating the overall pipeline
- JSON data formats for storing instructions and instances

For more details on API integration, see [API Integration](#4).

Sources: [README.md:36-38]()

## Getting Started

To use Self-Instruct, you can either:

1. **Use the provided dataset for fine-tuning**:
   - Access the generated data in the specified locations
   - Use the `finetune_gpt3.sh` script for fine-tuning GPT-3

2. **Generate Self-Instruct data from scratch**:
   - Begin with your own seed tasks
   - Run the provided scripts in sequence:
     ```
     ./scripts/generate_instructions.sh
     ./scripts/is_clf_or_not.sh
     ./scripts/generate_instances.sh
     ./scripts/prepare_for_finetuning.sh
     ```

For specific implementation details about each component, see [Core Components](#3).

Sources: [README.md:25-53]()

---

