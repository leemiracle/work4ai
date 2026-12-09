<!-- source: DeepWiki mcp.deepwiki.com · repo yizhongw/self-instruct · page 3 Core Components · fetched 2026-11-28 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the main components that make up the Self-Instruct system. It explains how these components work together to implement the iterative bootstrapping process that enables language models to generate their own instructional data. For an overview of the entire system architecture, see [System Architecture](#2).

## Component Overview

The Self-Instruct system consists of five core components that form a pipeline for generating and processing instructional data:

```mermaid
flowchart TD
    A["Seed Tasks"] --> B["Instruction Generation"]
    B --> C["Classification Detection"]
    C --> D["Instance Generation"]
    D --> E["Data Preparation"]
    E --> F["Fine-tuning"]
    F --> G["Improved Instruction-Following LM"]
    
    B -- "machine_generated_instructions.jsonl" --> C
    C -- "is_clf_or_not_*.jsonl" --> D
    D -- "machine_generated_instances.jsonl" --> E
    E -- "gpt3_finetuning_data.jsonl" --> F
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Sources: README.md

## Core Components and Implementation

The following table provides an overview of each core component, its purpose, and the corresponding implementation files:

| Component | Purpose | Implementation Script | Python Module |
|-----------|---------|------------------------|--------------|
| Instruction Generation | Creates diverse instructions based on seed tasks | `scripts/generate_instructions.sh` | `self_instruct/bootstrap_instructions.py` |
| Classification Detection | Identifies whether an instruction represents a classification task | `scripts/is_clf_or_not.sh` | `self_instruct/identify_clf_or_not.py` |
| Instance Generation | Generates instances (input-output pairs) for each instruction | `scripts/generate_instances.sh` | `self_instruct/generate_instances.py` |
| Data Preparation | Filters, processes, and formats generated data for fine-tuning | `scripts/prepare_for_finetuning.sh` | `self_instruct/prepare_for_finetuning.py` |
| Fine-Tuning | Uses prepared data to fine-tune the language model | `scripts/finetune_gpt3.sh` | N/A (uses OpenAI API directly) |

Sources: README.md

## Component Interactions and Data Flow

The following diagram illustrates the interactions between components and the flow of data through the system:

```mermaid
graph TD
    A["data/seed_tasks.jsonl"] --> B["bootstrap_instructions.py"]
    B --> C["machine_generated_instructions.jsonl"]
    
    C --> D["identify_clf_or_not.py"]
    D --> E["is_clf_or_not_*.jsonl"]
    
    C --> F["generate_instances.py"]
    E --> F
    F --> G["machine_generated_instances.jsonl"]
    
    G --> H["prepare_for_finetuning.py"]
    A -. "optional" .-> H
    E --> H
    H --> I["gpt3_finetuning_data.jsonl"]
    
    I --> J["finetune_gpt3.sh"]
    J --> K["Fine-tuned GPT-3 Model"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
```

Sources: README.md

## Instruction Generation

The instruction generation component creates new, diverse instructions based on seed tasks. It uses a language model (GPT-3) to generate instructions that are similar to, but different from, existing tasks.

### Implementation and Process

This component is implemented in `bootstrap_instructions.py` and executed by `generate_instructions.sh`. The process includes:

1. Starting with seed tasks from `data/seed_tasks.jsonl`
2. Using these tasks to prompt the language model to generate new instructions
3. Filtering out similar or low-quality instructions
4. Saving generated instructions to `machine_generated_instructions.jsonl`

The instruction generation is designed to create a diverse set of tasks that cover various domains and formats.

Sources: README.md

## Classification Detection

The classification detection component identifies whether an instruction represents a classification task. This information is crucial for generating appropriate instances for different types of tasks.

### Implementation and Process

This component is implemented in `identify_clf_or_not.py` and executed by `is_clf_or_not.sh`. The process includes:

1. Analyzing each instruction generated in the previous step
2. Using a language model to determine if the task is a classification task
3. Saving the classification information to `is_clf_or_not_*.jsonl` files

This classification helps the system generate appropriate input-output pairs for different types of tasks.

Sources: README.md

## Instance Generation

The instance generation component creates input-output pairs (instances) for each instruction. These instances serve as examples for the language model to learn from.

### Implementation and Process

This component is implemented in `generate_instances.py` and executed by `generate_instances.sh`. The process includes:

1. Taking instructions and their classification information as input
2. Generating appropriate input-output pairs for each instruction
3. Using different generation strategies based on whether the task is a classification task
4. Saving generated instances to `machine_generated_instances.jsonl`

The instance generation is tailored to the specific requirements of each instruction, ensuring that the examples provided are relevant and instructive.

Sources: README.md

## Data Preparation

The data preparation component filters, processes, and formats the generated data for fine-tuning. It ensures that the data is high-quality and properly formatted for the fine-tuning process.

### Implementation and Process

This component is implemented in `prepare_for_finetuning.py` and executed by `prepare_for_finetuning.sh`. The process includes:

1. Taking generated instances as input
2. Optionally including seed tasks
3. Filtering out low-quality or duplicate instances
4. Formatting the data in the structure required for fine-tuning
5. Saving the prepared data to `gpt3_finetuning_data.jsonl`

The data preparation ensures that only high-quality, diverse examples are used for fine-tuning, which is critical for the model's performance.

Sources: README.md

## Fine-Tuning

The fine-tuning component uses the prepared data to fine-tune a language model, enhancing its instruction-following capabilities.

### Implementation and Process

This component is executed by `finetune_gpt3.sh`. The process includes:

1. Taking the prepared data from `gpt3_finetuning_data.jsonl`
2. Using the OpenAI API to fine-tune GPT-3 on this data
3. Producing an improved instruction-following language model

The fine-tuning process adapts the pre-trained language model to the specific task of following instructions, using the generated examples as guidance.

Sources: README.md

## Iterative Bootstrapping Process

One of the key features of the Self-Instruct system is its iterative nature. The following diagram illustrates how the system bootstraps itself:

```mermaid
flowchart LR
    A["Seed Tasks"] --> B["Task Pool"]
    B --> C["Instruction Generation"]
    C --> D["Classification Detection"]
    D --> E["Instance Generation"]
    E --> F["Data Preparation"]
    F --> G{"Quality Check"}
    G -->|"Low quality"| H["Discard"]
    G -->|"High quality"| I["New Instruction-Instance Pairs"]
    I --> B
    
    B -->|"After Iterations"| J["Prepared Data"]
    J --> K["Fine-tuning"]
    K --> L["Improved LM"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
    style L fill:#f5f5f5,stroke:#333
```

Sources: README.md

The bootstrapping process allows the system to continuously generate new instructions and instances, which can be added back to the task pool. This creates a feedback loop that expands the diversity and quantity of instructional data over time.

## Code to Component Mapping

The following diagram maps the core components to their specific implementation files and execution paths:

```mermaid
graph TD
    subgraph "Core Components"
        A["Instruction Generation"]
        B["Classification Detection"]
        C["Instance Generation"]
        D["Data Preparation"]
        E["Fine-Tuning"]
    end
    
    subgraph "Python Modules"
        F["self_instruct/bootstrap_instructions.py"]
        G["self_instruct/identify_clf_or_not.py"]
        H["self_instruct/generate_instances.py"]
        I["self_instruct/prepare_for_finetuning.py"]
    end
    
    subgraph "Shell Scripts"
        J["scripts/generate_instructions.sh"]
        K["scripts/is_clf_or_not.sh"]
        L["scripts/generate_instances.sh"]
        M["scripts/prepare_for_finetuning.sh"]
        N["scripts/finetune_gpt3.sh"]
    end
    
    A --- F
    B --- G
    C --- H
    D --- I
    
    J --> F
    K --> G
    L --> H
    M --> I
    N --> E
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
    style L fill:#f5f5f5,stroke:#333
    style M fill:#f5f5f5,stroke:#333
    style N fill:#f5f5f5,stroke:#333
```

Sources: README.md

## Component Execution Sequence

The components are typically executed in a specific sequence. The following diagram illustrates this execution flow:

```mermaid
sequenceDiagram
    participant User
    participant A as "generate_instructions.sh"
    participant B as "is_clf_or_not.sh"
    participant C as "generate_instances.sh"
    participant D as "prepare_for_finetuning.sh"
    participant E as "finetune_gpt3.sh"
    
    User->>A: Execute with seed tasks
    A->>B: machine_generated_instructions.jsonl
    B->>C: is_clf_or_not_*.jsonl
    C->>D: machine_generated_instances.jsonl
    D->>E: gpt3_finetuning_data.jsonl
    E->>User: Fine-tuned model
```

Sources: README.md

This execution sequence forms the pipeline for generating and processing instructional data, ultimately resulting in a fine-tuned language model with improved instruction-following capabilities.

## Summary

The Self-Instruct system is composed of five core components that work together to implement an iterative bootstrapping process. Each component plays a specific role in generating, processing, and utilizing instructional data to improve the instruction-following capabilities of language models. The modular design of the system, with separate scripts and Python modules for each component, makes it flexible and extensible.

For more detailed information about each specific component, see:
- [Instruction Generation](#3.1)
- [Classification Detection](#3.2)
- [Instance Generation](#3.3)
- [Data Preparation](#3.4)
- [Fine-Tuning](#3.5)

---

