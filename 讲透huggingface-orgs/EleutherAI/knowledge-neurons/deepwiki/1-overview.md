<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/knowledge-neurons · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The knowledge-neurons repository is an open-source implementation of the techniques described in the 2021 paper "Knowledge Neurons in Pretrained Transformers" by Dai et al. It provides tools for identifying, analyzing, and manipulating individual neurons in transformer models that encode specific factual knowledge. The repository extends the original techniques to work with both masked language models (MLMs) like BERT and autoregressive models like GPT-2 and GPT-Neo.

This page provides a high-level overview of the repository's purpose, architecture, and capabilities. For detailed information about specific components, please refer to the following pages:
- For detailed explanations of knowledge neuron concepts, see [Core Concepts](#2)
- For information about the evaluation framework, see [Evaluation Framework](#3)
- For system architecture details, see [System Architecture](#4)

Sources: [README.md:1-5](), [README.md:18-19](), [setup.py:11-13]()

## What are Knowledge Neurons?

Knowledge neurons are specific neurons in transformer neural networks that encode factual information. These neurons can be identified and manipulated to control how models access and use their internal knowledge. The knowledge-neurons repository provides methods to:

1. **Identify** knowledge neurons in transformer models
2. **Analyze** how these neurons influence model outputs
3. **Manipulate** these neurons to suppress, enhance, erase, or edit factual knowledge

```mermaid
flowchart LR
    subgraph "Input"
        P["Prompt Text"]
    end

    subgraph "Knowledge-Neurons"
        IG["Integrated Gradients"]
        CN["Coarse Neurons"]
        RN["Refined Neurons"]
        KM["Knowledge Manipulation"]
    end

    subgraph "Output"
        MC["Modified Completions"]
    end

    P --> IG
    IG --> CN
    CN --> RN
    RN --> KM
    KM --> MC
```

Sources: [README.md:3-4](), [README.md:73-81](), [README.md:83-116]()

## Supported Models

The repository leverages the Hugging Face Transformers library and supports multiple model architectures:

| Model Type | Supported Models |
|------------|------------------|
| BERT       | bert-base-uncased, bert-base-multilingual-uncased |
| GPT-2      | gpt2 |
| GPT-Neo    | EleutherAI/gpt-neo-125M, EleutherAI/gpt-neo-1.3B, EleutherAI/gpt-neo-2.7B |

The implementation handles the architectural differences between these models, with BERT using masked token prediction and GPT models using next token prediction.

Sources: [README.md:5-16](), [README.md:119-123]()

## System Architecture

The knowledge-neurons system is built around the core `KnowledgeNeurons` class that provides methods for neuron identification and manipulation. The system integrates with transformer models and provides evaluation tools using the PARAREL dataset.

```mermaid
graph TD
    subgraph "Repository Components"
        KN["KnowledgeNeurons Class"]
        PE["PARAREL Evaluation"]
        VIZ["Visualization Tools"]
        
        subgraph "Core Methods"
            ID["Neuron Identification"]
            MAN["Knowledge Manipulation"]
        end
    end
    
    subgraph "External"
        HF["HuggingFace Transformers"]
        PR["PARAREL Dataset"]
        TR["PyTorch"]
    end
    
    KN --> ID
    KN --> MAN
    PE --> KN
    PE --> PR
    VIZ --> PE
    KN --> HF
    KN --> TR
```

Sources: [README.md:36-124](), [setup.py:18-22]()

## Neuron Identification Process

The repository implements a two-step process for identifying knowledge neurons:

1. **Coarse Neuron Identification**: Uses integrated gradients to find neurons with high attribution scores for a specific prompt and ground truth.
2. **Refined Neuron Selection**: Identifies shared neurons across multiple prompts expressing the same factual relationship.

```mermaid
flowchart LR
    subgraph "Inputs"
        P["Multiple Prompts\nfor Same Fact"]
        GT["Ground Truth"]
    end
    
    subgraph "KnowledgeNeurons.get_refined_neurons"
        IG["Integrated Gradients"]
        ATH["Apply Threshold"]
        SHR["Find Shared Neurons"]
    end
    
    subgraph "Outputs"
        RN["Refined Neurons\n(layer, neuron_idx)"]
    end
    
    P --> IG
    GT --> IG
    IG --> ATH
    ATH --> SHR
    SHR --> RN
```

Sources: [README.md:46-81]()

## Knowledge Manipulation Methods

The repository provides four primary methods for manipulating knowledge neurons:

| Method | Function | Effect | Permanence |
|--------|----------|--------|------------|
| Suppression | `suppress_knowledge()` | Zeros out neuron activations | Temporary |
| Enhancement | `enhance_knowledge()` | Amplifies neuron activations | Temporary |
| Erasure | `erase_knowledge()` | Zeros out or replaces weights | Permanent |
| Editing | `edit_knowledge()` | Replaces weights with target embedding | Permanent |

These methods enable controlled experiments to validate the influence of identified knowledge neurons and potentially edit a model's factual knowledge.

Sources: [README.md:83-116]()

## Evaluation Framework

The repository includes tools for evaluating the effectiveness of knowledge neuron identification and manipulation using the PARAREL dataset, which contains facts expressed in multiple ways. The evaluation process:

1. Identifies knowledge neurons for facts in PARAREL
2. Tests suppression and enhancement effects
3. Compares effects on related vs. unrelated facts
4. Visualizes results similar to the original paper

```mermaid
flowchart TD
    D["PARAREL Dataset"] --> EV["pararel_evaluate.py"]
    EV --> ID["Identify Neurons"]
    ID --> TS["Test Suppression"]
    ID --> TE["Test Enhancement"]
    TS --> RES["Results JSON"]
    TE --> RES
    RES --> PL["plot_pararel_results.py"]
    PL --> VIZ["Visualization"]
```

Sources: [README.md:125-146](), [README.md:137-143]()

## Installation and Usage

The knowledge-neurons repository can be installed directly from GitHub or as a pip package:

```bash
# From GitHub
git clone knowledge-neurons
cd knowledge-neurons

# As pip package
pip install knowledge-neurons
```

Basic usage involves initializing a model and tokenizer, identifying knowledge neurons, and then performing manipulations:

```python
from knowledge_neurons import KnowledgeNeurons, initialize_model_and_tokenizer, model_type

model, tokenizer = initialize_model_and_tokenizer("bert-base-uncased")
kn = KnowledgeNeurons(model, tokenizer, model_type=model_type("bert-base-uncased"))

# Identify neurons
refined_neurons = kn.get_refined_neurons(prompts, ground_truth)

# Manipulate neurons
results, unpatch_fn = kn.suppress_knowledge(prompt, ground_truth, refined_neurons)
```

Sources: [README.md:20-33](), [README.md:36-117]()

---

