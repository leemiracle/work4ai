<!-- source: DeepWiki mcp.deepwiki.com · repo wdndev/llm_interview_note · page 3 LLM Fundamentals · fetched 2026-11-19 -->

# LLM Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_sidebar.md](_sidebar.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the fundamental concepts that underpin Large Language Models (LLMs). It covers the essential knowledge areas required to understand how modern LLMs function, including their historical development, basic tokenization processes, core language modeling concepts, and foundational deep learning techniques. This page serves as a foundation for the more specialized topics covered in later sections, such as LLM architectures ([LLM Architecture](#4)), training methods, and applications.

Sources: [README.md:36-50]()

## Overview of LLM Development

Large Language Models represent the culmination of decades of natural language processing research. The evolution of these models has followed a trajectory from simple statistical approaches to sophisticated neural architectures capable of understanding and generating human-like text.

```mermaid
flowchart TD
    subgraph "Language Model Evolution"
        SLM["Statistical Language Models\n(n-grams, etc.)"]
        NLM["Neural Language Models\n(RNNs, LSTMs)"]
        TFM["Transformer-based Models"]
        LLM["Large Language Models\n(GPT, LLaMA, etc.)"]
    end
    
    SLM --> NLM
    NLM --> TFM
    TFM --> LLM
    
    subgraph "Capability Progression"
        WordPred["Word Prediction"]
        SeqMod["Sequence Modeling"]
        ParallelProc["Parallel Processing"]
        EmergProp["Emergent Properties\nand In-context Learning"]
    end
    
    SLM --- WordPred
    NLM --- SeqMod
    TFM --- ParallelProc
    LLM --- EmergProp
```

### Key Milestones in LLM Development

1. **Statistical Language Models (1980s-1990s)**: Early text generation relied on n-gram models and statistical approaches.
2. **Neural Language Models (2000s-early 2010s)**: Introduction of RNNs and LSTMs enabled better sequence modeling.
3. **Transformer Architecture (2017)**: The "Attention is All You Need" paper introduced the Transformer, enabling parallel processing and more effective modeling of long-range dependencies.
4. **Pre-trained Language Models (2018-present)**: Models like BERT, GPT, LLaMA, and ChatGLM demonstrated the power of large-scale pre-training followed by fine-tuning.
5. **Scaling Laws (2020-present)**: Researchers discovered predictable relationships between model size, training data, and performance.

Sources: [_sidebar.md:3-5](), [README.md:36-50]()

## Tokenization and Word Representations

Tokenization is the process of converting raw text into tokens that can be processed by language models. This fundamental step bridges the gap between human language and machine understanding.

```mermaid
flowchart LR
    subgraph "Tokenization Process"
        Text["Raw Text"] --> Preprocessing["Preprocessing\n(Normalization, etc.)"]
        Preprocessing --> Tokenization["Tokenization"]
        Tokenization --> TokenIDs["Token IDs"]
        TokenIDs --> Embedding["Word Embeddings"]
    end
    
    subgraph "Tokenization Methods"
        WordTokenization["Word Tokenization"]
        CharTokenization["Character Tokenization"]
        Subword["Subword Tokenization\n(BPE, WordPiece, etc.)"]
    end
    
    Tokenization --- WordTokenization
    Tokenization --- CharTokenization
    Tokenization --- Subword
```

### Types of Tokenization

- **Word Tokenization**: Splits text at word boundaries (spaces, punctuation). Simple but struggles with out-of-vocabulary words.
- **Character Tokenization**: Treats each character as a token. Handles all inputs but requires longer sequences.
- **Subword Tokenization**: The approach used by most modern LLMs, which strikes a balance by breaking common words into single tokens and rare words into subword units.
  - **Byte-Pair Encoding (BPE)**: Used by GPT models and LLaMA
  - **WordPiece**: Used by BERT
  - **SentencePiece**: Used by many multilingual models

### Word Embeddings

Word embeddings map tokens to dense vector representations that capture semantic relationships. Key embedding approaches include:

- **Word2Vec**: Creates distributed representations of words where semantically similar words are positioned close to each other in the vector space.
- **GloVe**: Global Vectors for Word Representation - captures both global statistics and local context.
- **Contextual Embeddings**: Modern LLMs dynamically generate embeddings based on the surrounding context rather than using static mappings.

Sources: [_sidebar.md:6-11](), [README.md:40-45]()

## Language Model Basics

Language models are probabilistic models that predict the likelihood of word sequences. They form the core of all LLM functionality, enabling tasks from text completion to generation.

```mermaid
flowchart TD
    subgraph "Language Model Types"
        Statistical["Statistical Models"] --> Neural["Neural Models"]
        Neural --> Transformer["Transformer-based Models"]
    end
    
    subgraph "Processing Approach"
        Autoregressive["Autoregressive Models\n(Left-to-right)"]
        Bidirectional["Bidirectional Models"]
        MaskedLM["Masked Language Models"]
    end
    
    subgraph "Architecture Components"
        Encoder["Encoder"]
        Decoder["Decoder"]
        EncoderDecoder["Encoder-Decoder"]
        DecoderOnly["Decoder-only"]
    end
    
    Transformer --- Autoregressive
    Transformer --- Bidirectional
    Transformer --- MaskedLM
    
    Autoregressive --- DecoderOnly
    Bidirectional --- Encoder
    MaskedLM --- Encoder
    EncoderDecoder --- Autoregressive
```

### Key Distinctions in Model Architecture

- **Encoder Models** (e.g., BERT): Focus on understanding context through bidirectional attention. Well-suited for tasks requiring comprehension.
- **Decoder Models** (e.g., GPT, LLaMA): Generate text autoregressively (left-to-right). Modern chatbots and text generators predominantly use this approach.
- **Encoder-Decoder Models** (e.g., T5, BART): Combine both components, making them suitable for translation and summarization.

### Decoder-only Architecture in Modern LLMs

Most modern general-purpose LLMs use a decoder-only architecture because:

1. **Simplicity**: Focused on a single architectural component with a consistent training objective.
2. **Autoregressive Generation**: Natural way to generate coherent text sequences.
3. **In-context Learning**: Decoder-only models excel at learning from demonstrations within the prompt.
4. **Parameter Efficiency**: For the same parameter count, single-stack architectures can achieve greater depth.

Sources: [_sidebar.md:12-16](), [README.md:46-50]()

## Core Deep Learning Concepts

LLMs rely on several fundamental deep learning techniques and components that enable their advanced capabilities.

### Feature Extraction Mechanisms

The field has evolved through three major feature extraction paradigms:

1. **Convolutional Neural Networks (CNNs)**: Effective at capturing local patterns but limited in modeling long-range dependencies.
2. **Recurrent Neural Networks (RNNs)**: Process sequences sequentially, capturing temporal dependencies but facing challenges with long sequences.
3. **Transformers**: Use self-attention to model relationships between all elements in a sequence simultaneously, enabling parallel processing and better capturing of long-range dependencies.

```mermaid
flowchart LR
    subgraph "Neural Network Components"
        Embedding["Embedding Layer"]
        Attention["Attention Mechanisms"]
        FeedForward["Feed-Forward Networks"]
        LayerNorm["Layer Normalization"]
        Activations["Activation Functions"]
    end
    
    subgraph "Common Activation Functions"
        ReLU["ReLU"]
        GELU["GELU"]
        SiLU["SiLU/Swish"]
        Softmax["Softmax"]
    end
    
    Activations --- ReLU
    Activations --- GELU
    Activations --- SiLU
    Activations --- Softmax
```

### Activation Functions

Activation functions introduce non-linearity into neural networks, enabling them to learn complex patterns:

- **ReLU (Rectified Linear Unit)**: Simple and effective but can suffer from "dying ReLU" problem.
- **GELU (Gaussian Error Linear Unit)**: Commonly used in transformers like BERT and GPT.
- **SiLU/Swish**: Used in some modern architectures for its smooth properties.
- **Softmax**: Used for converting raw logits to probability distributions, particularly in the output layer.

### Attention Mechanisms

Attention allows models to focus on relevant parts of the input when generating each output token:

- **Self-Attention**: Relates different positions in a sequence to compute representations.
- **Multi-Head Attention (MHA)**: Runs multiple attention operations in parallel, focusing on different aspects of the input.
- **Multi-Query Attention (MQA)**: Optimizes memory usage by sharing key and value projections across attention heads.
- **Grouped-Query Attention (GQA)**: Compromise between MHA and MQA that balances performance and efficiency.

Sources: [_sidebar.md:17-18](), [README.md:51-52]()

## Relationship to Advanced Topics

The fundamental concepts covered in this document provide the foundation for understanding more advanced LLM topics covered elsewhere in this knowledge base:

```mermaid
flowchart TD
    LLMFundamentals["LLM Fundamentals"] --> LLMArchitecture["LLM Architecture\n(Transformers, Attention)"]
    LLMFundamentals --> TrainingMethods["Training Methods\n(Pre-training, Fine-tuning)"]
    LLMFundamentals --> DistTraining["Distributed Training\n(Parallelism Strategies)"]
    LLMFundamentals --> Inference["Inference Optimization\n(Quantization, KV-Cache)"]
    LLMFundamentals --> RLHF["RLHF\n(Alignment Techniques)"]
    LLMFundamentals --> Applications["LLM Applications\n(RAG, Agents)"]
    
    LLMArchitecture --> ModelVariants["Model Variants\n(LLaMA, ChatGLM, etc.)"]
    LLMArchitecture --> MoE["Mixture of Experts"]
    
    TrainingMethods --> SFT["Supervised Fine-Tuning"]
    TrainingMethods --> PEFT["Parameter-Efficient Fine-Tuning\n(LoRA, Adapters)"]
```

Understanding these fundamentals is essential for comprehending how modern LLMs are built, trained, optimized, and applied to solve a wide range of tasks.

Sources: [README.md:33-157](), [_sidebar.md:1-130]()

## Summary

LLM fundamentals encompass the essential concepts, techniques, and developments that form the foundation of modern large language models. From tokenization approaches that convert text to machine-readable inputs, to word embeddings that capture semantic relationships, to the architectural innovations that enable these models to process and generate coherent text - these fundamentals are crucial for understanding how LLMs work and how they can be effectively developed and applied.

The subsequent sections in this knowledge base build upon these fundamentals to explore specialized aspects of LLM technology, including detailed architectural components, training methodologies, optimization techniques, and applications.

Sources: [README.md:36-52]()

---

