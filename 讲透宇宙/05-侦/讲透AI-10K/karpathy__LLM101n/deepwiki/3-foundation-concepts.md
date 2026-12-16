<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/LLM101n · page 3 Foundation Concepts · fetched 2026-11-19 -->

# Foundation Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the fundamental concepts that form the basis for understanding Large Language Models (LLMs). It covers the core building blocks introduced in the early chapters of the LLM101n course, including language modeling basics, neural network fundamentals, and the mathematical underpinnings that enable modern language models. For more detailed information about specific concepts, refer to the following pages:

- For detailed explanation of bigram models, n-gram models, and micrograd, see [Language Models Fundamentals](#3.1)
- For in-depth coverage of attention mechanisms and transformer architecture, see [Attention Mechanisms and Transformers](#3.2)
- For comprehensive information about tokenization, see [Tokenization Techniques](#3.3)

## Language Modeling Fundamentals

At its core, language modeling is about predicting the probability distribution of the next token given a sequence of previous tokens. The foundation of this approach begins with the simplest form: the bigram model.

### From Natural Language to Computational Models

```mermaid
graph LR
    subgraph "Language Modeling Progression"
        direction LR
        A["Natural Language"] --> B["Character/Token Sequences"]
        B --> C["Statistical Models"]
        C --> D["Neural Networks"]
        D --> E["Advanced Architectures"]
    end

    subgraph "Implementation Complexity"
        direction LR
        F["Bigram Model"] --> G["N-gram Model"]
        G --> H["MLP with MatMul"]
        H --> I["Attention"]
        I --> J["Transformer"]
    end

    A -.-> F
    B -.-> G
    C -.-> G
    D -.-> H
    E -.-> J

    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [README.md:17-20]()

### Bigram Language Model

The bigram model represents the simplest form of language modeling, where the probability of a token depends only on the immediately preceding token. This establishes the foundation for:

1. Converting text into sequences
2. Computing transition probabilities between tokens
3. Generating new text based on learned probabilities

The model can be expressed mathematically as:

P(w₁, w₂, ..., wₙ) ≈ ∏ᵢ P(wᵢ | wᵢ₋₁)

Where P(wᵢ | wᵢ₋₁) is the probability of token wᵢ given the previous token wᵢ₋₁.

Sources: [README.md:17]()

### Micrograd: Building Block for Neural Networks

Micrograd provides a foundational understanding of automatic differentiation and backpropagation, which are essential for training neural networks. This scalar-valued autograd engine implements:

1. Forward pass computation
2. Backward pass for gradient calculation
3. Chain rule application for complex functions

```mermaid
graph TD
    subgraph "Micrograd Components"
        A["Value Objects"] --> B["Forward Computation"]
        B --> C["Computational Graph"]
        C --> D["Backward Pass"]
        D --> E["Parameter Updates"]
    end

    subgraph "Optimization Loop"
        F["Initialize Parameters"] --> G["Forward Pass"]
        G --> H["Calculate Loss"]
        H --> I["Backward Pass"]
        I --> J["Update Parameters"]
        J -->|"Next Iteration"| G
    end

    C -.-> H
    D -.-> I
    E -.-> J

    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [README.md:18]()

### N-gram Models and Neural Networks

N-gram models extend the bigram concept by considering more context tokens. This leads to the development of more sophisticated architectures including multi-layer perceptrons (MLPs) with matrix multiplication operations.

Key components include:

| Component | Function | Application in LLMs |
|-----------|----------|---------------------|
| N-gram context | Considers N-1 previous tokens | Provides broader context for predictions |
| Matrix Multiplication | Efficient linear transformations | Core operation in neural network layers |
| GELU Activation | Non-linear transformation | Enables learning complex patterns |
| Multi-layer Perceptron | Composition of linear and non-linear layers | Building block for more complex architectures |

Sources: [README.md:19]()

## Computational Architecture

```mermaid
graph TD
    subgraph "Foundation Computational Components"
        A["Text Input"] --> B["BigramModel"]
        A --> C["NgramModel"]
        
        B --> D["Simple Probability Tables"]
        C --> E["MLP"]
        
        F["Micrograd"] --> G["Value"]
        G --> H["Backward()"]
        
        E --> I["MatMul Operation"]
        I --> J["GELU Activation"]
        J --> K["Prediction"]
    end
    
    style A stroke-width:2px
    style F stroke-width:2px
    style K stroke-width:2px
```

Sources: [README.md:17-19]()

## Progression to Advanced Architectures

The foundation concepts create a natural progression toward more advanced LLM architectures:

```mermaid
flowchart LR
    subgraph "Conceptual Progression"
        A["Bigram Model"] --> B["N-gram Model"]
        B --> C["Neural Network"]
        C --> D["Attention"]
        D --> E["Transformer"]
    end
    
    subgraph "Mathematical Foundation"
        F["Probability"] --> G["Linear Algebra"]
        G --> H["Automatic Differentiation"]
        H --> I["Attention Mechanisms"]
        I --> J["Transformer Architecture"]
    end
    
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [README.md:15-22]()

## Mathematical Foundations

Understanding the mathematical foundations is crucial for developing LLMs:

| Concept | Mathematical Foundation | Implementation |
|---------|--------------------------|---------------|
| Language Modeling | Probability Theory | Conditional probability, Maximum Likelihood Estimation |
| Neural Networks | Linear Algebra | Matrix operations, Vector representations |
| Backpropagation | Calculus | Chain rule, Gradient descent |
| Activation Functions | Non-linear Mathematics | GELU and its derivatives |
| Optimization | Numerical Methods | Parameter updates, Learning rate scheduling |

Sources: [README.md:17-20]()

## Relationship to Advanced LLM Concepts

These foundation concepts directly support the more advanced topics covered later in the course:

```mermaid
graph TD
    subgraph "Foundation Concepts"
        A["Bigram/N-gram Models"]
        B["Micrograd"]
        C["Multi-layer Perceptron"]
    end
    
    subgraph "Advanced Architectures"
        D["Attention Mechanisms"]
        E["Transformer Blocks"]
        F["Complete LLM Architecture"]
    end
    
    subgraph "Optimization & Deployment"
        G["Training Optimization"]
        H["Inference Strategies"]
        I["Model Adaptation"]
    end
    
    A --> D
    B --> G
    C --> E
    D --> F
    E --> F
    F --> H
    F --> I
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [README.md:15-33]()

## Summary

The foundation concepts covered in this document establish the essential building blocks for understanding and implementing LLMs. Beginning with simple statistical approaches like bigram models, progressing through the mathematical underpinnings of backpropagation with micrograd, and extending to neural network architectures with n-gram models, these concepts provide the necessary framework for comprehending the more advanced techniques used in modern LLMs.

The progression from these foundational elements to attention mechanisms, transformers, and beyond follows a logical path of increasing complexity and capability. By mastering these core concepts, you'll be well-equipped to understand the more sophisticated components of the LLM architecture that build upon them.

For more detailed explanations of specific concepts, refer to the child pages linked at the beginning of this document.

Sources: [README.md:15-22]()

---

