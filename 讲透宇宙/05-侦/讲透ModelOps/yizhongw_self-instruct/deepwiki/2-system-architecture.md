<!-- source: DeepWiki mcp.deepwiki.com · repo yizhongw/self-instruct · page 2 System Architecture · fetched 2026-11-28 -->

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

