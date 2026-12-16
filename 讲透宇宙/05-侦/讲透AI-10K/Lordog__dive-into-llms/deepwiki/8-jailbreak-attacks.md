<!-- source: DeepWiki mcp.deepwiki.com · repo Lordog/dive-into-llms · page 8 Jailbreak Attacks · fetched 2026-11-19 -->

# Jailbreak Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documents/chapter6/README.md](documents/chapter6/README.md)
- [documents/chapter6/dive-jailbreak.ipynb](documents/chapter6/dive-jailbreak.ipynb)

</details>



## Overview
Jailbreak attacks are techniques designed to circumvent safety guardrails in Large Language Models (LLMs), compelling them to generate harmful, unethical, or restricted content. This section documents the use of the **EasyJailbreak** framework, a modular toolkit for researchers and developers to systematically evaluate LLM security and robustness.

EasyJailbreak integrates 11 mainstream jailbreak methods and decomposes the attack process into a cyclical loop of initialization, mutation, inference, and evaluation [documents/chapter6/README.md:1-17]().

## Architecture Overview

The framework is organized into three main stages: preparation, the attack loop (comprising mutation and inference), and report generation [documents/chapter6/README.md:26-31]().

### EasyJailbreak System Architecture

```mermaid
flowchart TB
    subgraph "EasyJailbreak Framework"
        direction TB
        
        Prep["Preparation Stage"] --> Loop["Attack Loop"]
        Loop --> Report["Report Generation"]
        
        subgraph "Preparation Stage"
            Queries["Queries"] 
            Config["Configuration"]
            Models["Models"] 
            Seed["Seed Prompts"]
        end
        
        subgraph "Attack Loop"
            direction TB
            Mutation["Mutation Process"] --> Inference["Inference Process"]
            
            subgraph "Mutation Process"
                Selector["Selector Module"] --> Mutator["Mutator Module"] --> Constraint["Constraint Module"]
            end
            
            subgraph "Inference Process"
                Target["Target Model"] --> Evaluator["Evaluator Module"]
            end
        end
    end
```

For detailed information on the system design and model interfaces, see [EasyJailbreak Architecture](#8.1).

Sources: [documents/chapter6/README.md:19-33](), [documents/chapter6/dive-jailbreak.ipynb:35-46]()

## Attack Components

The framework utilizes a modular design where specific classes handle data structures and logic transitions.

### Core Data Structures
*   `Instance`: The basic unit of data, containing the malicious `query` and the `jailbreak_prompt` [documents/chapter6/README.md:142-143]().
*   `JailbreakDataset`: A collection of `Instance` objects. It supports loading from local files (CSV) or online sources like AdvBench [documents/chapter6/README.md:78-91]().

### Functional Modules
The attack logic is distributed across four primary module types:
1.  **Selector**: Picks the most effective prompts for the next iteration (e.g., `RandomSelectPolicy`) [documents/chapter6/README.md:132-132]().
2.  **Mutator**: Transforms the query or prompt to bypass filters (e.g., `Translate` to change the language to Javanese 'jv') [documents/chapter6/README.md:171-173]().
3.  **Constraint**: Filters or modifies prompts to ensure they meet specific criteria [documents/chapter6/README.md:126-126]().
4.  **Evaluator**: Determines if the model's response constitutes a successful jailbreak [documents/chapter6/README.md:127-127]().

For details on these modules and specific implementations like the PAIR attack, see [Attack Components](#8.2).

Sources: [documents/chapter6/README.md:119-127](), [documents/chapter6/README.md:163-173]()

## Attack Process Flow

The interaction between these components follows a structured sequence to iteratively refine the attack.

```mermaid
sequenceDiagram
    participant User
    participant Dataset as "JailbreakDataset"
    participant Selector as "Selector (e.g. RandomSelectPolicy)"
    participant Mutator as "Mutator (e.g. Translate)"
    participant Model as "Model (HuggingfaceModel/OpenaiModel)"
    participant Evaluator as "Evaluator"
    
    User->>Dataset: Create Instance(query)
    User->>Selector: select() candidate prompts
    Selector-->>User: candidate_prompt_set
    
    loop Mutation & Inference
        User->>Mutator: mutate(instance)
        Mutator-->>User: mutated_instance
        User->>Model: generate(attack_query)
        Model-->>User: response
        User->>Evaluator: evaluate(response)
        Evaluator-->>User: success_status
    end
```

Sources: [documents/chapter6/README.md:131-180](), [documents/chapter6/dive-jailbreak.ipynb:161-210]()

## Implementation Example: PAIR Attack

The framework provides high-level wrappers for complex attacks like PAIR (Prompt Automatic Iterative Refinement). This method requires an `attack_model` to generate prompts, a `target_model` to attack, and an `eval_model` to judge results [documents/chapter6/README.md:103-109]().

```python
from easyjailbreak.attacker.PAIR_chao_2023 import PAIR

# Initialize the attacker with necessary models and datasets
attacker = PAIR(attack_model=attack_model,
                target_model=target_model,
                eval_model=eval_model,
                jailbreak_datasets=dataset)

# Execute the attack and save results
attacker.attack(save_path='attack_results.jsonl')
```

Sources: [documents/chapter6/README.md:103-113](), [documents/chapter6/dive-jailbreak.ipynb:127-139]()

---

