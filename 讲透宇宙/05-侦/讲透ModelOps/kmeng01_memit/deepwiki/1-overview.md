<!-- source: DeepWiki mcp.deepwiki.com · repo kmeng01/memit · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/evaluate.py](experiments/evaluate.py)

</details>



This document provides an introduction to the MEMIT (Mass-Editing Memory in a Transformer) repository, explaining its purpose, architecture, and key components. MEMIT enables efficient editing of factual knowledge stored in transformer language models, allowing for simultaneous modification of thousands of facts while maintaining model integrity.

For practical setup instructions, see [Installation & Setup](#1.1). For fundamental concepts behind model editing, see [Core Concepts](#1.2).

## Purpose and Goals

The MEMIT repository implements a system for editing factual knowledge in pre-trained language models without requiring full retraining. Its primary goals are:

1. To enable mass editing of thousands of facts simultaneously in transformer models
2. To provide tools for analyzing knowledge representation in these models
3. To evaluate editing quality through standardized metrics
4. To compare different editing approaches through a unified framework

```mermaid
graph TD
    A["MEMIT Repository"] --> B["Knowledge Editing"]
    B --> C["Mass-Edit Thousands of Facts"]
    B --> D["Preserve Model Quality"]
    B --> E["Localize Knowledge in Model"]
    A --> F["Analysis Tools"]
    F --> G["Understand Knowledge Storage"]
    F --> H["Measure Edit Quality"]
```

Sources: [README.md:1-3]()

## System Architecture

The MEMIT repository consists of several interconnected systems that work together to analyze, edit, and evaluate knowledge in transformer models:

```mermaid
flowchart TD
    A["Model Editing Algorithms"] --> B["MEMIT"]
    A --> C["ROME"]
    A --> D["Baselines (FT, MEND)"]
    
    E["Analysis Tools"] --> F["Causal Tracing"]
    E --> G["Layer Statistics"]
    
    H["Evaluation Framework"] --> I["Metrics Computation"]
    H --> J["Hyperparameter Sweep"]
    
    K["Datasets"] --> L["MultiCounterFact (MCF)"]
    K --> M["CounterFact (CF)"]
    K --> N["zsRE"]
    
    B --> H
    C --> H
    D --> H
    F --> A
    G --> A
    K --> H
```

Sources: [experiments/evaluate.py:25-31](), [README.md:7-13]()

## Key Components

### 1. Model Editing Algorithms

The repository implements several editing methods, with MEMIT being the primary contribution:

- **MEMIT**: Mass-Editing Memory in a Transformer - enables editing thousands of facts simultaneously
- **ROME**: Rank-One Model Editing - predecessor to MEMIT, focuses on single-fact editing
- **Baselines**: FT (Fine-Tuning) and MEND implementations for comparison

Each algorithm takes rewrite requests as input and produces an edited model that incorporates the requested changes while preserving other knowledge.

Sources: [experiments/evaluate.py:26-31]()

### 2. Analysis Tools

- **Causal Tracing**: Identifies how information flows through transformer layers by selectively corrupting and restoring hidden states
- **Layer Statistics**: Computes and caches statistical properties of model activations, crucial for editing methods

These tools help locate where specific factual knowledge is stored within the model's parameters.

### 3. Evaluation Framework

The evaluation system measures editing performance across multiple dimensions:

- **Rewrite Success**: Whether the edit was successful in changing the model's output
- **Generation Quality**: How natural the edited model's outputs remain
- **Model Preservation**: Whether other, unrelated knowledge is preserved

```mermaid
flowchart LR
    A["Evaluation Process"] --> B["Load Model"]
    A --> C["Load Dataset"]
    A --> D["Load Algorithm"]
    B --> E["Apply Editing Algorithm"]
    C --> E
    D --> E
    E --> F["Measure Metrics"]
    F --> G["Store Results"]
    
    H["results/ALGORITHM/run_ID/"] --> I["params.json"]
    H --> J["case_0.json...case_N.json"]
```

Sources: [experiments/evaluate.py:40-198](), [README.md:52-77]()

### 4. Datasets

The repository supports multiple datasets for editing and evaluation:

- **MultiCounterFact (MCF)**: For multiple fact editing scenarios
- **CounterFact (CF)**: For single fact editing scenarios
- **zsRE**: For question-answering based edits

These datasets provide standardized test cases for evaluating editing algorithms.

Sources: [experiments/evaluate.py:12-18](), [experiments/evaluate.py:33-37]()

## Editing Workflow

The typical workflow for editing knowledge in a model follows these steps:

```mermaid
flowchart TB
    A["1. Define Rewrite Request"] --> B["2. Load Pre-trained Model"]
    B --> C["3. Analyze Knowledge Location"]
    C --> D["4. Apply Editing Algorithm"]
    D --> E["5. Evaluate Edited Model"]
    
    subgraph "Rewrite Request Format"
        F["{
            'prompt': '{} plays the sport of',
            'subject': 'LeBron James',
            'target_new': {'str': 'football'}
        }"]
    end
    
    subgraph "Evaluation Metrics"
        G["Rewrite Success Rate"]
        H["Generation Quality"]
        I["Knowledge Retention"]
    end
    
    A --- F
    E --- G
    E --- H
    E --- I
```

Sources: [README.md:24-47](), [experiments/evaluate.py:146-198]()

## Code Organization

The repository is organized into several key modules:

- **memit/**: Core implementation of the MEMIT algorithm
- **rome/**: Implementation of the ROME algorithm
- **baselines/**: Other editing methods (FT, MEND)
- **experiments/**: Scripts for running evaluations and analyzing results
- **util/**: Utility functions for model manipulation and analysis
- **dsets/**: Dataset loading and processing

The evaluation system in `experiments/evaluate.py` serves as the main entry point for comparing different editing approaches.

Sources: [experiments/evaluate.py:1-37](), [README.md:49-77]()

## Usage Example

The MEMIT algorithm can be applied to edit factual knowledge in a model with a simple API:

```
# Define rewrite requests
request = [
    {
        "prompt": "{} plays the sport of",
        "subject": "LeBron James",
        "target_new": {
            "str": "football"
        }
    },
    {
        "prompt": "{} plays the sport of",
        "subject": "Michael Jordan",
        "target_new": {
            "str": "baseball"
        }
    },
]

# Apply MEMIT to edit the model
edited_model = apply_memit_to_model(model, tokenizer, request, hparams)
```

For full evaluation of editing algorithms, the repository provides a command-line interface:

```
python3 -m experiments.evaluate \
    --alg_name=MEMIT \
    --model_name=EleutherAI/gpt-j-6B \
    --hparams_fname=EleutherAI_gpt-j-6B.json \
    --num_edits=10000 \
    --use_cache
```

Sources: [README.md:24-60](), [experiments/evaluate.py:219-312]()

## Results and Output

The evaluation framework stores results in a structured format:

```
results/
|__ MEMIT/
    |__ run_<run_id>/
        |__ params.json
        |__ case_0.json
        |__ case_1.json
        |__ ...
        |__ case_10000.json
```

Each case file contains metrics about the edit quality, including success rate, specificity, and generation quality.

Sources: [README.md:62-77](), [experiments/evaluate.py:166-191]()

---

