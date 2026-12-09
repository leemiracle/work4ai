# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/pipeline.JPG](docs/pipeline.JPG)
- [self_instruct/bootstrap_instructions.py](self_instruct/bootstrap_instructions.py)

</details>



## Purpose and Scope

This document describes the overall architecture of the Self-Instruct system, detailing the iterative bootstrapping process, component interactions, and data flow that enable language models to improve their instruction-following capabilities. This page focuses on the high-level system design and how the components work together, without delving into the implementation details of individual components.

For information about specific components like Instruction Generation and Instance Generation, see [Core Components](#3).

## High-Level Architecture Overview

The Self-Instruct system employs a bootstrapping approach where a language model is used to generate its own instructional data, which is then used to fine-tune the model to better follow instructions. The system integrates several key components in a pipeline architecture.

```mermaid
flowchart TD
    A["Seed Tasks"] --> B["Instruction Generation"]
    B --> C["Classification Detection"]
    C --> D["Instance Generation"]
    D --> E["Data Preparation"]
    E --> F["Fine-tuning"]
    F --> G["Improved Instruction-Following LM"]
    
    subgraph "Implementation"
        H["bootstrap_instructions.py"]
        I["identify_clf_or_not.py"]
        J["generate_instances.py"]
        K["prepare_for_finetuning.py"]
        L["finetune_gpt3.sh"]
    end
    
    H -.-> B
    I -.-> C
    J -.-> D
    K -.-> E
    L -.-> F
```

Sources: [README.md:14-15](), [bootstrap_instructions.py:130-215]()

## Iterative Bootstrapping Process

The Self-Instruct system works through an iterative bootstrapping process, continuously expanding its instruction dataset using its own outputs as inputs for future generations.

```mermaid
flowchart LR
    A["Seed Tasks"] --> B["Task Pool"]
    B --> C["Generate Instructions"]
    C --> D["Filter Instructions"]
    D --> E["Identify Classification Tasks"]
    E --> F["Generate Instances"]
    F --> G["Filter & Process Data"]
    G --> H["Fine-tuning Data"]
    H --> I["Fine-tune Model"]
    I --> J["Improved LM"]
    
    G --> B
```

Sources: [README.md:13-19]()

## System Components and Data Flow

The system consists of a series of processing stages, each implemented in separate Python modules that transform the data from seed tasks to a fine-tuned language model.

```mermaid
flowchart TD
    A["data/seed_tasks.jsonl"] --> B["bootstrap_instructions.py"]
    B --> C["machine_generated_instructions.jsonl"]
    
    C --> D["identify_clf_or_not.py"]
    D --> E["is_clf_or_not_*.jsonl"]
    
    C --> F["generate_instances.py"]
    E --> F
    F --> G["machine_generated_instances.jsonl"]
    
    G --> H["prepare_for_finetuning.py"]
    A -.-> H
    E --> H
    H --> I["gpt3_finetuning_data.jsonl"]
    
    I --> J["finetune_gpt3.sh"]
    J --> K["Fine-tuned GPT-3 Model"]
```

Sources: [README.md:39-53]()

## Code Structure to System Mapping

This diagram maps the key system components to their corresponding implementation files in the repository.

```mermaid
graph TD
    subgraph "Self-Instruct System Components"
        A["Instruction Generation"]
        B["Classification Detection"]
        C["Instance Generation"]
        D["Data Preparation"]
        E["Fine-Tuning"]
    end
    
    subgraph "Implementation Files"
        F["self_instruct/bootstrap_instructions.py"]
        G["self_instruct/identify_clf_or_not.py"]
        H["self_instruct/generate_instances.py"]
        I["self_instruct/prepare_for_finetuning.py"]
        J["scripts/finetune_gpt3.sh"]
    end
    
    A --- F
    B --- G
    C --- H
    D --- I
    E --- J
```

Sources: [README.md:39-53]()

## Execution Workflow

The Self-Instruct system follows a sequential execution workflow controlled by individual scripts that activate different components of the system.

```mermaid
sequenceDiagram
    participant User
    participant GenInstr as "generate_instructions.sh"
    participant IsClf as "is_clf_or_not.sh"
    participant GenInst as "generate_instances.sh"
    participant PrepFT as "prepare_for_finetuning.sh"
    participant FT as "finetune_gpt3.sh"
    
    User->>GenInstr: Execute with seed tasks
    GenInstr->>IsClf: Generated instructions
    IsClf->>GenInst: Classification info
    GenInst->>PrepFT: Generated instances
    PrepFT->>FT: Formatted training data
    FT->>User: Fine-tuned model
    
    Note over GenInstr,FT: Iterative process for continuous improvement
```

Sources: [README.md:39-53]()

## Instruction Generation Process

The instruction generation component is a critical part of the system. It uses a bootstrapping approach to create diverse instructions based on both seed tasks and previously generated instructions.

```mermaid
flowchart TD
    A["Seed Instructions"] --> B["Sample Instructions"]
    C["Machine Instructions"] --> B
    B --> D["Encode Prompt"]
    D --> E["GPT-3 API Request"]
    E --> F["Post-process Response"]
    F --> G["Calculate Similarity"]
    G --> H{Similarity Check}
    H -->|High Similarity| I["Discard"]
    H -->|Low Similarity| J["Add to Machine Instructions"]
    J --> C
```

Sources: [bootstrap_instructions.py:130-215]()

## Detailed Data Pipeline

Below is a table showing the data pipeline stages, their associated files, and the transformations that occur at each stage.

| Stage | Input Data | Processing Component | Output Data | Transformation |
|-------|------------|----------------------|-------------|----------------|
| 1. Instruction Generation | Seed Tasks | `bootstrap_instructions.py` | `machine_generated_instructions.jsonl` | Generates new instructions based on seed tasks and previous outputs |
| 2. Classification Detection | Generated Instructions | `identify_clf_or_not.py` | `is_clf_or_not_*.jsonl` | Identifies whether instructions represent classification tasks |
| 3. Instance Generation | Instructions + Classification Info | `generate_instances.py` | `machine_generated_instances.jsonl` | Creates input-output pairs for each instruction |
| 4. Data Preparation | Instances + Classification Info | `prepare_for_finetuning.py` | `gpt3_finetuning_data.jsonl` | Filters, processes, and formats data for fine-tuning |
| 5. Fine-tuning | Prepared Data | `finetune_gpt3.sh` | Fine-tuned Model | Fine-tunes language model on the prepared data |

Sources: [README.md:39-53]()

## Quality Control Mechanisms

The system incorporates several quality control mechanisms to ensure the generated data is diverse and high-quality.

```mermaid
flowchart TD
    A["Generated Instruction"] --> B["Length Filter"]
    B -->|Too short/long| C["Discard"]
    B -->|Appropriate length| D["Keyword Filter"]
    D -->|Contains unsuitable keywords| C
    D -->|No unsuitable keywords| E["Format Filter"]
    E -->|Formatting issues| C
    E -->|No formatting issues| F["Similarity Check"]
    F -->|High similarity to existing instructions| C
    F -->|Low similarity| G["Add to Instruction Pool"]
```

Sources: [bootstrap_instructions.py:41-70](), [bootstrap_instructions.py:195-205]()

## System Integration with GPT-3 API

The Self-Instruct system integrates with the OpenAI GPT-3 API for all text generation tasks. The integration is handled through a centralized API request mechanism.

```mermaid
flowchart LR
    subgraph "Self-Instruct System"
        A["Instruction Generation"]
        B["Classification Detection"]
        C["Instance Generation"]
    end
    
    subgraph "OpenAI API"
        D["GPT-3 API"]
    end
    
    A <--> D
    B <--> D
    C <--> D
```

Sources: [bootstrap_instructions.py:173-187]()

## System Requirements and Dependencies

The Self-Instruct system relies on several key dependencies to function properly:

- **OpenAI API Access**: Required for generating instructions and instances
- **Python Libraries**: Dependencies include json, rouge_scorer, tqdm, numpy, and pandas
- **Storage**: Sufficient storage for generated instructions and instances
- **Processing Power**: Required for similarity calculations and data filtering

Sources: [bootstrap_instructions.py:1-13]()

---

# Page: Core Components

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

# Page: Instruction Generation

# Instruction Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_instructions.sh](scripts/generate_instructions.sh)
- [self_instruct/bootstrap_instructions.py](self_instruct/bootstrap_instructions.py)

</details>



## Purpose and Scope

The Instruction Generation component is responsible for creating diverse natural language instructions based on seed tasks. This is the first step in the Self-Instruct pipeline, where the system bootstraps from a small set of human-written seed instructions to generate a much larger corpus of machine-generated instructions. The generated instructions are later used for creating instruction-following training data for language models.

For information about how these instructions are classified, see [Classification Detection](#3.2). For details on generating instances for these instructions, see [Instance Generation](#3.3).

## Overview

Instruction Generation works by leveraging a large language model (specifically GPT-3 davinci) to generate new instructions based on a combination of seed tasks and previously generated instructions. The system implements various filtering mechanisms to ensure the generated instructions are diverse, high-quality, and suitable for language model training.

```mermaid
flowchart TD
    A["Human Seed Tasks"] --> B["Instruction Generation Process"]
    B --> C["Machine-generated Instructions"]
    C --> D["Filtering & Deduplication"]
    D --> E["Final Instruction Pool"]
    E --> F["Classification Detection"]
    
    subgraph "Instruction Generation Process"
        G["Sample Existing Instructions"] --> H["Create Prompt"]
        H --> I["GPT-3 API Request"]
        I --> J["Post-process Response"]
        J --> K["Similarity Check"]
        K --> L["Save New Instructions"]
        L -.-> G
    end
    
    style B fill:#f4f4f4,stroke:#333,stroke-width:1px
```

Sources: [self_instruct/bootstrap_instructions.py:154-215]()

## Implementation Details

The instruction generation process is implemented in `bootstrap_instructions.py` and is invoked through the `generate_instructions.sh` script. The system operates iteratively, continuously generating new instructions until it reaches the target number.

### Core Components

```mermaid
graph TD
    A["bootstrap_instructions.py"] --> B["encode_prompt()"]
    A --> C["post_process_gpt3_response()"]
    A --> D["sample_machine_instructions()"]
    A --> E["GPT-3 API Integration"]
    A --> F["Rouge Similarity Scoring"]
    
    B["encode_prompt()"] -- "Creates prompt\nfrom instructions" --> E
    E -- "Raw response" --> C
    C -- "Filtered instructions" --> F
    F -- "Check similarity\nwith existing" --> G["Save unique instructions"]
    D -- "Sample existing\ninstructions" --> B
    
    G --> H["machine_generated_instructions.jsonl"]
```

Sources: [self_instruct/bootstrap_instructions.py:19-70](), [self_instruct/bootstrap_instructions.py:154-215]()

### Process Flow

1. **Load Seed Tasks**: The system begins by loading human-written seed instructions from a JSONL file.
2. **Iterative Generation**:
   - Sample a mixture of human seed instructions and previously generated machine instructions
   - Format these instructions into a prompt for GPT-3
   - Send the prompt to GPT-3 API
   - Process and filter the response
   - Check similarity with existing instructions
   - Add unique instructions to the pool
   - Repeat until the target number of instructions is reached

Sources: [self_instruct/bootstrap_instructions.py:131-215]()

## Prompt Engineering

The system carefully constructs prompts to guide GPT-3 in generating useful instructions. The prompt structure is crucial for quality instruction generation.

### Prompt Structure

```mermaid
graph TD
    A["Seed Instructions + Machine Instructions"] --> B["Prompt Construction"]
    B --> C["Prompt Template"]
    C -- "Classification Mode" --> D["Come up with a series of classification tasks..."]
    C -- "General Mode" --> E["Come up with a series of tasks:"]
    D --> F["1. {instruction1}\n2. {instruction2}\n..."]
    E --> F
    F --> G["N+1."]
```

Sources: [self_instruct/bootstrap_instructions.py:19-29]()

The `encode_prompt()` function creates a formatted prompt from a list of instructions. If the classification flag is set, it specifically asks for classification tasks. Otherwise, it requests general tasks.

## Filtering and Quality Control

The system implements several filtering mechanisms to ensure high-quality instructions:

1. **Length filtering**: Removes instructions that are too short (≤3 words) or too long (>150 words)
2. **Keyword filtering**: Excludes instructions that reference images, graphs, files, or other non-textual elements
3. **Programming task filtering**: Filters out instructions that start with "Write a program"
4. **Character filtering**: Removes instructions that start with punctuation or non-ASCII characters
5. **Similarity filtering**: Excludes instructions that are too similar to existing ones (Rouge score > 0.7)

Sources: [self_instruct/bootstrap_instructions.py:41-70](), [self_instruct/bootstrap_instructions.py:195-201]()

## API Parameters and Configurations

The instruction generation uses specific parameters when calling the GPT-3 API to ensure diversity and quality:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| max_tokens | 1024 | Maximum length of generated response |
| temperature | 0.7 | Controls randomness (higher = more random) |
| top_p | 0.5 | Nucleus sampling parameter |
| presence_penalty | 2 | Penalizes repeated tokens |
| stop_sequences | ["\n\n", "\n16", "16.", "16 ."] | Defines when to stop generating |

Sources: [self_instruct/bootstrap_instructions.py:173-187]()

## Input and Output Data Format

### Input: Seed Tasks

The input seed tasks are stored in a JSONL file, with each line containing a JSON object with an "instruction" field and possibly an "is_classification" field.

### Output: Generated Instructions

The generated instructions are saved in a JSONL file with the following structure:

```
{
  "instruction": "The generated instruction text",
  "most_similar": {"similar_instruction1": similarity_score, ...},
  "avg_similarity_score": 0.XX,
  "metadata": {"response": {...}, "prompt": "..."},
  "request_idx": N
}
```

Sources: [self_instruct/bootstrap_instructions.py:207-213]()

## Command Line Options

The script supports various command line options for customizing the instruction generation process:

| Option | Description |
|--------|-------------|
| --batch_dir | Directory to store generated instructions |
| --seed_tasks_path | Path to the human-written seed tasks |
| --num_instructions_to_generate | Target number of instructions to generate |
| --use_clf_seed_tasks_only | Use only classification seed tasks |
| --engine | GPT-3 engine to use (default: "davinci") |
| --num_prompt_instructions | Number of instructions to include in each prompt |
| --request_batch_size | Number of requests to send to GPT-3 at once |

Sources: [self_instruct/bootstrap_instructions.py:73-128](), [scripts/generate_instructions.sh:1-7]()

## Interaction with Other Components

```mermaid
sequenceDiagram
    participant SD as "Seed Data"
    participant IG as "Instruction Generation"
    participant CD as "Classification Detection"
    participant InstanceGen as "Instance Generation"
    participant DP as "Data Preparation"
    
    SD->>IG: Seed tasks
    IG->>IG: Generate new instructions
    IG->>CD: machine_generated_instructions.jsonl
    CD->>InstanceGen: is_clf_or_not_*.jsonl
    InstanceGen->>DP: machine_generated_instances.jsonl
    
    Note over IG,CD: Instructions flow through the pipeline
```

The instruction generation component initiates the Self-Instruct pipeline, with its output (`machine_generated_instructions.jsonl`) feeding into the Classification Detection component, which determines whether each instruction represents a classification task.

Sources: [self_instruct/bootstrap_instructions.py:207-213](), [scripts/generate_instructions.sh:1-7]()

## Similarities Assessment

A critical aspect of ensuring diverse instructions is the similarity check mechanism. The system uses Rouge scores to measure the similarity between newly generated instructions and the existing pool of instructions.

```mermaid
graph TB
    A["New Instruction"] --> B["Calculate Rouge Scores"]
    B --> C{"Max Similarity > 0.7?"}
    C -- "Yes" --> D["Discard Instruction"]
    C -- "No" --> E["Add to Instruction Pool"]
    E --> F["Save with Metadata"]
    
    subgraph "Similarity Calculation"
        G["Pool of Existing Instructions"] --> B
        H["RougeScorer"] --> B
    end
```

Sources: [self_instruct/bootstrap_instructions.py:152-205]()

---

# Page: Classification Detection

# Classification Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/is_clf_or_not.sh](scripts/is_clf_or_not.sh)
- [self_instruct/identify_clf_or_not.py](self_instruct/identify_clf_or_not.py)
- [self_instruct/templates/clf_task_template.py](self_instruct/templates/clf_task_template.py)

</details>



## Purpose and Scope
The Classification Detection component of the Self-Instruct system is responsible for identifying whether a generated instruction represents a classification task or not. This identification is crucial because it determines how instances (input-output pairs) will be generated in subsequent processing steps. Classification tasks require special handling during instance generation compared to other types of tasks.

For more information about the generation of instances based on classification detection results, see [Instance Generation](#3.3).

Sources: [self_instruct/identify_clf_or_not.py](), [scripts/is_clf_or_not.sh]()

## System Context

Classification Detection functions as a critical intermediary step in the Self-Instruct pipeline, situated between instruction generation and instance generation.

```mermaid
flowchart LR
    A["Seed Tasks"] --> B["Instruction Generation"]
    B --> C["Classification Detection"]
    C --> D["Instance Generation"]
    D --> E["Data Preparation"]
    E --> F["Fine-tuning"]

    subgraph "Classification Detection Process"
        C1["identify_clf_or_not.py"]
        C2["Template-based Prompting"]
        C3["GPT-3 API"]
        C4["Classification Results"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
    end
    
    B --"machine_generated_instructions.jsonl"--> C1
    C4 --"is_clf_or_not_*.jsonl"--> D
```

Sources: [self_instruct/identify_clf_or_not.py](), [scripts/is_clf_or_not.sh]()

## Working Mechanism

The Classification Detection system analyzes each generated instruction to determine if it represents a classification task, which is defined as a task with finite output labels. This is achieved through prompt-based querying of the GPT-3 model.

### Implementation Architecture

```mermaid
flowchart TD
    A["identify_clf_or_not.py"] --> B["Load Generated Instructions"]
    B --> C["Create Prompts"]
    C --> D["Make GPT-3 API Requests"]
    D --> E["Parse Responses"]
    E --> F["Save Classification Results"]
    
    G["clf_task_template.py"] --"Classification Examples"--> C
    H["is_clf_or_not.sh"] --"Script Invocation"--> A
    
    B --"Read From"--> I["machine_generated_instructions.jsonl"]
    F --"Write To"--> J["is_clf_or_not_*.jsonl"]
```

Sources: [self_instruct/identify_clf_or_not.py](), [self_instruct/templates/clf_task_template.py](), [scripts/is_clf_or_not.sh]()

## Key Components

### Input and Output

| Component | Description | File |
|-----------|-------------|------|
| Input | Generated instructions from previous pipeline stage | `machine_generated_instructions.jsonl` |
| Output | Instructions with classification labels | `is_clf_or_not_*.jsonl` |

Sources: [self_instruct/identify_clf_or_not.py:67-73]()

### Template-Based Prompting

The system uses a template-based approach for classification detection. The template contains multiple examples of tasks with "Yes" or "No" labels indicating whether they are classification tasks.

```mermaid
flowchart LR
    A["Template from clf_task_template.py"] --> B["Task Examples with Labels"]
    B --> C["Concatenate with New Instruction"]
    C --> D["Final Prompt for GPT-3"]
    
    subgraph "Example Structure"
        E["Task: {instruction}\nIs it classification? {Yes/No}"]
    end
```

Sources: [self_instruct/templates/clf_task_template.py](), [self_instruct/identify_clf_or_not.py:98-100]()

### Classification Criteria Examples

The template provides clear examples to guide the GPT-3 model in determining whether a task is a classification task. Below are representative examples from the template:

| Task Description | Classification? | Reasoning |
|------------------|----------------|-----------|
| "Fact checking - tell me if the statement is true, false, or unknown, based on your knowledge and common sense." | Yes | Has finite output labels (true/false/unknown) |
| "Analyze the sentences below to identify biases." | No | Requires free-form analysis without predefined labels |
| "Answer the following multiple choice question. Select A, B, C, or D for the final answer." | Yes | Has finite output labels (A/B/C/D) |
| "Write a cover letter based on the given facts." | No | Requires generating free-form text |

Sources: [self_instruct/templates/clf_task_template.py:1-96]()

## Process Flow

1. The script loads machine-generated instructions from the specified batch directory
2. For each instruction, it constructs a prompt using the template and the instruction
3. It sends the prompts to the GPT-3 API in batches
4. It processes the responses to extract the classification decision
5. The results are saved to a JSONL file

This process is designed to be resilient, with features for handling existing results and batch processing to optimize API usage.

Sources: [self_instruct/identify_clf_or_not.py:65-130](), [scripts/is_clf_or_not.sh:1-6]()

## Technical Implementation Details

### Command-Line Interface

The system is invoked via a shell script that calls the Python implementation with specific parameters:

```
batch_dir=data/gpt3_generations/

python self_instruct/identify_clf_or_not.py \
    --batch_dir ${batch_dir} \
    --engine "davinci" \
    --request_batch_size 5
```

Sources: [scripts/is_clf_or_not.sh:1-6]()

### API Interaction

The system interacts with the GPT-3 API with the following parameters:

- Engine: Typically "davinci" (configurable)
- Maximum tokens: 3 (sufficient for "Yes"/"No" responses)
- Temperature: 0 (deterministic output)
- Top-p: 0 (no sampling)
- Stop sequences: ["\n", "Task"] (to terminate the response appropriately)

Sources: [self_instruct/identify_clf_or_not.py:101-114]()

### Data Structures

The output file contains JSON objects with the following structure:

```json
{
  "instruction": "Original instruction text",
  "is_classification": "Yes" or "No"
}
```

Sources: [self_instruct/identify_clf_or_not.py:121-128]()

## Summary

The Classification Detection component is a crucial part of the Self-Instruct system that determines whether generated instructions represent classification tasks. This determination influences how instances are generated for each instruction in subsequent steps. The implementation uses a template-based approach with GPT-3 to analyze each instruction and make this determination efficiently.

---

# Page: Instance Generation

# Instance Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_instances.sh](scripts/generate_instances.sh)
- [self_instruct/generate_instances.py](self_instruct/generate_instances.py)

</details>



## Purpose and Scope

The Instance Generation component of the Self-Instruct system is responsible for creating concrete input-output examples for each instruction. This critical step transforms abstract instructions into usable training data by generating diverse examples that demonstrate how to follow the instructions correctly. The generated instances serve as the foundation for fine-tuning language models to follow instructions better.

This page covers the instance generation process, its implementation, and how it integrates with other components of the Self-Instruct system. For information about how instructions are initially created, see [Instruction Generation](#3.1). For details on how the generated instances are prepared for fine-tuning, see [Data Preparation](#3.4).

Sources: [self_instruct/generate_instances.py:1-170]()

## Workflow Overview

The Instance Generation component takes previously generated instructions, determines whether each instruction represents a classification or generation task, and then generates appropriate input-output examples for each instruction.

```mermaid
flowchart TD
    A["Instruction Data"] --> B["Instance Generation Process"]
    C["Classification Information"] --> B
    B --> D["GPT-3 API"]
    D --> B
    B --> E["Generated Instances"]
    
    subgraph "Instance Generation Process"
        F["Load Instructions"] --> G["Filter by Task Type"]
        G --> H["Generate Prompts"]
        H --> I["Process API Responses"]
    end
    
    style B stroke-width:2px
```

Sources: [self_instruct/generate_instances.py:80-169](), [scripts/generate_instances.sh:1-9]()

## Implementation Details

The Instance Generation component is implemented in the `generate_instances.py` script and executed through the `generate_instances.sh` shell script. The process works as follows:

1. Load previously generated instructions from the input file
2. Load classification information to determine if each instruction is a classification task
3. Optionally filter tasks based on whether they are classification or generation tasks
4. Process tasks in batches
5. For each task in a batch:
   - Create a prompt using the appropriate template
   - Send the prompt to the GPT-3 API
   - Process and store the response

```mermaid
sequenceDiagram
    participant Script as "generate_instances.py"
    participant Templates as "instance_gen_template.py"
    participant API as "GPT-3 API"
    participant Output as "Output File"
    
    Script->>Script: Load instructions
    Script->>Script: Load classification info
    Script->>Script: Filter tasks (optional)
    
    loop For each batch of tasks
        Script->>Script: Check for existing requests
        alt Instances already exist
            Script->>Output: Write existing instances
        else Need to generate new instances
            Script->>Templates: Get appropriate template
            Script->>API: Send prompts with templates
            API->>Script: Return generated instances
            Script->>Output: Write results to output file
        end
    end
```

Sources: [self_instruct/generate_instances.py:80-169](), [scripts/generate_instances.sh:1-9]()

## Template Structure

The Instance Generation component uses different templates for classification and generation tasks:

1. **Classification Tasks**: Uses the `output_first_template_for_clf` template which structures prompts to generate classification examples
2. **Generation Tasks**: Uses the `input_first_template_for_gen` template which structures prompts to generate general input-output examples

The templates are imported from `templates/instance_gen_template.py` and are appended with the instruction to form the complete prompt sent to the GPT-3 API.

```mermaid
flowchart LR
    A["Instruction"] --> B{"Is Classification?"}
    B -->|Yes| C["Classification Template"]
    B -->|No| D["Generation Template"]
    C --> E["Complete Prompt"]
    D --> E
    E --> F["GPT-3 API"]
```

Sources: [self_instruct/generate_instances.py:134-140]()

## API Interaction

The script interacts with the GPT-3 API through the `make_gpt3_requests` function. The API configuration parameters include:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| engine | "davinci" (default) | The GPT-3 model to use |
| max_tokens | 300 or 350 | Maximum response length (shorter for classification) |
| temperature | 0 | Controls randomness (0 = deterministic) |
| top_p | 0 | Controls diversity via nucleus sampling |
| frequency_penalty | 0 | Prevents repetition based on frequency |
| presence_penalty | 1.5 | Prevents repetition based on presence |
| stop_sequences | ["Example X", "Task:"] | Signals to stop generation |

The API call is configured to generate up to the specified number of instances for each instruction (default: 5).

Sources: [self_instruct/generate_instances.py:141-155](), [scripts/generate_instances.sh:7-9]()

## Data Flow

The following diagram illustrates how data flows through the Instance Generation component and how it fits into the larger Self-Instruct system:

```mermaid
flowchart TD
    A["machine_generated_instructions.jsonl"] --> B["generate_instances.py"]
    C["is_clf_or_not_davinci_template_1.jsonl"] --> B
    B --> D["GPT-3 API"]
    D --> B
    B --> E["machine_generated_instances.jsonl"]
    E --> F["prepare_for_finetuning.py"]
    
    subgraph "Input Data Structure"
        G["instruction: text"]
        H["instruction_metadata: object"]
        I["most_similar: array"]
        J["avg_similarity_score: number"]
    end
    
    subgraph "Output Data Structure"
        K["instruction: text"]
        L["raw_instances: text"]
        M["instance_metadata: object"]
        N["instruction_metadata: object"]
        O["most_similar: array"]
        P["avg_similarity_score: number"]
    end
```

Sources: [self_instruct/generate_instances.py:83-93](), [self_instruct/generate_instances.py:156-168](), [scripts/generate_instances.sh:3-6]()

## Configuration Options

The Instance Generation component offers several configuration options through command-line arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--batch_dir` | (required) | Directory where batch files are stored |
| `--input_file` | "machine_generated_instructions.jsonl" | Input file with instructions |
| `--output_file` | "machine_generated_instances.jsonl" | Output file for generated instances |
| `--num_instructions` | (all) | Limit number of instructions to process |
| `--max_instances_to_generate` | 5 | Maximum instances to generate per instruction |
| `--generation_tasks_only` | False | If true, only process generation tasks |
| `--classification_tasks_only` | False | If true, only process classification tasks |
| `--engine` | "davinci" | The GPT-3 engine to use |
| `--request_batch_size` | 5 | Number of requests to send in each batch |
| `--api_key` | (environment) | OpenAI API key |
| `--organization` | (default) | OpenAI organization ID |

Sources: [self_instruct/generate_instances.py:16-77](), [scripts/generate_instances.sh:3-9]()

## Example Instance Generation Process

Below is an example of how the Instance Generation component works for a single instruction:

```mermaid
flowchart TD
    A["Instruction: 'Write a poem about nature'"] --> B["Check if classification task"]
    B -->|"No"| C["Apply generation template"]
    C --> D["Create prompt for GPT-3"]
    D --> E["GPT-3 API call"]
    E --> F["Parse response"]
    F --> G["Store as 'raw_instances'"]
    
    subgraph "Example GPT-3 Response"
        H["Example 1:
Input: Write a poem about mountains.
Output: Majestic peaks reaching high...
        
Example 2:
Input: Write a poem about the ocean.
Output: Waves crash upon the shore..."]
    end
```

Sources: [self_instruct/generate_instances.py:134-140](), [self_instruct/generate_instances.py:156-162]()

## Error Handling and Resumption

The Instance Generation component includes functionality to resume processing from interruptions by checking for existing outputs. If an instruction has already been processed, the system will use the existing data rather than making a new API call.

```mermaid
flowchart TD
    A["Start Processing"] --> B{"Output file exists?"}
    B -->|Yes| C["Load existing results"]
    B -->|No| D["Create new output file"]
    C --> E["Skip already processed instructions"]
    D --> F["Process all instructions"]
    E --> G["Continue with remaining instructions"]
    F --> H["Process complete"]
    G --> H
```

Sources: [self_instruct/generate_instances.py:107-117](), [self_instruct/generate_instances.py:123-131]()

## Integration with Self-Instruct System

The Instance Generation component is integrated with the broader Self-Instruct system as shown below:

```mermaid
flowchart LR
    A["bootstrap_instructions.py"] --> B["machine_generated_instructions.jsonl"]
    C["identify_clf_or_not.py"] --> D["is_clf_or_not_davinci_template_1.jsonl"]
    
    B --> E["generate_instances.py"]
    D --> E
    E --> F["machine_generated_instances.jsonl"]
    F --> G["prepare_for_finetuning.py"]
    
    subgraph "Instance Generation"
        E
    end
    
    style E stroke-width:2px,stroke-dasharray: 5 5
```

The Instance Generation component takes input from both the instruction generation and classification detection phases, and its output is used in the data preparation phase.

Sources: [self_instruct/generate_instances.py:1-170](), [scripts/generate_instances.sh:1-9]()

## Summary

The Instance Generation component transforms abstract instructions into concrete examples by leveraging GPT-3 to generate input-output pairs. By using different templates for classification and generation tasks, the system ensures appropriate examples are created for each instruction type. The generated instances form the basis for the fine-tuning data used to improve the instruction-following capabilities of language models.

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/prepare_for_finetuning.sh](scripts/prepare_for_finetuning.sh)
- [self_instruct/prepare_for_finetuning.py](self_instruct/prepare_for_finetuning.py)

</details>



The Data Preparation module is a critical component of the Self-Instruct system that processes, filters, and formats the generated instruction-instance pairs to create high-quality data suitable for fine-tuning language models. This page explains how the system transforms raw generated instances into properly formatted training data.

For information about generating the instances that serve as input to this module, see [Instance Generation](#3.3).

## Overview

The Data Preparation component serves as a bridge between the raw generated data and the fine-tuning process by:

1. Loading machine-generated instances and their classification types
2. Parsing and filtering these instances to ensure quality
3. Formatting the instances into prompt-completion pairs suitable for GPT-3 fine-tuning
4. Optionally incorporating seed tasks into the training data

```mermaid
flowchart TD
    A["Generated Instances"] --> B["Data Preparation"]
    C["Classification Types"] --> B
    D["Seed Tasks (Optional)"] --> B
    B --> E["Parsed & Filtered Instances"]
    E --> F["Encoding for Fine-tuning"]
    F --> G["GPT-3 Fine-tuning Data"]
    
    subgraph "Data Preparation Process"
        B
        E
        F
    end
    
    style B stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [self_instruct/prepare_for_finetuning.py:194-304]()

## Input Data

The Data Preparation module requires two primary inputs:

1. **Machine-generated instances**: JSON files containing raw instruction-instance pairs generated in the previous stage
2. **Classification type information**: Files indicating whether each instruction represents a classification task

Optionally, it can also include human-written seed tasks in the final dataset.

```mermaid
flowchart LR
    A["machine_generated_instances.jsonl"] --> D["prepare_for_finetuning.py"]
    B["is_clf_or_not_*.jsonl"] --> D
    C["seed_tasks.jsonl (Optional)"] --> D
    
    D --> E["gpt3_finetuning_data.jsonl"]
    D --> F["all_generated_instances.jsonl"]
    D --> G["sampled_generated_instances_*.jsonl"]
```

Sources: [self_instruct/prepare_for_finetuning.py:14-51](), [scripts/prepare_for_finetuning.sh:1-8]()

## Instance Parsing and Filtering

The module parses instances differently depending on whether they're classification or generation tasks:

### Parsing Process

```mermaid
flowchart TB
    A["Raw Instances"] --> B{"Is Classification?"}
    B -- "Yes" --> C["parse_instances_for_classification_task()"]
    B -- "No" --> D["parse_instances_for_generation_task()"]
    
    C --> E["Filter Invalid Instances"]
    D --> E
    E --> F["Filter Duplicate Instances"]
    F --> G["Filtered Instruction-Input-Output Triples"]
    
    subgraph "Instance Parsing Logic"
        C
        D
        E["filter_invalid_instances()"]
        F["filter_duplicate_instances()"]
    end
```

Sources: [self_instruct/prepare_for_finetuning.py:127-191]()

### Filtering Criteria

The system applies several filtering rules to ensure high-quality data:

1. **Invalid instances filtering**:
   - Removes instances with empty outputs
   - Removes instances where input and output are identical
   - Removes instances where input or output ends with a colon (likely incomplete)

2. **Duplicate instances filtering**:
   - Removes exact duplicates
   - Removes instances with the same input but different outputs (for consistent learning)

Sources: [self_instruct/prepare_for_finetuning.py:110-140]()

## Encoding for Fine-tuning

After filtering, the module formats the instances into prompt-completion pairs suitable for GPT-3 fine-tuning.

### Encoding Templates

The system uses multiple templates to format the instruction-input-output triples, which helps improve model robustness by exposing it to various instruction formats:

```mermaid
flowchart TD
    A["Instruction-Input-Output Triple"] --> B{"Has Input?"}
    B -- "Yes" --> C["Random Template with Input"]
    B -- "No" --> D["Random Template without Input"]
    
    C --> E["Prompt-Completion Pair"]
    D --> E
    
    subgraph "encode_instance() Function"
        B
        C
        D
    end
```

For instances with input:
```
{instruction}\nInput: {input}\nOutput: {output}
{instruction}\n\nInput: {input}\n\nOutput: {output}
Task: {instruction}\nInput: {input}\nOutput: {output}
... (and several other variations)
```

For instances without input:
```
{instruction} Output: {output}
{instruction}\nOutput: {output}
{instruction}\n\nOutput: {output}
... (and several other variations)
```

Sources: [self_instruct/prepare_for_finetuning.py:54-92]()

## Process Flow

The complete data preparation process follows these steps:

```mermaid
sequenceDiagram
    participant I as Input Files
    participant P as prepare_for_finetuning.py
    participant O as Output Files
    
    I->>P: Load generated tasks
    I->>P: Load classification types
    
    P->>P: Match tasks with classification types
    
    loop For each task
        P->>P: Parse instances based on task type
        P->>P: Filter invalid instances
        P->>P: Filter duplicate instances
        P->>P: Sample max 5 instances per task
    end
    
    alt Include seed tasks
        I->>P: Load seed tasks
        P->>P: Add seed task instances
    end
    
    P->>P: Encode instances using templates
    P->>P: Remove duplicate prompt-completion pairs
    P->>P: Shuffle instances
    
    P->>O: Save all_generated_instances.jsonl
    P->>O: Save gpt3_finetuning_data.jsonl
    
    alt If num_instructions specified
        P->>P: Sample specified number of instructions
        P->>O: Save sampled_generated_instances.jsonl
    end
```

Sources: [self_instruct/prepare_for_finetuning.py:194-304]()

## Data Statistics and Metrics

The module provides several statistics about the processed data:

1. Total number of instances saved
2. Number of unique instructions
3. Number of classification instructions
4. Number of non-classification instructions

These metrics help assess the diversity and balance of the dataset for fine-tuning.

Sources: [self_instruct/prepare_for_finetuning.py:241-247]()

## Preprocessing Optimizations

The system includes several optimizations to improve the quality of the training data:

1. **Input preprocessing**: Randomly removes field names before colons and replaces double newlines with single newlines to increase data variety
2. **Instance limiting**: Samples a maximum of 5 instances per task to prevent over-representation of any single instruction type
3. **Optional instruction sampling**: Can limit the dataset to a specified number of randomly sampled instructions

Sources: [self_instruct/prepare_for_finetuning.py:269-285]()

## Code Structure and Implementation

```mermaid
classDiagram
    class prepare_for_finetuning {
        +parse_args()
        +encode_instance()
        +parse_input_output()
        +filter_duplicate_instances()
        +filter_invalid_instances()
        +parse_instances_for_generation_task()
        +parse_instances_for_classification_task()
        +main()
    }
    
    class main_process {
        Load generated tasks
        Load classification types
        Process each task
        Include seed tasks (optional)
        Encode for fine-tuning
        Remove duplicates and shuffle
        Save output files
    }
    
    prepare_for_finetuning --> main_process : contains
```

The main functions in `prepare_for_finetuning.py`:

- `parse_args()`: Processes command-line arguments
- `encode_instance()`: Formats instruction-input-output triples into prompt-completion pairs
- `parse_input_output()`: Extracts input and output from response text
- `filter_duplicate_instances()`: Removes duplicate instances
- `filter_invalid_instances()`: Removes invalid instances
- `parse_instances_for_generation_task()`: Parses instances for generation tasks
- `parse_instances_for_classification_task()`: Parses instances for classification tasks

Sources: [self_instruct/prepare_for_finetuning.py:1-304]()

## Usage

To run the data preparation process, you can use the provided shell script or run the Python script directly with appropriate parameters:

Using the shell script:
```bash
./scripts/prepare_for_finetuning.sh
```

Using the Python script:
```bash
python self_instruct/prepare_for_finetuning.py \
    --instance_files data/gpt3_generations/machine_generated_instances.jsonl \
    --classification_type_files data/gpt3_generations/is_clf_or_not_davinci_template_1.jsonl \
    --output_dir data/gpt3_generations/finetuning_data \
    --include_seed_tasks \
    --seed_tasks_path data/seed_tasks.jsonl
```

Sources: [scripts/prepare_for_finetuning.sh:1-8]()

## Output Data Format

The final output is a JSONL file (`gpt3_finetuning_data.jsonl`) containing prompt-completion pairs suitable for GPT-3 fine-tuning:

```json
{"prompt": "Classify this email as spam or not spam.\n\nInput: Dear sir, I am a prince from Nigeria and I need your help...\n\nOutput:", "completion": " spam<|endoftext|>"}
{"prompt": "Summarize the following text in one sentence.\n\nInput: The quick brown fox jumps over the lazy dog...\n\nOutput:", "completion": " A fox quickly jumps over a lazy dog.<|endoftext|>"}
```

The module also saves intermediate files:
- `all_generated_instances.jsonl`: All valid instruction-input-output triples
- `sampled_generated_instances_*.jsonl`: A sample of instances if instruction limiting is applied

Sources: [self_instruct/prepare_for_finetuning.py:234-304]()

## Integration with Other Components

The Data Preparation module serves as a bridge between Instance Generation and Fine-tuning in the Self-Instruct pipeline:

```mermaid
flowchart LR
    A["Instance Generation"] -->|machine_generated_instances.jsonl| B["Data Preparation"]
    C["Classification Detection"] -->|is_clf_or_not_*.jsonl| B
    D["Seed Tasks"] -->|seed_tasks.jsonl| B
    B -->|gpt3_finetuning_data.jsonl| E["Fine-tuning"]
    
    style B stroke-width:2px
```

Sources: [self_instruct/prepare_for_finetuning.py:1-304](), [scripts/prepare_for_finetuning.sh:1-8]()

---

# Page: Fine-Tuning

# Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/finetune_gpt3.sh](scripts/finetune_gpt3.sh)

</details>



## Purpose and Scope

This page details the fine-tuning component of the Self-Instruct system, which represents the final stage in the data pipeline. After generating instructions, detecting classification tasks, generating instances, and preparing the data, this component uses the processed data to fine-tune a language model (specifically GPT-3) to improve its instruction-following capabilities. For information about how data is prepared for fine-tuning, see [Data Preparation](#3.4).

## Overview

The fine-tuning process takes the prepared instruction-instance pairs and uses them to train a GPT-3 model through the OpenAI API. This step transforms the collected and processed data into an improved language model that can better follow instructions.

```mermaid
flowchart LR
    A["Prepared Data
    (gpt3_finetuning_data.jsonl)"] --> B["OpenAI Fine-Tuning API"]
    B --> C["Fine-tuned
    GPT-3 Model"]
    
    subgraph "Fine-Tuning Process"
        B
    end
```

Sources: [README.md:25-27](), [scripts/finetune_gpt3.sh:1-11]()

## Data Format Requirements

The fine-tuning component expects data in the specific format required by OpenAI's fine-tuning API. This format consists of:

1. Training data in a JSONL file where each line contains:
   - A prompt field (containing the instruction and any input)
   - A completion field (containing the expected output)

The data preparation step (detailed in section 3.4) ensures that the generated instruction-instance pairs are properly formatted for this stage.

```mermaid
flowchart TD
    A["Data Preparation Component"] --> B["gpt3_finetuning_data.jsonl"]
    B --> C["OpenAI Data Preparation Tool"]
    C --> D["Fine-Tuning Process"]
    
    subgraph "Fine-Tuning Data Flow"
        B
        C
        D
    end
```

Sources: [README.md:25-27](), [scripts/finetune_gpt3.sh:4]()

## Implementation Details

The fine-tuning process is implemented in a simple shell script that handles the interaction with OpenAI's API. The script performs two main functions:

1. Prepares the data using OpenAI's data preparation tool
2. Creates a fine-tuning job with specific parameters

### Script Parameters

The script accepts two command-line arguments:
- `$1`: Path to the training file (JSONL format)
- `$2`: Name for the experiment (used as a suffix for the model name)

### Code Structure

The fine-tuning implementation is contained in a single shell script:

| File | Purpose |
|------|---------|
| `scripts/finetune_gpt3.sh` | Executes the fine-tuning process through OpenAI's API |

Sources: [scripts/finetune_gpt3.sh:1-11]()

## Fine-Tuning Configuration

The fine-tuning process uses the following configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model` | `davinci` | The base GPT-3 model to fine-tune |
| `n_epochs` | `2` | Number of training epochs |
| `prompt_loss_weight` | `0` | Weight of the prompt loss (set to 0 to focus on completion accuracy) |

```mermaid
flowchart TD
    A["finetune_gpt3.sh"] --> B["OpenAI tools
    fine_tunes.prepare_data"]
    A --> C["OpenAI API
    fine_tunes.create"]
    
    C --> D["Base Model: davinci"]
    C --> E["Epochs: 2"]
    C --> F["Prompt Loss Weight: 0"]
    C --> G["Model Suffix: $EXPERIMENT_NAME"]
    
    B --> |"Prepared File"| C
```

Sources: [scripts/finetune_gpt3.sh:6-11]()

## Integration with OpenAI API

The fine-tuning component integrates directly with OpenAI's API using their command-line tools. This integration consists of two main steps:

1. **Data Preparation**: The script first calls `openai tools fine_tunes.prepare_data` to validate and format the training data.
2. **Fine-Tuning Job Creation**: It then calls `openai api fine_tunes.create` to initiate the fine-tuning job with the specified parameters.

```mermaid
sequenceDiagram
    participant User
    participant Script as "finetune_gpt3.sh"
    participant OpenAITools as "OpenAI Data Preparation Tool"
    participant OpenAIAPI as "OpenAI Fine-Tuning API"
    participant Model as "Fine-tuned GPT-3 Model"
    
    User->>Script: Execute with training file and experiment name
    Script->>OpenAITools: Prepare training data
    OpenAITools-->>Script: Validation complete
    Script->>OpenAIAPI: Create fine-tuning job
    OpenAIAPI-->>Script: Job initiated
    OpenAIAPI->>Model: Train for 2 epochs
    Model-->>User: Improved instruction-following capabilities
```

Sources: [scripts/finetune_gpt3.sh:4-11]()

## Code to System Mapping

The following diagram maps the fine-tuning code components to their corresponding system functions:

```mermaid
flowchart TD
    A["Self-Instruct Fine-Tuning System"] --> B["Data Input Component"]
    A --> C["OpenAI Integration Component"]
    A --> D["Configuration Component"]
    
    B --> B1["TRAIN_FILE
    parameter"]
    C --> C1["openai tools
    fine_tunes.prepare_data"]
    C --> C2["openai api
    fine_tunes.create"]
    D --> D1["model=davinci"]
    D --> D2["n_epochs=2"]
    D --> D3["prompt_loss_weight=0"]
    D --> D4["EXPERIMENT_NAME
    parameter"]
    
    subgraph "scripts/finetune_gpt3.sh"
        B1
        C1
        C2
        D1
        D2
        D3
        D4
    end
```

Sources: [scripts/finetune_gpt3.sh:1-11]()

## Data Flow in the Fine-Tuning Process

The data flow in the fine-tuning process is straightforward, with the prepared data being transformed into a fine-tuned model:

```mermaid
flowchart LR
    A["prepare_for_finetuning.sh"] --> B["gpt3_finetuning_data.jsonl"]
    B --> C["finetune_gpt3.sh"]
    C --> D["OpenAI Fine-Tuning API"]
    D --> E["Fine-tuned GPT-3 Model"]
    
    subgraph "Input"
        B
    end
    
    subgraph "Processing"
        C
        D
    end
    
    subgraph "Output"
        E
    end
```

Sources: [README.md:41-53](), [scripts/finetune_gpt3.sh:1-11]()

## Usage Instructions

To use the fine-tuning component:

1. Ensure you have processed your data with the previous pipeline components (instruction generation, classification detection, instance generation, and data preparation)
2. Run the fine-tuning script with the appropriate parameters:

```
./scripts/finetune_gpt3.sh [path_to_training_file] [experiment_name]
```

For example:
```
./scripts/finetune_gpt3.sh data/finetuning/self_instruct_221203 self_instruct
```

The script will handle the data preparation and submission to OpenAI's fine-tuning API. After the fine-tuning job completes, you can access your model through the OpenAI API by referencing its name (`davinci:[experiment_name]`).

Sources: [README.md:25-27](), [README.md:41-53](), [scripts/finetune_gpt3.sh:1-11]()

## Conclusion

The fine-tuning component represents the culmination of the Self-Instruct pipeline, where all the generated and processed instruction data is used to improve a language model's ability to follow instructions. By leveraging OpenAI's fine-tuning API with specific configurations, this component transforms the raw data into a more capable instruction-following model.

Sources: [README.md:3-21](), [README.md:25-27]()

---

# Page: API Integration

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [self_instruct/bootstrap_instructions.py](self_instruct/bootstrap_instructions.py)
- [self_instruct/gpt3_api.py](self_instruct/gpt3_api.py)

</details>



This page documents how the Self-Instruct system integrates with the OpenAI GPT-3 API, which is a critical component for generating instructions, identifying classification tasks, and creating input-output instances. This documentation covers the API interaction layer, authentication, error handling, and usage patterns across the Self-Instruct workflow.

For information about the actual instruction generation process, see [Instruction Generation](#3.1). For information about fine-tuning the model with the generated data, see [Fine-Tuning](#3.5).

## Overview of API Integration

The Self-Instruct system relies heavily on OpenAI's GPT-3 API to power its bootstrapping process. The API is used to:

1. Generate new instructions based on seed tasks
2. Identify whether instructions represent classification tasks
3. Generate input-output instances for each instruction
4. Fine-tune models with the prepared data

The integration is designed to be robust, with error handling and retry mechanisms to accommodate API rate limits and unexpected failures.

```mermaid
flowchart TD
    A["Self-Instruct Components"] --> B["API Integration Layer\n(gpt3_api.py)"]
    B --> C["OpenAI GPT-3 API"]
    C --> D["Response Processing"]
    D --> E["Error Handling"]
    D --> F["Data Transformation"]
    F --> G["Instruction Generation\nClassification Detection\nInstance Generation"]

    subgraph "API Authentication"
        H["API Key\n(Parameter or Environment)"]
        I["Organization ID\n(Optional)"]
    end

    H --> B
    I --> B
```

Sources: [self_instruct/gpt3_api.py:1-66]()

## Core API Interaction Module

The heart of API integration is the `make_requests()` function in `gpt3_api.py`. This function handles all aspects of GPT-3 API interaction, from authentication to response processing.

### Function Signature and Parameters

```python
def make_requests(
    engine, prompts, max_tokens, temperature, top_p, 
    frequency_penalty, presence_penalty, stop_sequences, 
    logprobs, n, best_of, retries=3, api_key=None, organization=None
)
```

This function encapsulates all parameters supported by the OpenAI Completion API, providing a standardized interface for all system components that need to interact with GPT-3.

| Parameter | Description | Default |
|-----------|-------------|---------|
| engine | The GPT-3 engine to use (e.g., "davinci") | Required |
| prompts | Single prompt or list of prompts | Required |
| max_tokens | Maximum number of tokens to generate | Required |
| temperature | Controls randomness (0-1) | Required |
| top_p | Nucleus sampling parameter | Required |
| frequency_penalty | Penalizes token repetition | Required |
| presence_penalty | Penalizes tokens already present | Required |
| stop_sequences | Sequences that stop generation | Required |
| logprobs | Number of log probabilities to return | Required |
| n | Number of completions per prompt | Required |
| best_of | Number of completions to generate and return best of | Required |
| retries | Number of retry attempts for failed requests | 3 |
| api_key | OpenAI API key (falls back to environment variable) | None |
| organization | OpenAI organization ID | None |

Sources: [self_instruct/gpt3_api.py:11-14]()

### Authentication Mechanism

The module supports authentication through:

1. Explicit API key parameter
2. Environment variable (OPENAI_API_KEY)
3. Organization ID for multi-team OpenAI accounts

```mermaid
flowchart LR
    A["API Request"] --> B{"API Key\nProvided?"}
    B -->|"Yes"| C["Use Provided Key"]
    B -->|"No"| D["Use Environment Variable\nOPENAI_API_KEY"]
    C --> E["Configure openai.api_key"]
    D --> E
    E --> F{"Organization\nProvided?"}
    F -->|"Yes"| G["Set openai.organization"]
    F -->|"No"| H["Use Default Organization"]
    G --> I["Make API Call"]
    H --> I
```

Sources: [self_instruct/gpt3_api.py:16-20]()

## Error Handling and Resilience

The API integration implements robust error handling to ensure system reliability, even when faced with API limitations or network issues.

### Retry Mechanism with Exponential Backoff

When an API call fails, the system:

1. Captures the exception
2. Waits for a backoff period (starting at 30 seconds)
3. Increases the backoff time by 50% for each retry
4. Limits retries to the configured maximum (default: 3)

### Context Length Adaptation

For errors related to prompt length:

1. Detects "Please reduce your prompt" errors
2. Automatically reduces the target token length by 20%
3. Retries the request with the reduced length

```mermaid
flowchart TD
    A["API Request"] --> B{"Request\nSuccessful?"}
    B -->|"Yes"| C["Return Response"]
    B -->|"No"| D{"Context Length\nError?"}
    D -->|"Yes"| E["Reduce Target Length\nby 20%"]
    E --> A
    D -->|"No"| F["Wait for Backoff Period"]
    F --> G["Increase Backoff Time\nby 50%"]
    G --> H{"Retry Count\n< Max Retries?"}
    H -->|"Yes"| A
    H -->|"No"| I["Return Error"]
```

Sources: [self_instruct/gpt3_api.py:21-48]()

## Response Processing

The API integration standardizes response handling regardless of whether a single prompt or batch of prompts is provided.

### Response Format

For each prompt, the system returns a dictionary containing:

```json
{
  "prompt": "The original prompt text",
  "response": {
    "choices": [
      {
        "text": "Generated text",
        "finish_reason": "stop",
        "logprobs": { ... }
      }
    ]
  },
  "created_at": "Timestamp"
}
```

### Batch Processing

When processing multiple prompts:

1. Each prompt is processed individually
2. Results are collected into a list of response objects
3. The structure maintains the relationship between prompts and their responses

Sources: [self_instruct/gpt3_api.py:50-66]()

## Integration in the Self-Instruct Workflow

The API integration is used by multiple components in the Self-Instruct system, each with specific configurations and purposes.

```mermaid
flowchart TD
    A["Seed Tasks"] --> B["Instruction Generation\n(bootstrap_instructions.py)"]
    B --> C["API Integration\n(make_requests)"]
    C --> D["New Instructions"]
    
    E["Instructions"] --> F["Classification Detection\n(identify_clf_or_not.py)"]
    F --> G["API Integration\n(make_requests)"]
    G --> H["Classification Metadata"]
    
    I["Instructions +\nClassification Info"] --> J["Instance Generation\n(generate_instances.py)"]
    J --> K["API Integration\n(make_requests)"]
    K --> L["Input-Output Instances"]
    
    M["Prepared Data"] --> N["Fine-tuning\n(finetune_gpt3.sh)"]
    N --> O["API Integration\n(OpenAI Fine-tuning API)"]
    O --> P["Fine-tuned Model"]
```

Sources: [self_instruct/bootstrap_instructions.py:173-187]()

### Instruction Generation Configuration

When generating new instructions, the API is configured with:

- Temperature: 0.7 (moderate randomness)
- Top p: 0.5 (nucleus sampling)
- Presence penalty: 2 (strong penalty for repetition)
- Stop sequences: ["\n\n", "\n16", "16.", "16 ."] (to limit generation scope)

```python
results = make_gpt3_requests(
    engine=args.engine,
    prompts=batch_inputs,
    max_tokens=1024,
    temperature=0.7,
    top_p=0.5,
    frequency_penalty=0,
    presence_penalty=2,
    stop_sequences=["\n\n", "\n16", "16.", "16 ."],
    logprobs=1,
    n=1,
    best_of=1,
    api_key=args.api_key,
    organization=args.organization,
)
```

Sources: [self_instruct/bootstrap_instructions.py:173-187]()

## Command-Line Interface

The `gpt3_api.py` module also provides a standalone command-line interface for batch processing of prompts.

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| --input_file | File containing prompts | Required |
| --output_file | File to save responses | Required |
| --engine | GPT-3 engine to use | Required |
| --max_tokens | Maximum tokens to generate | 500 |
| --temperature | Controls randomness | 0.7 |
| --top_p | Nucleus sampling parameter | 0.5 |
| --frequency_penalty | Token repetition penalty | 0 |
| --presence_penalty | Token presence penalty | 0 |
| --stop_sequences | Sequences to stop generation | ["\n\n"] |
| --logprobs | Log probability count | 5 |
| --n | Completions per prompt | Required |
| --best_of | Generate and return best of n | Required |
| --use_existing_responses | Reuse existing responses | False |
| --request_batch_size | Batch size for requests | 20 |

### Batch Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Loader as "Input Loader"
    participant API as "API Integration Layer"
    participant Writer as "Output Writer"
    
    User->>CLI: "Execute with parameters"
    CLI->>Loader: "Load prompts from input file"
    
    loop For each batch of prompts
        Loader->>CLI: "Batch of prompts"
        CLI->>API: "make_requests()"
        API->>CLI: "Response data"
        CLI->>Writer: "Write responses to output file"
    end
    
    Writer->>User: "Complete output file"
```

Sources: [self_instruct/gpt3_api.py:69-149](), [self_instruct/gpt3_api.py:152-193]()

## Best Practices for API Integration

Based on the implementation in the Self-Instruct system, here are recommended best practices for OpenAI API integration:

1. **Handle API Failures Gracefully**
   - Implement retry logic with exponential backoff
   - Adapt to context length errors by reducing target length

2. **Optimize API Usage**
   - Batch requests when possible to reduce API calls
   - Cache and reuse existing responses to minimize costs

3. **Configure Generation Parameters Appropriately**
   - Use appropriate temperature settings based on the task
   - Set proper stop sequences to control output format

4. **Secure API Credentials**
   - Support multiple authentication methods
   - Allow for organization ID specification

5. **Standardize Response Processing**
   - Create consistent output formats
   - Include metadata like timestamps for traceability

Sources: [self_instruct/gpt3_api.py:1-66](), [self_instruct/bootstrap_instructions.py:173-187]()

## API Usage in Scripts

The Self-Instruct system includes several shell scripts that use the API integration for different purposes:

1. **generate_instructions.sh** - Generates new instructions from seed tasks
2. **is_clf_or_not.sh** - Identifies classification tasks using the API
3. **generate_instances.sh** - Creates instances for each instruction
4. **finetune_gpt3.sh** - Uses the OpenAI fine-tuning API to train models

These scripts encapsulate common API usage patterns and provide convenient entry points for the system's primary functions.

Sources: [README.md:38-53]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [human_eval/README.md](human_eval/README.md)
- [human_eval/user_oriented_instructions.jsonl](human_eval/user_oriented_instructions.jsonl)

</details>



The Evaluation Framework in Self-Instruct provides a methodical approach for assessing how well language models follow natural language instructions. Unlike traditional NLP benchmarks that focus on well-studied tasks, this framework evaluates models on practical, user-oriented tasks that better reflect real-world applications.

Sources: [README.md:32-33](), [human_eval/README.md:1-7]()

## Purpose and Components

The Self-Instruct Evaluation Framework consists of:

1. A curated dataset of 252 expert-written user-oriented tasks
2. A methodology for evaluating model responses to these tasks
3. Prediction files from various models for comparative analysis

This framework allows researchers to measure improvements in instruction-following capabilities after fine-tuning with Self-Instruct, providing a means to quantify the effectiveness of the approach.

Sources: [human_eval/README.md:3-7]()

## Integration with Self-Instruct System

The Evaluation Framework serves as the final stage in the Self-Instruct pipeline, assessing whether the generated instructions and fine-tuning process actually improve the model's instruction-following capabilities.

**Diagram: Evaluation Framework in Self-Instruct Pipeline**

```mermaid
flowchart TD
    A["data/seed_tasks.jsonl"] --> B["Instruction Generation"]
    B --> C["Classification Detection"]
    C --> D["Instance Generation"]
    D --> E["Data Preparation"]
    E --> F["Fine-tuning"]
    F --> G["Fine-tuned Model"]
    G --> H["Evaluation Framework"]
    H --> I["human_eval/user_oriented_instructions.jsonl"]
    I --> J["Model Predictions"]
    J --> K["human_eval/predictions/*.jsonl"]
    K --> L["Performance Assessment"]
```

Sources: [README.md:15-19](), [README.md:32-33]()

## Evaluation Dataset Structure

The evaluation dataset is stored in `human_eval/user_oriented_instructions.jsonl` and contains 252 instructions designed to test a wide range of instruction-following capabilities. Each entry in the dataset follows a consistent structure.

**Diagram: Evaluation Data Structure**

```mermaid
flowchart TD
    A["Task Entry in JSONL"] --> B["id: unique identifier"]
    A --> C["motivation_app: application context"]
    A --> D["instruction: task description"]
    A --> E["instances: array of examples"]
    E --> F["input: task input"]
    E --> G["output: expected output"]
```

**Sample task from the dataset:**

```json
{
  "id": "user_oriented_task_0",
  "motivation_app": "Grammarly",
  "instruction": "The sentence you are given might be too wordy, complicated, or unclear. Rewrite the sentence and make your writing clearer by keeping it concise. Whenever possible, break complex sentences into multiple sentences and eliminate unnecessary words.",
  "instances": [
    {
      "input": "If you have any questions about my rate or if you find it necessary to increase or decrease the scope for this project, please let me know.",
      "output": "If you have any questions about my rate or find it necessary to increase or decrease this project's scope, please let me know."
    }
  ]
}
```

Sources: [human_eval/user_oriented_instructions.jsonl:1-7]()

## Task Diversity

The tasks in the evaluation dataset cover a diverse range of applications and scenarios, including:

| Application Type | Examples | Task Count |
|-----------------|----------|------------|
| Writing assistance | Grammarly, editing, proofreading | 26 |
| Email & communication | Gmail, message composition | 18 |
| Social media | Twitter, LinkedIn, Reddit | 22 |
| Programming & technical | StackOverflow, GitHub, coding assistance | 23 |
| E-commerce | Amazon, product descriptions | 12 |
| Media & content | Netflix, Spotify recommendations | 19 |
| Educational | Coursera, learning assistance | 14 |
| Productivity | MS Office, Notion, calendars | 20 |
| Reference | Wikipedia, dictionaries | 18 |
| Other applications | Travel, weather, specialized tools | 80 |

This diversity ensures that the evaluation framework tests a model's ability to handle various types of instructions across different domains and contexts.

Sources: [human_eval/user_oriented_instructions.jsonl]()

## Evaluation Process

The evaluation process follows a structured workflow from task selection to performance assessment.

**Diagram: Evaluation Framework Workflow**

```mermaid
flowchart TD
    A["human_eval/user_oriented_instructions.jsonl"] --> B["Model Inference"]
    B --> C["Generate Predictions"]
    C --> D["Store in human_eval/predictions/*.jsonl"]
    D --> E["Human Evaluation"]
    E --> F["Quantitative & Qualitative Assessment"]
```

The evaluation process follows these steps:

1. **Task Selection**: Each task from `human_eval/user_oriented_instructions.jsonl` provides an instruction, input, and expected output
2. **Model Inference**: The instruction and input are fed to the model being evaluated
3. **Response Generation**: The model generates responses based on the instructions
4. **Response Storage**: Responses are saved in prediction files in the `human_eval/predictions/` directory
5. **Human Evaluation**: Human evaluators assess the model's performance by comparing its outputs with expected results
6. **Performance Analysis**: Results are analyzed to measure the model's instruction-following capability

Sources: [human_eval/README.md:5-7]()

## Available Model Predictions

The repository includes prediction files from several models for comparison:

| Model | Prediction File | Description |
|-------|----------------|-------------|
| Base davinci | `human_eval/predictions/davinci_predictions.jsonl` | Original GPT-3 model without instruction tuning |
| text-davinci variants | `human_eval/predictions/text-davinci-00*_predictions.jsonl` | Different versions of OpenAI's text-davinci models |
| Self-Instruct tuned | `human_eval/predictions/davinci-self-instruct_predictions.jsonl` | davinci fine-tuned with Self-Instruct data |
| SuperNI tuned | `human_eval/predictions/davinci-superni-ft_predictions.jsonl` | davinci fine-tuned on SuperNatural Instructions |

These prediction files allow researchers to compare the performance of different models on identical tasks, providing a basis for evaluating the effectiveness of Self-Instruct fine-tuning.

Sources: [human_eval/README.md:7]()

## Using the Evaluation Framework

To evaluate a new model using this framework:

1. **Prepare the tasks**: Load the 252 tasks from `human_eval/user_oriented_instructions.jsonl`
2. **Generate responses**: For each task:
   - Extract the instruction and input
   - Feed them to your model
   - Collect the model's generated output
3. **Store predictions**: Save the outputs in a structured format similar to the existing prediction files
4. **Conduct evaluation**: Compare your model's responses with:
   - Expected outputs in the original dataset
   - Outputs from other models in the prediction files
5. **Assess performance**: Evaluate the quality of responses based on:
   - Accuracy (correctness of the response)
   - Adherence to instructions
   - Completeness of the response
   - Relevance to the task

**Diagram: Model Evaluation Process**

```mermaid
sequenceDiagram
    participant T as Task Entry
    participant M as Model
    participant P as Predictions
    participant E as Evaluation
    
    T->>M: instruction + input
    M->>P: generate response
    P->>E: compare with expected output
    E->>E: assess instruction-following quality
```

Sources: [human_eval/README.md:5-7]()

## Conclusion

The Evaluation Framework provides a robust methodology for assessing a language model's instruction-following capabilities in practical, user-oriented scenarios. By using this framework, researchers can quantitatively measure the improvements gained through Self-Instruct fine-tuning compared to baseline models, demonstrating the effectiveness of the approach for aligning language models with human instructions.

Sources: [README.md:32-33](), [human_eval/README.md:1-7]()

---

# Page: Model Predictions Analysis

# Model Predictions Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [human_eval/predictions/davinci-self-instruct-and-superni-ft_predictions.jsonl](human_eval/predictions/davinci-self-instruct-and-superni-ft_predictions.jsonl)
- [human_eval/predictions/davinci-self-instruct_predictions.jsonl](human_eval/predictions/davinci-self-instruct_predictions.jsonl)
- [human_eval/predictions/davinci-superni-ft_predictions.jsonl](human_eval/predictions/davinci-superni-ft_predictions.jsonl)
- [human_eval/predictions/davinci_predictions.jsonl](human_eval/predictions/davinci_predictions.jsonl)
- [human_eval/predictions/text-davinci-001_predictions.jsonl](human_eval/predictions/text-davinci-001_predictions.jsonl)
- [human_eval/predictions/text-davinci-002_predictions.jsonl](human_eval/predictions/text-davinci-002_predictions.jsonl)
- [human_eval/predictions/text-davinci-003_predictions.jsonl](human_eval/predictions/text-davinci-003_predictions.jsonl)

</details>



This document explains how to analyze and compare predictions generated by different language models in the Self-Instruct system. It covers the prediction data structure, methods for evaluating model performance, and approaches for conducting comparative analysis.

For information about instruction generation and fine-tuning, see [Core Components](#3).

## Purpose and Scope

The Model Predictions Analysis component of the Self-Instruct framework serves to:

1. Evaluate how effectively models follow instructions after fine-tuning
2. Compare performance across different model variants
3. Identify strengths and weaknesses of the Self-Instruct approach
4. Provide insights for improving instruction-following capabilities

This analysis focuses specifically on examining predictions from various GPT-3 model variants, including both base models and those fine-tuned using the Self-Instruct methodology.

## Prediction Data Structure

The model predictions are stored as JSONL files in the `human_eval/predictions/` directory. Each prediction file contains responses from a specific model variant to a consistent set of human evaluation tasks.

### Prediction Entry Format

Each entry in the prediction files has the following structure:

```json
{
  "prompt": "The full prompt given to the model (instruction + input)",
  "instruction": "The task description or instruction",
  "input": "The user input (if applicable)",
  "response": "The model's generated output",
  "target": "The expected or reference answer"
}
```

This consistent structure enables direct comparison between different models' responses to identical tasks.

Sources: [human_eval/predictions/davinci-self-instruct_predictions.jsonl](), [human_eval/predictions/davinci_predictions.jsonl]()

### Diagram: Prediction Data Structure

```mermaid
flowchart TD
    A["PredictionFile"] --> B["PredictionEntry"]
    
    subgraph CodeEntities["Code Entity Space"]
        C["human_eval/predictions/*.jsonl"]
        D["{prompt, instruction, input, response, target}"]
    end
    
    subgraph NaturalLanguage["Natural Language Space"]
        E["Task Description"]
        F["User Input"]
        G["Model Output"]
        H["Reference Answer"]
    end
    
    A -.stored as.-> C
    B -.formatted as.-> D
    
    E -.mapped to.-> D
    F -.mapped to.-> D
    G -.mapped to.-> D
    H -.mapped to.-> D
```

Sources: [human_eval/predictions/davinci-self-instruct-and-superni-ft_predictions.jsonl](), [human_eval/predictions/text-davinci-003_predictions.jsonl]()

## Evaluated Model Variants

The Self-Instruct system evaluates multiple model variants, each with different training characteristics or fine-tuning approaches.

### Available Prediction Files

The following model variants have prediction files available for analysis:

| Model File | Description |
|------------|-------------|
| `davinci_predictions.jsonl` | Base davinci model without Self-Instruct fine-tuning |
| `davinci-self-instruct_predictions.jsonl` | Davinci model fine-tuned with Self-Instruct data |
| `davinci-superni-ft_predictions.jsonl` | Davinci model with alternative fine-tuning approach |
| `davinci-self-instruct-and-superni-ft_predictions.jsonl` | Combined fine-tuning approaches |
| `text-davinci-001_predictions.jsonl` | Earlier version of the davinci model |
| `text-davinci-002_predictions.jsonl` | Intermediate version of the davinci model |
| `text-davinci-003_predictions.jsonl` | Latest version of the davinci model |

Sources: [human_eval/predictions/]()

### Diagram: Model Evaluation Pipeline

```mermaid
flowchart LR
    A["EvaluationTasks"] --> B["ModelInference"]
    B --> C["PredictionFiles"]
    C --> D["AnalysisMethods"]
    
    subgraph CodeEntities["Code Entity Space"]
        E["human_eval/user_oriented_instructions.jsonl"]
        F["davinci_predictions.jsonl"]
        G["davinci-self-instruct_predictions.jsonl"]
        H["davinci-superni-ft_predictions.jsonl"]
        I["text-davinci-00*_predictions.jsonl"]
    end
    
    subgraph NaturalLanguage["Natural Language Space"]
        J["Human Evaluation Instructions"]
        K["Base Model Responses"]
        L["Self-Instruct Model Responses"]
        M["Alternative Fine-Tuning Responses"]
        N["Advanced Model Responses"]
    end
    
    A -.represented as.-> E
    A -.corresponds to.-> J
    
    C -.includes.-> F
    C -.includes.-> G
    C -.includes.-> H
    C -.includes.-> I
    
    F -.contains.-> K
    G -.contains.-> L
    H -.contains.-> M
    I -.contains.-> N
```

Sources: [human_eval/predictions/davinci_predictions.jsonl](), [human_eval/predictions/davinci-self-instruct_predictions.jsonl](), [human_eval/predictions/text-davinci-002_predictions.jsonl]()

## Analysis Methodologies

This section outlines several approaches for analyzing model predictions, which can be adapted based on specific research questions and evaluation goals.

### 1. Instruction Following Assessment

Evaluate how well each model follows the given instructions by examining:

- **Format Adherence**: Whether the response follows the requested format
- **Completeness**: Whether all parts of the instruction were addressed
- **Constraint Compliance**: How well the model adhered to specified constraints

Example scoring rubric for instruction following:

| Model | Format Adherence | Completeness | Constraint Compliance | Total Score |
|-------|----------------|-------------|----------------------|-------------|
| davinci | 0-5 | 0-5 | 0-5 | 0-15 |
| davinci-self-instruct | 0-5 | 0-5 | 0-5 | 0-15 |
| text-davinci-003 | 0-5 | 0-5 | 0-5 | 0-15 |

### 2. Response Quality Evaluation

Assess the quality of model responses based on:

- **Correctness**: Factual accuracy of the content
- **Relevance**: How directly the response addresses the specific task
- **Coherence**: Logical flow and readability
- **Conciseness**: Appropriate level of detail without unnecessary content

Example quality assessment matrix:

| Model | Correctness | Relevance | Coherence | Conciseness | Total Score |
|-------|------------|-----------|-----------|-------------|-------------|
| davinci | 0-5 | 0-5 | 0-5 | 0-5 | 0-20 |
| davinci-self-instruct | 0-5 | 0-5 | 0-5 | 0-5 | 0-20 |
| text-davinci-003 | 0-5 | 0-5 | 0-5 | 0-5 | 0-20 |

### 3. Task-Based Comparative Analysis

Compare models across different instruction types to identify patterns and strengths:

- Which model performs best on specific task categories?
- Are there systematic differences in how models handle certain instruction types?
- What quantifiable improvements does Self-Instruct fine-tuning provide?

Example comparative analysis framework:

| Task Type | davinci | davinci-self-instruct | Performance Delta |
|-----------|---------|----------------------|-------------------|
| Rewriting/Simplification | Score | Score | % improvement |
| Creative Generation | Score | Score | % improvement |
| Factual Response | Score | Score | % improvement |
| Logical Reasoning | Score | Score | % improvement |
| Data Formatting | Score | Score | % improvement |

## Example Analysis

The following example demonstrates how to analyze predictions from different models on the same task:

**Task**: Rewrite a wordy sentence to make it clearer and more concise.

**Input**: "If you have any questions about my rate or if you find it necessary to increase or decrease the scope for this project, please let me know."

| Model | Response | Analysis |
|-------|----------|----------|
| davinci-self-instruct | "If you have any questions about my rate or if you need to change the scope of the project, please let me know." | Simplified phrasing while maintaining core meaning. Moderate improvement in conciseness. |
| davinci | [Lengthy, repetitive response that simply repeated the original sentence multiple times] | Failed to follow the instruction to simplify and be concise. No improvement. |
| text-davinci-003 | "Have questions about my rate? Need to adjust the scope of this project? Let me know." | Achieved highest conciseness, broke into multiple sentences as instructed, transformed into more direct language. |

This comparative analysis demonstrates that the Self-Instruct fine-tuned model better understands and follows the instruction to simplify content compared to the base model, while more advanced models like text-davinci-003 show additional improvements in instruction following.

Sources: [human_eval/predictions/davinci-self-instruct_predictions.jsonl:1-1](), [human_eval/predictions/davinci_predictions.jsonl:1-1](), [human_eval/predictions/text-davinci-003_predictions.jsonl:1-1]()

## Conducting Your Own Analysis

To perform a comprehensive analysis of model predictions:

1. Load the prediction files for all model variants you wish to compare
2. Define clear evaluation criteria aligned with your research questions
3. Score each prediction according to your established criteria
4. Aggregate scores by model variant and task type
5. Perform statistical analysis to identify significant performance differences
6. Visualize results to highlight patterns and insights

This structured analysis approach helps quantify the impact of Self-Instruct fine-tuning and identifies potential areas for improving instruction-following capabilities in language models.

Sources: [human_eval/predictions/]()

## Performance Trends Across Models

Based on examining the prediction files, several general performance trends can be observed:

1. Self-Instruct fine-tuned models typically show improved instruction following compared to base models
2. Models fine-tuned with Self-Instruct data show particularly strong improvements on:
   - Following specific formatting requirements
   - Adhering to constraints mentioned in instructions
   - Maintaining relevance to the original task
3. Later versions of the davinci models (text-davinci-002, text-davinci-003) generally outperform earlier versions
4. The combined approach (davinci-self-instruct-and-superni-ft) often achieves the best performance on complex instruction-following tasks

These observations can guide further refinements to the Self-Instruct methodology and help identify which model variants are most suitable for specific types of instruction-following applications.

Sources: [human_eval/predictions/davinci-self-instruct-and-superni-ft_predictions.jsonl](), [human_eval/predictions/text-davinci-003_predictions.jsonl](), [human_eval/predictions/davinci_predictions.jsonl]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides comprehensive documentation for developers who want to use, extend, or contribute to the Self-Instruct framework. It covers environment setup, system usage, customization options, and troubleshooting tips. For an overview of the Self-Instruct framework, see [Overview](#1). For details about the system architecture, see [System Architecture](#2).

## Environment Setup

### Prerequisites

Before using the Self-Instruct framework, ensure you have:

1. Python 3.7+
2. OpenAI API key (required for generating instructions and instances)
3. Git (for cloning the repository)

### Installation

```bash
# Clone the repository
git clone https://github.com/yizhongw/self-instruct.git
cd self-instruct

# Set up environment variables
export OPENAI_API_KEY=your_api_key_here
```

Sources: [README.md:36-38]()

## System Usage Workflow

The Self-Instruct framework follows a pipeline architecture where each component processes data and passes it to the next component. The following diagram illustrates the high-level workflow:

**Self-Instruct Development Workflow**

```mermaid
flowchart LR
    A["Seed Tasks"] --> B["Instruction Generation"]
    B --> C["Classification Detection"]
    C --> D["Instance Generation"]
    D --> E["Data Preparation"]
    E --> F["Fine-tuning"]
    F --> G["Improved Model"]
    
    I["generate_instructions.sh"] -.-> B
    J["is_clf_or_not.sh"] -.-> C
    K["generate_instances.sh"] -.-> D
    L["prepare_for_finetuning.sh"] -.-> E
    M["finetune_gpt3.sh"] -.-> F
```

Sources: [README.md:39-53]()

### Step 1: Generate Instructions

Run the instruction generation script to create new instructions based on seed tasks.

```bash
./scripts/generate_instructions.sh
```

This script uses `bootstrap_instructions.py` to:
1. Load seed tasks from `data/seed_tasks.jsonl`
2. Generate new instructions using GPT-3
3. Filter out similar or low-quality instructions
4. Save results to `machine_generated_instructions.jsonl`

Sources: [README.md:42-43](), [scripts/generate_instructions.sh]()

### Step 2: Classify Instructions

Run the classification detection script to identify whether each instruction represents a classification task.

```bash
./scripts/is_clf_or_not.sh
```

This uses `identify_clf_or_not.py` to determine if each instruction is a classification task and saves the results to `is_clf_or_not_*.jsonl`.

Sources: [README.md:45-46](), [scripts/is_clf_or_not.sh]()

### Step 3: Generate Instances

Generate input-output pairs for each instruction.

```bash
./scripts/generate_instances.sh
```

This script uses `generate_instances.py` to create instances for each instruction and saves them to `machine_generated_instances.jsonl`.

Sources: [README.md:48-49](), [scripts/generate_instances.sh]()

### Step 4: Prepare Data for Fine-tuning

Process and format the generated data for fine-tuning.

```bash
./scripts/prepare_for_finetuning.sh
```

This script uses `prepare_for_finetuning.py` to filter, process, and reformat the data into a format suitable for fine-tuning GPT-3.

Sources: [README.md:51-52](), [scripts/prepare_for_finetuning.sh]()

### Step 5: Fine-tune the Model

Fine-tune a language model using the prepared data.

```bash
./scripts/finetune_gpt3.sh
```

This script fine-tunes GPT-3 on the prepared data using the OpenAI API.

Sources: [README.md:27](), [scripts/finetune_gpt3.sh]()

## Component Architecture

The following diagram maps the natural language components to code entities:

**Self-Instruct Component Architecture**

```mermaid
graph TD
    A["Seed Tasks\n(data/seed_tasks.jsonl)"] --> B["Instruction Generator\n(bootstrap_instructions.py)"]
    B --> C["Instruction Set\n(machine_generated_instructions.jsonl)"]
    
    C --> D["Classification Detector\n(identify_clf_or_not.py)"]
    D --> E["Classification Info\n(is_clf_or_not_*.jsonl)"]
    
    C --> F["Instance Generator\n(generate_instances.py)"]
    E --> F
    F --> G["Instances\n(machine_generated_instances.jsonl)"]
    
    G --> H["Data Preparer\n(prepare_for_finetuning.py)"]
    A -.-> H
    H --> I["Training Data\n(gpt3_finetuning_data.jsonl)"]
    
    I --> J["Fine-tuner\n(finetune_gpt3.sh)"]
    J --> K["Fine-tuned Model"]
```

Sources: [README.md:39-53]()

## Data Flow Details

The following diagram shows the detailed data flow between components, including file formats and transformations:

**Self-Instruct Data Flow**

```mermaid
sequenceDiagram
    participant ST as "seed_tasks.jsonl"
    participant BI as "bootstrap_instructions.py"
    participant MGI as "machine_generated_instructions.jsonl"
    participant ICON as "identify_clf_or_not.py"
    participant ICLF as "is_clf_or_not_*.jsonl"
    participant GI as "generate_instances.py"
    participant MGInst as "machine_generated_instances.jsonl"
    participant PFT as "prepare_for_finetuning.py"
    participant FTD as "gpt3_finetuning_data.jsonl"
    participant FT as "finetune_gpt3.sh"
    participant LM as "Fine-tuned LM"
    
    ST->>BI: Seed tasks as JSON objects
    BI->>MGI: Generated instructions
    MGI->>ICON: Instructions for classification
    ICON->>ICLF: Classification results
    MGI->>GI: Instructions for instance generation
    ICLF->>GI: Classification information
    GI->>MGInst: Generated instances
    MGInst->>PFT: Instances for processing
    ST-->>PFT: Optional additional seed tasks
    PFT->>FTD: Formatted training data
    FTD->>FT: Training data for fine-tuning
    FT->>LM: API calls to OpenAI
```

Sources: [README.md:39-53]()

## Customization Options

### Using Custom Seed Tasks

You can use your own seed tasks by creating a JSONL file with the following format:

```
{"instruction": "your instruction", "instances": [{"input": "example input", "output": "example output"}]}
```

Place your custom seed tasks file in the appropriate location and modify the scripts to use it.

### Using Different Language Models

The current implementation uses GPT-3 via the OpenAI API. To use a different model:

1. Modify the API calls in the Python modules
2. Update the prompts to match the capabilities of your model
3. Adjust the fine-tuning process as needed

## Evaluation Framework

Self-Instruct includes a framework for evaluating instruction-following capabilities. For detailed information, refer to [Evaluation Framework](#5).

### Key Evaluation Files

| File | Description |
|------|-------------|
| `human_eval/user_oriented_instructions.jsonl` | 252 expert-written tasks for evaluation |
| `human_eval/README.md` | Documentation for the human evaluation process |

Sources: [README.md:32-33]()

## Troubleshooting

### Common Issues

1. **API Rate Limiting**: The OpenAI API has rate limits. If you encounter errors, consider adding delays between API calls.

2. **Low-Quality Generations**: If the generated instructions or instances are of low quality:
   - Adjust the temperature and other generation parameters
   - Modify the filtering criteria
   - Use more diverse seed tasks

3. **Memory Issues**: For large datasets, you may encounter memory issues. Consider processing data in batches.

## Data Quality Considerations

The Self-Instruct data is generated by a language model and may contain errors or biases. According to the analysis in the paper, about 46% of the data points may have issues. Consider implementing additional filtering mechanisms or manual review processes for critical applications.

Sources: [README.md:29-30]()

## Contributing Guidelines

### Code Style

- Follow PEP 8 guidelines for Python code
- Add docstrings to all functions and classes
- Write descriptive variable names

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request with a clear description of the changes

### Documentation

- Update the relevant documentation when making changes
- Include examples where appropriate
- Document any new features or parameters

## Advanced Usage: Integration with Other Systems

**Self-Instruct Integration Architecture**

```mermaid
graph TD
    A["Your Application"] --> B["Custom Seed Tasks"]
    B --> C["Self-Instruct Pipeline"]
    C --> D["Fine-tuned Model"]
    D --> A
    
    E["Evaluation System"] --> D
    E --> F["Performance Metrics"]
    F --> A
    
    G["Data Filtering System"] --> C
    A --> G
```

Sources: [README.md:36-38]()