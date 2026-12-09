<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of Wanda (Weights and Activations), a system for efficiently pruning large language models (LLMs) to reduce their size and computational requirements while maintaining performance. Wanda represents a simple yet effective approach to LLM pruning that considers both weight magnitudes and input activations.

For detailed information about the pruning pipeline implementation, see [Main Pruning Pipeline](#2). For specific pruning method implementations, see [Pruning Methods](#2.1).

## Introduction to Wanda

Wanda is a pruning technique designed to address the growing computational demands of large language models. As LLMs continue to grow in size, effective pruning methods become essential for practical deployment in resource-constrained environments.

```mermaid
flowchart TD
    A["Large Language Models"]
    B["Computational Challenges"]
    C["Memory Requirements"]
    D["Inference Latency"]
    E["Deployment Constraints"]
    F["Wanda"]
    G["Pruned Models"]
    H["Reduced Size"]
    I["Faster Inference"]
    J["Preserved Performance"]

    A -->|"create"| B
    A -->|"have"| C
    B -->|"causes"| D
    C -->|"leads to"| E
    D -->|"results in"| E
    E -->|"addressed by"| F
    F -->|"produces"| G
    G -->|"offers"| H
    G -->|"enables"| I
    G -->|"maintains"| J
```

Sources: [README.md:1-7]()

## System Architecture

The Wanda system consists of several key components that work together to prune and evaluate language models:

```mermaid
graph TD
    A["main.py"] -->|"entry point"| B["Pruning Pipeline"]
    B --> C["Pruning Methods"]
    C --> C1["wanda"]
    C --> C2["magnitude"]
    C --> C3["sparsegpt"]
    C --> C4["ablation studies"]
    B --> D["Sparsity Types"]
    D --> D1["unstructured"]
    D --> D2["structured (N:M)"]
    B --> E["Model Loading"]
    E --> E1["LLaMA/LLaMA-2"]
    E --> E2["OPT"]
    B --> F["Evaluation"]
    F --> F1["Perplexity"]
    F --> F2["Zero-shot Tasks"]
    G["Post-pruning"] --> G1["LoRA Fine-tuning"]
    G --> G2["Sparse Fine-tuning"]

    style C1 stroke-width:2px
```

Sources: [README.md:38-56](), [README.md:107-112]()

### Pruning Methods

Wanda implements three primary pruning methods with different approaches to identifying which weights to remove:

```mermaid
flowchart LR
    subgraph "main.py"
        A["Pruning Method Selection"]
    end

    subgraph "Pruning Methods"
        B["magnitude"]
        C["wanda"]
        D["sparsegpt"]
        E["ablation studies"]
    end

    A -->|"--prune_method magnitude"| B
    A -->|"--prune_method wanda"| C
    A -->|"--prune_method sparsegpt"| D
    A -->|"--prune_method ablate_*"| E

    B -->|"removes weights with\nsmallest absolute values"| F["Pruned Model"]
    C -->|"removes weights based on\nmagnitude × activation norm"| F
    D -->|"removes weights using\nsecond-order information"| F
    E -->|"analyzes pruning behavior"| F
```

Sources: [README.md:52-53](), [README.md:92-105]()

The Wanda pruning method specifically combines weight magnitude with activation information:

```mermaid
flowchart TD
    A["Input Data"] -->|"forward pass through model"| B["Collect Input Activations"]
    C["Model Weights"] --> D["Per-output Importance Scoring"]
    B -->|"calculate norms"| D
    D -->|"score = weight magnitude × activation norm"| E["Sort by Importance Score"]
    E -->|"remove least important weights"| F["Apply Sparsity Mask"]
    F --> G["Pruned Model"]
```

Sources: [README.md:23-24]()

### Sparsity Types

The system supports different sparsity patterns for different hardware compatibility requirements:

```mermaid
flowchart TD
    A["Sparsity Types"]
    B["Unstructured Sparsity"]
    C["N:M Structured Sparsity"]
    D["2:4 Structured"]
    E["4:8 Structured"]
    
    A -->|"--sparsity_type unstructured"| B
    A -->|"--sparsity_type N:M"| C
    C -->|"--sparsity_type 2:4"| D
    C -->|"--sparsity_type 4:8"| E
    
    B -->|"any weight can be pruned"| F["Pruned Model"]
    D -->|"2 of every 4 weights retained"| F
    E -->|"4 of every 8 weights retained"| F
```

Sources: [README.md:54](), [README.md:58-66]()

## Supported Models

Wanda is designed to work with various large language models and has been tested extensively with:

| Model Family | Supported Sizes | Implementation Details |
|--------------|-----------------|------------------------|
| LLaMA        | 7B, 13B, 30B, 65B | Original implementation target |
| LLaMA-2      | 7B, 13B, 70B    | Added in updates |
| OPT          | Various sizes   | Added in updates |
| Image Classifiers | Various vision models | Separate implementation in image_classifiers directory |

Sources: [README.md:20-22](), [README.md:68-90](), [README.md:119]()

## Key Features and Capabilities

### Evaluation Methods

The system provides multiple ways to evaluate pruned models:

```mermaid
flowchart TD
    A["Evaluation Methods"]
    B["Perplexity Evaluation"]
    C["Zero-shot Task Evaluation"]
    D["Speedup Evaluation"]
    
    A --> B
    A --> C
    A --> D
    
    B -->|"WikiText perplexity"| E["Performance Metrics"]
    C -->|"BoolQ, RTE, HellaSwag,\nWinoGrande, ARC, OpenBookQA"| E
    D -->|"pruning speed and\ninference speed benchmarks"| E
```

Sources: [README.md:107-117]()

### Post-Pruning Optimization

After pruning, models can be further optimized to recover performance:

| Method | Description | Implementation |
|--------|-------------|----------------|
| LoRA Fine-tuning | Low-rank adaptation for efficient fine-tuning | Added in repository updates |
| Sparse Fine-tuning | Fine-tuning while maintaining sparsity using gradient masking | Supported feature |

Sources: [README.md:32]()

## Usage Example

The following diagram shows a typical workflow for pruning a model using Wanda:

```mermaid
sequenceDiagram
    participant User
    participant System as "main.py"
    participant Pruner as "Wanda Pruner"
    participant Eval as "Evaluation"
    
    User->>System: Invoke with model and parameters
    System->>System: Load model and data
    System->>Pruner: Apply pruning method
    Pruner->>Pruner: Calculate activation norms
    Pruner->>Pruner: Score weights (magnitude × activation)
    Pruner->>Pruner: Create sparsity mask
    Pruner->>System: Return pruned model
    System->>Eval: Evaluate perplexity
    Eval->>System: Return metrics
    System->>User: Save pruned model
```

A basic command to prune a model with Wanda:

```
python main.py \
    --model decapoda-research/llama-7b-hf \
    --prune_method wanda \
    --sparsity_ratio 0.5 \
    --sparsity_type unstructured \
    --save out/llama_7b/unstructured/wanda/
```

Sources: [README.md:40-48]()

## Performance Results

Wanda consistently outperforms traditional magnitude pruning across different models and sparsity levels, as demonstrated in the repository's benchmark results. For LLaMA-2 models, Wanda achieves perplexity scores comparable to SparseGPT while using a much simpler approach.

For detailed evaluation results across different models and tasks, see [Model Evaluation](#3).

Sources: [README.md:78-90]()

## Conclusion

Wanda provides a simple yet effective approach to pruning large language models by combining weight magnitudes with activation information. This technique enables higher compression rates while maintaining model performance, making it valuable for deploying large models in resource-constrained environments.

For more detailed information about the implementation and usage of specific components, refer to the relevant sections in this wiki.

---

