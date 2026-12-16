<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/nlp_course · page 2 Core NLP Fundamentals · fetched 2026-11-19 -->

# Core NLP Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the fundamental Natural Language Processing (NLP) techniques covered in the first part of the YSDA NLP course. These fundamentals establish the technical foundation required before advancing to more complex topics such as transfer learning and large language models (covered in [Advanced NLP Techniques](#3)).

The Core NLP Fundamentals span four critical areas that constitute the building blocks of modern NLP systems:
- Word Embeddings
- Text Classification
- Language Modeling
- Sequence-to-Sequence Models with Attention

These topics follow a logical progression from understanding words to processing complete sentences and generating text, forming the essential knowledge base for any NLP practitioner.

Sources: [README.md:8-27]()

## Fundamental NLP Pathway

The following diagram illustrates the progression of core NLP fundamentals and how they relate to each other:

```mermaid
flowchart LR
    subgraph "Word Representations"
        W1["Word Embeddings"]
    end

    subgraph "Text Understanding"
        W2["Text Classification"]
    end

    subgraph "Generative Models"
        W3["Language Modeling"]
    end

    subgraph "Translation & Transformation"
        W4["Seq2Seq & Attention"]
    end

    W1 -->|"Feature inputs"| W2
    W1 -->|"Token representations"| W3
    W2 -->|"Classification techniques"| W4
    W3 -->|"Probabilistic generation"| W4
```

Sources: [README.md:9-27]()

## Weekly Curriculum Structure

Each topic within the Core NLP Fundamentals is structured as a weekly module that combines theoretical foundations with practical implementation:

| Week | Topic | Lecture Focus | Practical Component | Application |
|------|-------|---------------|---------------------|-------------|
| 1 | Word Embeddings | Distributional semantics, Word2Vec, GloVe | Playing with embeddings | Embedding-based machine translation |
| 2 | Text Classification | Classical & neural approaches | CNN text classification | Statistical & neural classification |
| 3 | Language Modeling | N-gram models, neural language models | Building N-gram LM from scratch | Neural LMs & smoothing techniques |
| 4 | Seq2seq & Attention | Encoder-decoder, attention mechanisms, transformer | Basic sequence-to-sequence model | Machine translation with attention |

Sources: [README.md:9-27]()

## Word Embeddings (Week 1)

Word embeddings are dense vector representations of words that capture semantic relationships. This module covers multiple approaches to generating these representations and evaluating their quality.

### Key Techniques and Concepts

```mermaid
flowchart TD
    WE["Word Embeddings"]
    WE --> CB["Count-based Methods"]
    WE --> NN["Neural Methods"]
    WE --> EVAL["Evaluation"]
    
    CB --> DS["Distributional Semantics"]
    
    NN --> W2V["Word2Vec"]
    NN --> G["GloVe"]
    
    EVAL --> INT["Intrinsic Evaluation"]
    EVAL --> EXT["Extrinsic Evaluation"]
    
    W2V --> CBOW["Continuous Bag of Words"]
    W2V --> SG["Skip-gram"]
    
    G --> CM["Count Matrix"]
    G --> LV["Learn Vectors"]
```

### Learning Objectives

- Understand distributional semantics principles
- Differentiate between count-based and prediction-based embedding methods
- Implement and evaluate Word2Vec and GloVe models
- Apply word embeddings to practical tasks like machine translation

### Practical Applications

The practical component focuses on using word embeddings as the foundation for an embedding-based machine translation system. This represents a direct application of vector space models to a complex NLP task.

Sources: [README.md:9-12]()

## Text Classification (Week 2)

Text classification is a fundamental NLP task that involves assigning predefined categories to text documents. This module covers both traditional machine learning approaches and neural network-based methods.

### Classification Framework

```mermaid
flowchart LR
    T["Text Input"] --> FE["Feature Extractor"]
    FE --> C["Classifier"]
    C --> L["Label Output"]
    
    subgraph "Feature Extractors"
        BOW["Bag of Words"]
        TF["TF-IDF"]
        WE["Word Embeddings"]
        CNN["CNN Features"]
        RNN["RNN Features"]
    end
    
    subgraph "Classifiers"
        NB["Naive Bayes"]
        LR["Logistic Regression/MaxEnt"]
        SVM["Support Vector Machines"]
        NN["Neural Networks"]
    end
```

### Neural Architectures for Classification

```mermaid
flowchart TD
    subgraph "Neural Network Models"
        CNN["Convolutional Models"]
        RNN["Recurrent Models"]
    end
    
    CNN --> F["Filters"]
    CNN --> P["Pooling"]
    CNN --> FC["Fully Connected"]
    
    RNN --> LSTM["LSTM Units"]
    RNN --> GRU["GRU Units"]
    RNN --> ATT["Attention"]
```

### Learning Objectives

- Understand the general framework of feature extraction and classification
- Implement classical approaches (Naive Bayes, Logistic Regression, SVM)
- Design and train neural network models for text classification
- Apply techniques for data augmentation and model interpretability

### Practical Applications

The seminar focuses on text classification using convolutional neural networks, while the homework involves implementing both statistical and neural approaches for comparative analysis.

Sources: [README.md:14-17]()

## Language Modeling (Week 3)

Language modeling is the task of predicting the next word or token in a sequence, forming the backbone of many generative NLP applications. This module covers both traditional n-gram approaches and modern neural methods.

### Language Model Framework

```mermaid
flowchart TD
    LM["Language Models"]
    LM --> NG["N-gram Models"]
    LM --> NLM["Neural Language Models"]
    LM --> EVAL["Evaluation"]
    
    NG --> CP["Conditional Probability"]
    NG --> SM["Smoothing Techniques"]
    
    NLM --> RNN["Recurrent Models"]
    NLM --> CNN["Convolutional Models"]
    NLM --> WT["Weight Tying"]
    
    EVAL --> PP["Perplexity"]
    EVAL --> BLEU["BLEU Score"]
```

### Language Model Architecture Comparison

| Model Type | Context Window | Parameters | Advantages | Limitations |
|------------|----------------|------------|------------|-------------|
| N-gram | Fixed (N-1) words | Count tables | Simple, interpretable | Sparse data, limited context |
| Feed-forward NN | Fixed window | Dense layers | Fast training | Limited context |
| RNN-based | Unlimited | Recurrent layers | Captures long dependencies | Training challenges |
| CNN-based | Fixed but large | Convolutional filters | Parallel processing | Fixed context window |

### Learning Objectives

- Understand the left-to-right language modeling framework
- Implement n-gram language models with various smoothing techniques
- Design neural language models using recurrent and convolutional architectures
- Evaluate language models using appropriate metrics
- Apply weight tying and other optimization techniques

### Practical Applications

Students build an n-gram language model from scratch in the seminar and explore neural language models and smoothing techniques in the homework assignments.

Sources: [README.md:19-22]()

## Sequence-to-Sequence Models (Week 4)

Sequence-to-sequence (Seq2seq) models convert one sequence to another, such as translating between languages. This module introduces the encoder-decoder framework and attention mechanisms, culminating in the transformer architecture.

### Seq2seq Architecture

```mermaid
flowchart LR
    input["Input Sequence"] --> enc["Encoder"]
    enc --> rep["Representation"]
    rep --> dec["Decoder"]
    dec --> output["Output Sequence"]
    
    subgraph "Attention Mechanism"
        rep --> score["Score Function"]
        score --> weights["Attention Weights"]
        weights --> context["Context Vector"]
        context --> dec
    end
```

### Transformer Architecture

```mermaid
flowchart TD
    input["Input"] --> embed["Embedding + Positional Encoding"]
    embed --> sa1["Self-Attention"]
    sa1 --> ff1["Feed Forward"]
    ff1 --> enc["Encoder Output"]
    
    target["Target (Shifted)"] --> tembed["Embedding + Positional Encoding"]
    tembed --> msa["Masked Self-Attention"]
    msa --> mha["Multi-Head Attention"]
    enc --> mha
    mha --> ff2["Feed Forward"]
    ff2 --> output["Output Probabilities"]
    
    subgraph "Multi-Head Attention Detail"
        q["Query"] 
        k["Key"]
        v["Value"]
        q & k & v --> ah["Attention Heads"]
        ah --> concat["Concatenate"]
        concat --> proj["Projection"]
    end
```

### Attention Types

| Attention Type | Description | Use Case |
|----------------|-------------|----------|
| General Attention | Links encoder states to decoder states | Machine translation |
| Self-Attention | Relates positions within a sequence | Contextual representation |
| Masked Self-Attention | Prevents looking at future tokens | Autoregressive generation |
| Multi-Head Attention | Multiple attention mechanisms in parallel | Captures different relationships |

### Learning Objectives

- Understand the encoder-decoder framework and training process
- Implement beam search and other inference techniques
- Design and apply various attention mechanisms
- Comprehend the transformer architecture components
- Learn subword segmentation techniques like BPE
- Analyze attention heads and linguistic structures

### Practical Applications

The seminar involves building a basic sequence-to-sequence model, while the homework focuses on implementing machine translation with attention mechanisms.

Sources: [README.md:24-27]()

## Integration with Advanced Topics

The core NLP fundamentals provide the necessary foundation for understanding and implementing more advanced techniques covered later in the curriculum.

```mermaid
flowchart TB
    subgraph "Core NLP Fundamentals"
        WE["Word Embeddings"]
        TC["Text Classification"]
        LM["Language Modeling"]
        S2S["Seq2seq & Attention"]
    end
    
    subgraph "Advanced NLP Techniques"
        TL["Transfer Learning"]
        LLM["Large Language Models"]
        PEFT["Parameter-Efficient Fine-Tuning"]
        RLHF["Reinforcement Learning from Human Feedback"]
    end
    
    subgraph "Special Topics"
        DA["Domain Adaptation"]
        EI["Efficient Inference"]
        RAG["Retrieval Augmented Generation"]
    end
    
    WE --> TL
    TC --> TL
    LM --> LLM
    S2S --> LLM
    
    TL --> PEFT
    LLM --> PEFT
    LLM --> RLHF
    
    TL --> DA
    LLM --> EI
    LLM --> RAG
```

This progression illustrates how mastering core NLP fundamentals is essential for working with advanced techniques such as large language models and their optimization methods.

Sources: [README.md:8-56]()

## Implementation Environment

All practical components of the Core NLP Fundamentals are implemented in Python, primarily using PyTorch and TensorFlow frameworks as indicated in the repository structure.

### Technologies Used

- **Programming Languages**: Python
- **Deep Learning Frameworks**: PyTorch, TensorFlow 
- **Development Environment**: Jupyter Notebooks

Weekly materials are organized in dedicated folders (week01_embeddings, week02_classification, etc.) containing lecture slides, seminar notebooks, and homework assignments.

Sources: [README.md:3-4]()

---

