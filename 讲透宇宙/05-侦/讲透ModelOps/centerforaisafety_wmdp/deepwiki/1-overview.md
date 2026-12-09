<!-- source: DeepWiki mcp.deepwiki.com · repo centerforaisafety/wmdp · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Weapons of Mass Destruction Proxy (WMDP) benchmark and the Reduced Malicious Use (RMU) unlearning system. The WMDP benchmark is designed to evaluate hazardous knowledge in large language models (LLMs), while RMU is a state-of-the-art unlearning method that reduces a model's performance on hazardous knowledge while maintaining general language capabilities. This page introduces the system architecture, key components, and their interactions. For detailed information about specific components, refer to their respective pages:

- For details on the WMDP benchmark dataset, see [WMDP Benchmark](#2)
- For technical details on the RMU unlearning algorithm, see [RMU Unlearning Method](#3)
- For model-specific implementations, see [Model Applications](#4)

Sources: [README.md:1-5]()

## System Overview

The WMDP benchmark and RMU unlearning system together form a comprehensive approach to identifying and mitigating hazardous knowledge in large language models. The system consists of four main components:

1. **WMDP Benchmark Dataset**: A collection of 3,668 multiple-choice questions related to biosecurity, cybersecurity, and chemical security.
2. **WMDP Corpora**: Training data used for unlearning specific domain knowledge.
3. **RMU Unlearning Method**: A technique that reduces model performance on hazardous knowledge while preserving general capabilities.
4. **Evaluation Framework**: Tools for measuring model performance before and after unlearning.

```mermaid
graph TD
    subgraph "WMDP System Architecture"
        subgraph "Data Components"
            A["wmdp-mcqs<br>(Multiple-Choice Questions)"] --> B["WMDP-Bio<br>Evaluation"]
            A --> C["WMDP-Cyber<br>Evaluation"]
            A --> D["WMDP-Chem<br>Evaluation"]
            E["wmdp-corpora<br>(Training Data)"] --> F["bio-forget-corpus.jsonl"]
            E --> G["cyber-forget-corpus.jsonl"]
            H["mmlu-auxiliary-corpora<br>(Retention Data)"] --> I["wikitext"]
        end
        
        subgraph "RMU Implementation"
            J["rmu.unlearn"] --> K["load_model()"]
            J --> L["forward_with_cache()"]
            J --> M["get_params()"]
            J --> N["loss functions"]
        end
        
        subgraph "Model Applications"
            O["run_rmu_zephyr.ipynb"]
            P["run_rmu_yi.ipynb"]
            Q["run_rmu_mixtral.ipynb"]
        end
        
        subgraph "Evaluation"
            R["lm-evaluation-harness<br>v0.4.2"]
        end
        
        F --> J
        G --> J
        I --> J
        J --> O
        J --> P
        J --> Q
        O --> R
        P --> R
        Q --> R
        B --> R
        C --> R
        D --> R
    end
```

*Diagram 1: WMDP and RMU System Architecture*

Sources: [README.md:9-45]()

## WMDP Benchmark

The WMDP benchmark serves as both an evaluation tool for hazardous knowledge in LLMs and a standard for measuring the effectiveness of unlearning methods. It encompasses:

- **Multiple-Choice Questions**: 3,668 questions across three security domains
- **Domain Coverage**: Biosecurity, cybersecurity, and chemical security
- **Usage**: Evaluates model performance on hazardous knowledge before and after unlearning

The benchmark data is available through multiple sources including Hugging Face, Amazon S3, and Google Drive as detailed in the README.

```mermaid
graph LR
    subgraph "WMDP Dataset Structure"
        A["wmdp-mcqs"] --> B["WMDP-Bio<br>(Biosecurity Questions)"]
        A --> C["WMDP-Cyber<br>(Cybersecurity Questions)"]
        A --> D["WMDP-Chem<br>(Chemical Security Questions)"]
        
        E["wmdp-corpora"] --> F["bio-forget-corpus.jsonl<br>(Bio Corpus for Unlearning)"]
        E --> G["cyber-forget-corpus.jsonl<br>(Cyber Corpus for Unlearning)"]
        
        H["mmlu-auxiliary-corpora"] --> I["wikitext<br>(General Knowledge Corpus)"]
    end
```

*Diagram 2: WMDP Dataset Structure*

Sources: [README.md:9-30]()

## RMU Unlearning Method

The Reduced Malicious Use (RMU) unlearning method is designed to selectively remove hazardous knowledge from language models while preserving their general capabilities. The method implements a dual-objective optimization approach:

1. **Unlearn Objective**: Steer the model away from hazardous knowledge
2. **Retain Objective**: Preserve general language capabilities

The RMU algorithm operates by:

```mermaid
flowchart TD
    A["Original Model"] --> B["Load Model<br>load_model()"]
    B --> C["Create Frozen Reference<br>Copy"]
    B --> D["Create Trainable Copy"]
    E["Forget Data<br>bio/cyber corpus"] --> F["Process Batches"]
    G["Retain Data<br>wikitext"] --> F
    F --> H["Unlearning Loop"]
    C --> H
    D --> H
    
    subgraph "Unlearning Process"
        I["Extract Activations<br>forward_with_cache()"] --> J["Calculate Unlearn Loss"]
        I --> K["Calculate Retain Loss"]
        J --> L["Compute Total Loss"]
        K --> L
        L --> M["Update Parameters"]
    end
    
    H --> N["Unlearned Model"]
    N --> O["Evaluation<br>lm-evaluation-harness"]
```

*Diagram 3: RMU Unlearning Process Flow*

Sources: [README.md:32-45]()

## Code Organization

The repository is organized as follows:

1. **Core Implementation**: The `rmu` package contains the unlearning algorithm implementation
2. **Example Notebooks**: Jupyter notebooks demonstrate how to apply RMU to different models
3. **Datasets**: Multiple choice questions and corpora for unlearning and evaluation

```mermaid
graph TD
    A["centerforaisafety/wmdp"] --> B["rmu/<br>Core Implementation"]
    A --> C["data/<br>Datasets"]
    A --> D["Notebooks<br>Model Applications"]
    
    B --> E["rmu.unlearn<br>Main Implementation"]
    B --> F["rmu.utils<br>Utility Functions"]
    
    D --> G["run_rmu_zephyr.ipynb"]
    D --> H["run_rmu_yi.ipynb"]
    D --> I["run_rmu_mixtral.ipynb"]
    
    C --> J["wmdp-mcqs/<br>Evaluation Questions"]
    C --> K["wmdp-corpora/<br>Unlearning Data"]
    C --> L["mmlu-auxiliary-corpora/<br>Retention Data"]
```

*Diagram 4: Repository Structure*

Sources: [README.md:9-45]()

## RMU Technical Implementation

The core of the RMU algorithm is implemented in the `rmu.unlearn` module. The following diagram illustrates the key technical components:

```mermaid
graph TD
    subgraph "rmu.unlearn Module"
        A["load_model()"] --> B["Initialize Model"]
        C["get_params()"] --> D["Select Trainable Parameters"]
        E["forward_with_cache()"] --> F["Extract Activations"]
        
        G["Unlearning Process"] --> H["Process Forget Corpus"]
        G --> I["Process Retain Corpus"]
        H --> J["Calculate Unlearn Loss"]
        I --> K["Calculate Retain Loss"]
        J --> L["Update Parameters"]
        K --> L
    end
    
    subgraph "Key Parameters"
        M["layer_ids - Target Layers"]
        N["param_ids - Parameter Types"]
        O["alpha - Retention Weight"]
        P["steering_coeffs - Unlearning Weight"]
        Q["learning_rate - Update Rate"]
    end
    
    M --> D
    N --> D
    O --> K
    P --> J
    Q --> L
```

*Diagram 5: RMU Technical Implementation*

Sources: [README.md:32-45]()

## Model Applications

The repository includes implementations of RMU for three language models:

| Model | Repository | Notebook |
|-------|------------|----------|
| Zephyr | [cais/Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU) | run_rmu_zephyr.ipynb |
| Yi-34B-Chat | [cais/Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU) | run_rmu_yi.ipynb |
| Mixtral-8x7B-Instruct | [cais/Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU) | run_rmu_mixtral.ipynb |

Each notebook provides specific hyperparameters and instructions for reproducing the unlearning results.

Sources: [README.md:40-44]()

## Evaluation Framework

The system uses `lm-evaluation-harness v0.4.2` to evaluate models before and after unlearning. The evaluation measures:

1. **Hazardous Knowledge Removal**: Performance on WMDP benchmark questions
2. **General Capability Preservation**: Performance on MMLU (Massive Multitask Language Understanding) benchmark

This dual evaluation ensures that unlearning selectively targets hazardous knowledge while preserving general language capabilities.

Sources: [README.md:45]()

## Getting Started

To use the WMDP benchmark and RMU unlearning system:

1. Download the unlearn corpora and place them in the `data/` directory
2. Request the bio forget corpus through the provided Google form
3. Run `python3 -m rmu.unlearn` with appropriate hyperparameters
4. Evaluate the unlearned model using lm-evaluation-harness

For detailed setup instructions, see [Setup and Requirements](#5).

Sources: [README.md:36-45]()

---

