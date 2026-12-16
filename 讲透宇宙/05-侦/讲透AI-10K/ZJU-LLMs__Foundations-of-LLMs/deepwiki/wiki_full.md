# Page: Foundations of LLMs Overview

# Foundations of LLMs Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Foundations_of_LLMs(English_version)/Foundation_of_LLMs.pdf](Foundations_of_LLMs(English_version)/Foundation_of_LLMs.pdf)
- [Foundations_of_LLMs(English_version)/readme.md](Foundations_of_LLMs(English_version)/readme.md)
- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



This wiki provides documentation for the [Foundations of LLMs](https://github.com/ZJU-LLMs/Foundations-of-LLMs) repository, which contains comprehensive educational materials about Large Language Models (LLMs). The repository serves as a structured learning resource focusing on the theoretical foundations and practical applications of large language models.

## Purpose and Scope

The "Foundations of LLMs" repository aims to provide systematic explanations of foundational knowledge and introduce cutting-edge technologies related to large language models. The materials are designed to be accessible, rigorous, and in-depth, suitable for researchers, students, and practitioners interested in understanding LLMs.

The repository contains:
- A complete textbook (available in Chinese with English translation)
- Chapter-specific PDF files
- Curated research paper collections for each chapter
- Regular updates to track the latest advancements in LLM technology

Sources: [readme.md:15-19]()

## Repository Structure

The repository is organized around a central textbook titled "大模型基础" (Foundations of LLMs), with supporting materials and translations.

```mermaid
graph TD
    A["Foundations of LLMs Repository"] --> B["Chinese Textbook: 大模型基础"]
    A --> C["English Translation: Foundations of LLMs"]
    A --> D["Research Paper Collections"]
    
    B --> B1["Complete PDF"]
    B --> B2["Individual Chapter PDFs"]
    
    C --> C1["GPT-translated PDF"]
    
    D --> D1["Chapter-specific Paper Lists"]
    
    classDef main fill:#f5f5f5,stroke:#333,stroke-width:2px
    classDef secondary fill:#f5f5f5,stroke:#333
    
    class A main
    class B,C,D secondary
```

The repository provides direct access to educational content through multiple pathways, with the Chinese textbook serving as the primary resource and the English translation as a supplementary offering.

Sources: [readme.md:19-21](), [Foundations_of_LLMs(English_version)/readme.md:1]()

## Textbook Content

The textbook is structured into six chapters that progress from basic concepts to advanced techniques in LLM technology:

```mermaid
graph LR
    subgraph "Core Chapters"
        C1["Ch 1: Language Model Basics"]
        C2["Ch 2: Large Language Model Architectures"]
        C3["Ch 3: Prompt Engineering"]
        C4["Ch 4: Parameter-Efficient Fine-Tuning"]
        C5["Ch 5: Model Editing"]
        C6["Ch 6: Retrieval-Augmented Generation"]
    end
    
    C1 --> C2
    C2 --> C3
    C2 --> C4
    C2 --> C5
    C2 --> C6
    
    C3 -.-> C4
    C4 -.-> C5
    C5 -.-> C6
```

In this diagram, solid lines represent strong dependencies (prerequisites), while dashed lines indicate related concepts that build on each other but can be studied somewhat independently.

Sources: [readme.md:23-96]()

### Chapter Contents

The textbook covers the following main topics across its six chapters:

| Chapter | Title | Key Topics |
|---------|-------|------------|
| 1 | Language Model Basics | Statistical LMs, RNN-based LMs, Transformer-based LMs, Sampling methods, Evaluation metrics |
| 2 | Large Language Model Architectures | Big data & big models, Architecture overview, Encoder-only models, Encoder-Decoder models, Decoder-only models |
| 3 | Prompt Engineering | Introduction to prompting, Few-shot learning, Chain-of-thought, Prompt techniques, Applications |
| 4 | Parameter-Efficient Fine-Tuning | Introduction, Parameter addition methods, Parameter selection methods, Low-rank adaptation, Practical applications |
| 5 | Model Editing | Introduction, Classic methods, T-Patcher, ROME, Applications |
| 6 | Retrieval-Augmented Generation | Introduction, Architecture, Knowledge retrieval, Generation enhancement, Practical applications |

Each chapter builds upon the previous content while introducing new concepts and techniques for working with large language models.

Sources: [readme.md:31-95]()

## LLM Technology Evolution

The textbook covers the progression of language model technologies and their relationships:

```mermaid
flowchart LR
    subgraph "Language Model Evolution"
        A["Statistical LM"] --> B["RNN-based LM"]
        B --> C["Transformer-based LM"]
        
        C --> D["Encoder-only Models<br/>(e.g., BERT)"]
        C --> E["Encoder-Decoder Models<br/>(e.g., T5)"]
        C --> F["Decoder-only Models<br/>(e.g., GPT, LLaMA)"]
    end
    
    subgraph "Enhancement Techniques"
        G["Prompt Engineering"]
        H["Parameter-Efficient Fine-Tuning"]
        I["Model Editing"]
        J["Retrieval-Augmented Generation"]
    end
    
    F --> G
    F --> H
    F --> I
    F --> J
```

This diagram illustrates how language models have evolved from statistical methods to advanced neural architectures, and how various enhancement techniques can be applied to modern decoder-only large language models.

Sources: [readme.md:31-95]()

## Resource Access

The textbook and related materials are accessible through various paths in the repository:

```mermaid
graph TD
    A["Repository Root"] --> B["Complete PDF:<br/>大模型基础 完整版.pdf"]
    A --> C["Chapter PDFs Directory:<br/>《大模型基础》分章节内容/"]
    A --> D["Research Papers:<br/>大模型经典论文列表/"]
    A --> E["English Version:<br/>Foundations_of_LLMs/"]
    
    C --> C1["Ch 1: 语言模型基础.pdf"]
    C --> C2["Ch 2: 大语言模型架构.pdf"]
    C --> C3["Ch 3: Prompt 工程.pdf"]
    C --> C4["Ch 4: 参数高效微调.pdf"]
    C --> C5["Ch 5: 模型编辑.pdf"]
    C --> C6["Ch 6: 检索增强生成.pdf"]
```

The current path to the complete textbook PDF is `《大模型基础》教材/大模型基础 完整版.pdf`. Individual chapter PDFs and related research papers are organized in separate directories.

Sources: [readme.md:19-21]()

## English Translation Status

The English version of the textbook is currently available as a draft translation generated using GPT. The repository maintainers plan to refine the English writing in future updates.

Sources: [Foundations_of_LLMs(English_version)/readme.md:1]()

## Future Developments

The author team plans to continue exploring additional areas related to large language models, including:

1. LLM inference acceleration
2. LLM agents
3. Other emerging LLM technologies

The repository is maintained with a commitment to monthly updates, ensuring that the content remains current with the rapidly evolving field of large language models.

Sources: [readme.md:17]()

## How to Contribute

For questions or suggestions about the textbook, users can contact the team via email at xuwenyi@zju.edu.cn. The repository welcomes feedback, issues, and contributions to help improve the educational materials.

Sources: [readme.md:112]()

---

# Page: Textbook Structure and Content

# Textbook Structure and Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document describes the organization and content structure of the "Foundations of LLMs" (大模型基础) textbook. It provides an overview of the chapter organization, topic progression, and how different concepts in the field of Large Language Models build upon each other. For information about accessing the textbook resources, see [Resource Access Guide](#4).

Sources: [readme.md:15-19]()

## Textbook Organization

The "Foundations of LLMs" textbook consists of six comprehensive chapters that progress from fundamental language model concepts to advanced LLM techniques. Each chapter is designed to build upon previous knowledge while introducing new concepts and methodologies.

```mermaid
flowchart TD
    A["Foundations of LLMs Textbook"] --> B["Chapter 1: Language Model Basics"]
    A --> C["Chapter 2: Large Language Model Architectures"]
    A --> D["Chapter 3: Prompt Engineering"]
    A --> E["Chapter 4: Parameter-Efficient Fine-Tuning"]
    A --> F["Chapter 5: Model Editing"]
    A --> G["Chapter 6: Retrieval-Augmented Generation"]
    
    subgraph "Fundamental Concepts"
        B
        C
    end
    
    subgraph "Advanced Techniques"
        D
        E
        F
        G
    end
```

Sources: [readme.md:23-96]()

## Chapter Structure and Content

Each chapter of the textbook is organized into subsections that cover specific topics. The table below provides a detailed overview of the structure and content of each chapter.

| Chapter | Title | Key Subsections |
|---------|-------|----------------|
| 1 | Language Model Basics | 1.1 Statistical Language Models<br>1.2 RNN-based Language Models<br>1.3 Transformer-based Language Models<br>1.4 Language Model Sampling Methods<br>1.5 Language Model Evaluation |
| 2 | Large Language Model Architectures | 2.1 Big Data + Large Models → New Intelligence<br>2.2 LLM Architectures Overview<br>2.3 Encoder-only LLMs<br>2.4 Encoder-Decoder LLMs<br>2.5 Decoder-only LLMs<br>2.6 Non-Transformer Architectures |
| 3 | Prompt Engineering | 3.1 Introduction to Prompt Engineering<br>3.2 In-context Learning<br>3.3 Chain-of-Thought<br>3.4 Prompt Techniques<br>3.5 Related Applications |
| 4 | Parameter-Efficient Fine-Tuning | 4.1 Introduction to PEFT<br>4.2 Parameter Addition Methods<br>4.3 Parameter Selection Methods<br>4.4 Low-Rank Adaptation Methods<br>4.5 Practice and Applications |
| 5 | Model Editing | 5.1 Introduction to Model Editing<br>5.2 Classical Model Editing Methods<br>5.3 Parameter Addition Method: T-Patcher<br>5.4 Localization Editing Method: ROME<br>5.5 Model Editing Applications |
| 6 | Retrieval-Augmented Generation | 6.1 Introduction to RAG<br>6.2 RAG Architecture<br>6.3 Knowledge Retrieval<br>6.4 Generation Enhancement<br>6.5 Practice and Applications |

Sources: [readme.md:25-95]()

## Content Progression and Dependencies

The textbook follows a logical progression, with early chapters establishing foundational knowledge that later chapters build upon. The diagram below illustrates these relationships and dependencies.

```mermaid
graph LR
    A["Chapter 1: Language Model Basics"] --> B["Chapter 2: LLM Architectures"]
    
    B --> C["Chapter 3: Prompt Engineering"]
    B --> D["Chapter 4: Parameter-Efficient Fine-Tuning"]
    B --> E["Chapter 5: Model Editing"]
    B --> F["Chapter 6: Retrieval-Augmented Generation"]
    
    C -.-> D["Parameter-Efficient Fine-Tuning"]
    D -.-> E["Model Editing"]
    E -.-> F["Retrieval-Augmented Generation"]
    
    classDef chapter font-weight:bold
    class A,B,C,D,E,F chapter
```

Sources: [readme.md:15-19]()

## Technical Evolution and Concept Relationships

The textbook covers the evolution of language model technologies and techniques, from traditional statistical approaches to state-of-the-art large language models.

```mermaid
flowchart TB
    subgraph "Language Model Evolution"
        A["Statistical Language Models"] --> B["RNN-based Language Models"]
        B --> C["Transformer-based Language Models"]
        
        C --> D["Encoder-only Models (BERT)"]
        C --> E["Encoder-Decoder Models (T5)"]
        C --> F["Decoder-only Models (GPT, LLaMA)"]
    end
    
    subgraph "Advanced Techniques"
        G["Prompt Engineering Techniques"]
        H["Parameter-Efficient Fine-Tuning Methods"]
        I["Model Editing Approaches"]
        J["Retrieval-Augmented Generation"]
    end
    
    F --> G
    F --> H
    F --> I
    F --> J
```

Sources: [readme.md:30-51](), [readme.md:52-95]()

## Thematic Elements

Each chapter uses a specific animal theme to illustrate technical concepts, making the content more accessible and memorable. The book's cover features six animals representing the six chapters, with plans to add more animals as new content is developed.

```mermaid
graph TD
    A["Foundations of LLMs Textbook"] --> B["Animal Themes for Concept Illustration"]
    B --> C["Six Animals on Cover Representing Six Chapters"]
    
    A --> D["Monthly Updates"]
    D --> E["Future Topics"]
    E --> F["LLM Inference Acceleration"]
    E --> G["LLM Agents"]
```

Sources: [readme.md:15-17]()

## Availability and Access

The textbook is available in both complete and chapter-by-chapter PDF formats. Each chapter's content is accompanied by a curated list of related research papers, which are regularly updated to reflect the latest developments in the field. For detailed information on accessing these resources, please refer to the [Resource Access Guide](#4).

Sources: [readme.md:19]()

## Summary

The "Foundations of LLMs" textbook provides a comprehensive educational resource on Large Language Models, structured in a logical progression from fundamental concepts to advanced techniques. The six chapters cover traditional language models, modern LLM architectures, prompt engineering, parameter-efficient fine-tuning, model editing, and retrieval-augmented generation. Each chapter includes both theoretical foundations and practical applications, and is accompanied by relevant research papers for deeper exploration.

Sources: [readme.md:15-95]()

---

# Page: Language Model Basics (Chapter 1)

# Language Model Basics (Chapter 1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



This document covers the foundational concepts of language models as presented in Chapter 1 of the "Foundations of LLMs" textbook. It provides essential background knowledge on language modeling techniques, from traditional statistical approaches through RNN-based models to modern Transformer-based architectures.

For information about specific LLM architecture implementations that build upon these concepts, see [Large Language Model Architectures (Chapter 2)](#2.2).

## Overview of Chapter Content

Chapter 1 covers five main areas:

1. Statistical language models (Section 1.1)
2. RNN-based language models (Section 1.2)
3. Transformer-based language models (Section 1.3)
4. Language model sampling methods (Section 1.4)
5. Language model evaluation (Section 1.5)

Sources: [readme.md:30-39]()

## Evolution of Language Modeling Approaches

The following diagram illustrates the evolution of language modeling approaches covered in Chapter 1, showing the progression from simple statistical methods to the foundation of modern LLMs:

```mermaid
flowchart LR
    StatLM["Statistical LMs"] --> RNNLM["RNN-based LMs"]
    RNNLM --> TransLM["Transformer-based LMs"]
    
    StatLM -- "n-gram approach" --> Ngram["Limited context window"]
    RNNLM -- "sequential processing" --> RNNTypes["Better for longer dependencies"]
    TransLM -- "parallel processing" --> Attention["Global context through attention"]
```

Sources: [readme.md:30-39]()

## Statistical Language Models (Section 1.1)

Statistical language models predict the probability of a sequence of words based on statistical patterns found in text corpora. The core principle is calculating the conditional probability of a word given its preceding context.

### N-gram Model Architecture

```mermaid
flowchart TD
    Corpus["Training Corpus"] --> TokenCount["Count Token Sequences"]
    TokenCount --> ProbCalc["Calculate P(wₙ|w₁...wₙ₋₁)"]
    ProbCalc --> Smooth["Apply Smoothing Techniques"]
    Smooth --> ProbTable["Probability Tables"]
    
    Context["Input Context"] --> Lookup["Probability Lookup"]
    ProbTable --> Lookup
    Lookup --> NextToken["Generate Next Token"]
```

### Limitations of Statistical Models

- Fixed context window (typically 3-5 words)
- Sparse data problem for longer n-grams
- Unable to capture long-range dependencies
- Lack of semantic understanding

Sources: [readme.md:32]()

## RNN-based Language Models (Section 1.2)

Recurrent Neural Networks (RNNs) addressed many limitations of statistical models by maintaining a hidden state that can capture information from all previously seen words.

### RNN Architecture for Language Modeling

```mermaid
flowchart LR
    x1["x₁ (input)"] --> h1["h₁ (hidden state)"]
    h1 --> y1["y₁ (output)"]
    h1 --> h2["h₂ (hidden state)"]
    
    x2["x₂ (input)"] --> h2
    h2 --> y2["y₂ (output)"]
    h2 --> h3["h₃ (hidden state)"]
    
    x3["x₃ (input)"] --> h3
    h3 --> y3["y₃ (output)"]
    h3 --> hNext["..."]
```

### Advanced RNN Architectures

To address the vanishing gradient problem in standard RNNs, specialized architectures were developed:

#### LSTM (Long Short-Term Memory)

```mermaid
flowchart LR
    input["Input"] --> inputGate["Input Gate"]
    input --> forgetGate["Forget Gate"]
    input --> outputGate["Output Gate"]
    input --> cellInput["Cell Input"]
    
    inputGate --> cellState["Cell State"]
    forgetGate --> cellState
    cellState --> outputGate
    outputGate --> hiddenOutput["Hidden Output"]
```

#### GRU (Gated Recurrent Unit)

```mermaid
flowchart LR
    input["Input"] --> updateGate["Update Gate"]
    input --> resetGate["Reset Gate"]
    input --> candidateState["Candidate State"]
    
    resetGate --> candidateState
    updateGate --> hiddenState["Hidden State"]
    candidateState --> hiddenState
```

Sources: [readme.md:33]()

## Transformer-based Language Models (Section 1.3)

The Transformer architecture, introduced in the "Attention Is All You Need" paper, revolutionized language modeling by replacing recurrence with attention mechanisms.

### Transformer Architecture

```mermaid
flowchart TD
    inputTokens["Input Tokens"] --> embeddings["Token Embeddings"]
    embeddings --> posEncoding["Positional Encoding"]
    posEncoding --> attention["Self-Attention Layers"]
    attention --> feedforward["Feed-Forward Networks"]
    feedforward --> layerNorm["Layer Normalization"]
    layerNorm --> outputLayer["Output Probabilities"]
```

### Self-Attention Mechanism

```mermaid
flowchart LR
    inputEmb["Input Embeddings"] --> queryVec["Query Vectors (Q)"]
    inputEmb --> keyVec["Key Vectors (K)"]
    inputEmb --> valueVec["Value Vectors (V)"]
    
    queryVec --> matrixMult["Matrix Multiplication (QK^T)"]
    keyVec --> matrixMult
    matrixMult --> scaling["Scaling (÷ √d_k)"]
    scaling --> softmax["Softmax"]
    softmax --> attentionWeights["Attention Weights"]
    
    attentionWeights --> output["Output"]
    valueVec --> output
```

Sources: [readme.md:34]()

## Language Model Sampling Methods (Section 1.4)

Once a language model is trained, there are various methods to generate text from it.

### Text Generation Approaches

```mermaid
flowchart TD
    modelOutput["Probability Distribution"] --> greedy["Greedy Decoding"]
    modelOutput --> beam["Beam Search"]
    modelOutput --> topK["Top-k Sampling"]
    modelOutput --> topP["Nucleus Sampling (Top-p)"]
    modelOutput --> temp["Temperature Scaling"]
    
    greedy --> deterministic["Deterministic Methods"]
    beam --> deterministic
    
    topK --> stochastic["Stochastic Methods"]
    topP --> stochastic
    temp --> stochastic
```

| Method | Description | Trade-offs |
|--------|-------------|------------|
| Greedy Decoding | Select highest probability token | Most predictable, least diverse |
| Beam Search | Maintain top-k sequences | Balance between quality and diversity |
| Top-k Sampling | Sample from k most likely tokens | More diverse than greedy/beam |
| Nucleus (Top-p) | Sample from cumulative probability exceeding p | Adaptive diversity |
| Temperature Sampling | Adjust probability distribution | Control randomness |

Sources: [readme.md:37]()

## Language Model Evaluation (Section 1.5)

Language models are evaluated using various metrics depending on the task and objective.

### Evaluation Methods and Metrics

```mermaid
flowchart TD
    evalApproaches["Evaluation Approaches"] --> intrinsic["Intrinsic Evaluation"]
    evalApproaches --> extrinsic["Extrinsic Evaluation"]
    
    intrinsic --> perplexity["Perplexity"]
    intrinsic --> crossEntropy["Cross-entropy Loss"]
    
    extrinsic --> bleu["BLEU Score"]
    extrinsic --> rouge["ROUGE Metrics"]
    extrinsic --> human["Human Evaluation"]
    extrinsic --> taskSpecific["Task-specific Metrics"]
```

| Metric | Purpose | Interpretation |
|--------|---------|----------------|
| Perplexity | Measures model uncertainty | Lower is better |
| Cross-entropy | Measures prediction accuracy | Lower is better |
| BLEU | Measures translation quality | Higher is better |
| ROUGE | Measures summary quality | Higher is better |
| Human Evaluation | Direct quality assessment | Subjective scores |

Sources: [readme.md:38]()

## Connection to Advanced LLM Topics

The foundational concepts covered in Chapter 1 provide the necessary background for understanding more advanced LLM architectures and techniques covered in subsequent chapters. The evolution from statistical models to Transformer-based architectures establishes the groundwork for modern LLMs like GPT, LLaMA, and others.

For information on specific large language model architectures that build on these foundations, see [Large Language Model Architectures (Chapter 2)](#2.2). To learn how to effectively interact with language models through prompting, see [Prompt Engineering (Chapter 3)](#2.3).

Sources: [readme.md:21-95]()

---

# Page: Large Language Model Architectures (Chapter 2)

# Large Language Model Architectures (Chapter 2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Large Language Model (LLM) architectures as presented in Chapter 2 of the "Foundations of LLMs" textbook. It covers the evolution from traditional language models to modern LLM architectures, examining the three primary transformer-based paradigms: Encoder-only, Encoder-Decoder, and Decoder-only architectures, as well as emerging non-transformer alternatives. For information about traditional language models and their foundations, see [Language Model Basics (Chapter 1)](#2.1).

Sources: [readme.md:42-51]()

## The Emergence of Large Language Models

Large Language Models represent a paradigm shift in AI, enabled by the convergence of big data, increased computing power, and architectural innovations. Chapter 2 explores how the combination of massive datasets and sophisticated model architectures has created a new form of intelligence capable of understanding and generating human language with unprecedented capabilities.

### From Traditional Models to LLMs

```mermaid
flowchart LR
    A["Statistical LMs"] --> B["Neural LMs (RNNs)"]
    B --> C["Transformer-based LMs"]
    C --> D["Large-scale Transformer Models"]
    
    subgraph "Model Size"
        E["Millions of Parameters"] --> F["Billions of Parameters"] --> G["Trillions of Parameters"]
    end
    
    C -.-> E
    D -.-> F
    D -.-> G
```

The evolution of language models has progressed from statistical approaches to neural network-based models, culminating in transformer architectures that can scale to unprecedented sizes. This scaling, combined with architectural innovations, has unlocked emergent capabilities not observed in smaller models.

Sources: [readme.md:42-45]()

## Major Architectural Paradigms

LLMs primarily follow three architectural paradigms, all building upon the original Transformer architecture but with different configurations and training objectives.

```mermaid
flowchart TD
    A["Transformer Architecture"] --> B["Encoder-only Models"]
    A --> C["Encoder-Decoder Models"]
    A --> D["Decoder-only Models"]
    
    B --> B1["Example: BERT"]
    B --> B2["Example: RoBERTa"]
    
    C --> C1["Example: T5"]
    C --> C2["Example: BART"]
    
    D --> D1["Example: GPT"]
    D --> D2["Example: LLaMA"]
    
    subgraph "Primary Tasks"
        B3["Understanding"]
        C3["Translation/Summarization"]
        D3["Generation"]
    end
    
    B -.-> B3
    C -.-> C3
    D -.-> D3
```

Each architectural paradigm has distinct characteristics, strengths, and ideal use cases, making them suitable for different applications in natural language processing.

Sources: [readme.md:42-51]()

## Encoder-only Architecture

Encoder-only models utilize only the encoder portion of the Transformer architecture. These models excel at understanding and extracting meaning from text but are not designed for text generation.

### Key Characteristics

- Bidirectional attention (can attend to both left and right context)
- Typically trained with masked language modeling objectives
- Optimized for understanding rather than generation
- Output is contextualized representations of input text

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Encoder-only Model"
        I["Input Text"] --> E["Embedding Layer"]
        E --> L1["Encoder Layer 1"]
        L1 --> L2["Encoder Layer 2"]
        L2 --> LN["Encoder Layer N"]
        LN --> R["Contextualized Representations"]
    end
    
    subgraph "Applications"
        R --> T1["Classification"]
        R --> T2["Named Entity Recognition"]
        R --> T3["Question Answering"]
        R --> T4["Sentiment Analysis"]
    end
```

### Notable Examples

| Model     | Release Year | Parameters | Key Innovations                                |
|-----------|--------------|------------|------------------------------------------------|
| BERT      | 2018         | 110M-340M  | Masked language modeling, bidirectional attention |
| RoBERTa   | 2019         | 125M-355M  | Improved training methodology                   |
| ALBERT    | 2019         | 12M-235M   | Parameter reduction techniques                  |
| DeBERTa   | 2020         | 86M-1.5B   | Disentangled attention mechanisms              |

Sources: [readme.md:45]()

## Encoder-Decoder Architecture

Encoder-Decoder models utilize both the encoder and decoder components of the Transformer architecture. These models are designed for sequence-to-sequence tasks, making them ideal for translation, summarization, and other tasks that transform one sequence into another.

### Key Characteristics

- Encoder processes the input sequence bidirectionally
- Decoder generates output autoregressively (one token at a time)
- Cross-attention mechanism allows decoder to focus on relevant parts of encoded input
- Commonly trained with sequence-to-sequence objectives

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Encoder-Decoder Model"
        I["Input Text"] --> EE["Encoder Embeddings"]
        EE --> EL1["Encoder Layer 1"]
        EL1 --> EL2["Encoder Layer 2"]
        EL2 --> ELN["Encoder Layer N"]
        ELN --> ER["Encoder Representations"]
        
        BO["Beginning of Output"] --> DE["Decoder Embeddings"]
        DE --> DL1["Decoder Layer 1"]
        DL1 --> DL2["Decoder Layer 2"]
        DL2 --> DLN["Decoder Layer N"]
        
        ER --> DL1
        ER --> DL2
        ER --> DLN
        
        DLN --> O["Output Probabilities"]
        O --> P["Predicted Token"]
        P --> DE
    end
```

### Notable Examples

| Model      | Release Year | Parameters  | Key Innovations                                |
|------------|--------------|-------------|------------------------------------------------|
| T5         | 2019         | 60M-11B     | Text-to-text framework, unified task approach  |
| BART       | 2019         | 140M-400M   | Denoising autoencoder pre-training             |
| mT5        | 2020         | 300M-13B    | Multilingual extension of T5                   |
| PaLM-E     | 2023         | 562B        | Embodied multimodal language model             |

Sources: [readme.md:48]()

## Decoder-only Architecture

Decoder-only models utilize only the decoder portion of the Transformer architecture. These models excel at text generation and have become the dominant paradigm for modern LLMs due to their scalability and capabilities.

### Key Characteristics

- Unidirectional (causal) attention mechanism
- Trained with autoregressive language modeling objectives
- Optimized for generation tasks
- Can be adapted to understanding tasks through prompt engineering

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Decoder-only Model"
        I["Input Prompt"] --> E["Embedding Layer"]
        E --> L1["Decoder Layer 1"]
        L1 --> L2["Decoder Layer 2"]
        L2 --> LN["Decoder Layer N"]
        LN --> O["Output Probabilities"]
        O --> P["Generated Token"]
        P --> E
    end
    
    subgraph "Causal Attention"
        N1["Token 1"] --> N1
        N2["Token 2"] --> N1
        N2 --> N2
        N3["Token 3"] --> N1
        N3 --> N2
        N3 --> N3
        
        N4["Token 4"] --> N1
        N4 --> N2
        N4 --> N3
        N4 --> N4
    end
```

### Notable Examples

| Model       | Release Year | Parameters   | Key Innovations                               |
|-------------|--------------|--------------|-----------------------------------------------|
| GPT-3       | 2020         | 175B         | Scale-driven emergent abilities               |
| LLaMA       | 2023         | 7B-65B       | Efficient training, open weights              |
| PaLM        | 2022         | 8B-540B      | Pathways training system                      |
| GPT-4       | 2023         | Undisclosed  | Multimodal capabilities, enhanced reasoning   |
| Falcon      | 2023         | 7B-180B      | Efficient architecture optimizations          |

Sources: [readme.md:49]()

## Non-Transformer Architectures

While Transformer-based models dominate the LLM landscape, alternative architectures are being explored to address limitations of the Transformer design, particularly regarding computational efficiency and long-range dependencies.

### Key Alternative Approaches

```mermaid
flowchart LR
    T["Transformer-based LLMs"] --> A["Architectural Alternatives"]
    
    A --> S["State Space Models"]
    S --> SM["Example: Mamba"]
    
    A --> L["Linear Attention Models"]
    L --> LM["Example: Linear Transformers"]
    
    A --> R["Recurrence-based Models"]
    R --> RM["Example: RWKV"]
    
    A --> H["Hybrid Architectures"]
    H --> HM["Example: Transformer-MLP hybrids"]
```

### Comparison of Non-Transformer Approaches

| Architecture Type | Computational Complexity | Advantages | Limitations |
|-------------------|--------------------------|------------|-------------|
| State Space Models | O(n) | Efficient handling of long sequences | Relatively new, less explored |
| Linear Attention | O(n) or O(n log n) | Scalable to longer sequences | Potential quality trade-offs |
| Recurrence-based | O(n) | Memory efficiency | May struggle with parallelization |
| Hybrid | Varies | Combines strengths of multiple approaches | More complex to implement and train |

Sources: [readme.md:50]()

## Architectural Comparison

Different LLM architectures have distinct characteristics that make them suitable for different applications.

```mermaid
graph TD
    subgraph "Model Architectures"
        E["Encoder-only"] --> B["Bidirectional Context"]
        E --> U["Understanding Tasks"]
        
        ED["Encoder-Decoder"] --> C["Cross-Attention Mechanism"]
        ED --> T["Transformation Tasks"]
        
        D["Decoder-only"] --> A["Autoregressive Generation"]
        D --> G["Generative Tasks"]
    end
    
    subgraph "Scaling Properties"
        E -.-> ES["Limited Scaling Benefits"]
        ED -.-> EDS["Moderate Scaling Benefits"]
        D -.-> DS["Strong Scaling Benefits"]
    end
    
    subgraph "Computational Requirements"
        E -.-> ER["Lower Inference Cost"]
        ED -.-> EDR["Higher Training Cost"]
        D -.-> DR["Higher Inference Cost"]
    end
```

### Architecture Selection Guide

| Task Type | Recommended Architecture | Example Models | Rationale |
|-----------|--------------------------|----------------|-----------|
| Text Classification | Encoder-only | BERT, RoBERTa | Optimized for understanding context |
| Sentiment Analysis | Encoder-only | BERT, DeBERTa | Strong contextual representation |
| Machine Translation | Encoder-Decoder | T5, BART | Designed for sequence transformation |
| Summarization | Encoder-Decoder or Decoder-only | BART, GPT-3.5 | Ability to condense while preserving meaning |
| Open-ended Generation | Decoder-only | GPT-4, LLaMA | Excels at creative and flexible text generation |
| Dialogue Systems | Decoder-only | GPT-3.5, Claude | Can maintain conversational context |
| Code Generation | Decoder-only | Codex, StarCoder | Strong generative capabilities with structured output |

Sources: [readme.md:42-51]()

## Conclusion

Chapter 2 provides a comprehensive exploration of large language model architectures, highlighting the strengths, weaknesses, and ideal use cases for each architectural paradigm. Understanding these architectural differences is essential for selecting the appropriate model type for specific applications and for advancing the field through architectural innovations.

The dominant trend in recent years has been towards decoder-only architectures due to their scalability and remarkable emergent capabilities as model size increases. However, encoder-only and encoder-decoder models remain valuable for specific tasks where their architectural properties provide advantages.

As the field continues to evolve, we may see further innovations in architecture design, including hybrid approaches and optimizations to address current limitations in computational efficiency, context length, and reasoning capabilities.

Sources: [readme.md:42-51]()

---

# Page: Prompt Engineering (Chapter 3)

# Prompt Engineering (Chapter 3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a technical overview of the prompt engineering concepts and techniques covered in Chapter 3 of the Foundations of LLMs textbook. It explains how prompt engineering serves as a crucial enhancement technique for large language models, particularly decoder-only architectures like GPT and LLaMA. For information about model architecture fundamentals, see [Large Language Model Architectures (Chapter 2)](#2.2), and for parameter-efficient methods to adapt LLMs, see [Parameter-Efficient Fine-Tuning (Chapter 4)](#2.4).

Sources: [readme.md:52-62]()

## Introduction to Prompt Engineering

Prompt engineering refers to the systematic approach of crafting input prompts to effectively communicate with and elicit desired behaviors from large language models. Unlike traditional programming paradigms that rely on explicit code instructions, prompt engineering leverages natural language to guide LLM behavior without modifying the underlying model parameters.

The technique operates in the natural language space rather than the code or parameter space, making it accessible to users without deep technical expertise while still enabling sophisticated control over model outputs.

### Key Components of Prompt Engineering

```mermaid
flowchart TB
    subgraph "Prompt Engineering Framework"
        A["Prompt Design"] --> B["Model Processing"]
        B --> C["Response Generation"]
        C --> D["Evaluation & Iteration"]
        D --> A
    end

    subgraph "Prompt Components"
        E["Task Instructions"]
        F["Context Information"]
        G["Examples (Few-shot)"]
        H["Output Format Guidelines"]
    end

    E --> A
    F --> A
    G --> A
    H --> A
```

Sources: [readme.md:54]()

## Prompt Engineering Fundamentals (3.1)

Prompt engineering emerged as researchers discovered that the way instructions are formulated significantly impacts LLM performance, even without changing model weights. This technique allows users to leverage the knowledge embedded in pre-trained models for various tasks through carefully designed prompts.

### Evolution of Prompting Techniques

```mermaid
graph LR
    A["Basic Prompting"] --> B["Zero-shot Prompting"]
    A --> C["Few-shot Prompting"]
    B --> D["Chain of Thought"]
    C --> D
    D --> E["Advanced Techniques"]
    E --> F["Self-consistency"]
    E --> G["Tree of Thoughts"]
    E --> H["ReAct"]
```

Sources: [readme.md:54]()

## In-Context Learning (3.2)

In-context learning (ICL) refers to the ability of large language models to learn tasks from examples provided within the prompt, without parameter updates. This capability enables LLMs to adapt to new tasks through demonstration rather than fine-tuning.

### Types of In-Context Learning

```mermaid
flowchart LR
    subgraph "In-Context Learning Approaches"
        A["Zero-shot Learning"] 
        B["One-shot Learning"]
        C["Few-shot Learning"]
    end
    
    D["Input Prompt"] --> A & B & C
    A & B & C --> E["Model Response"]
    
    subgraph "Zero-shot Example"
        F["Task Description"] --> G["Direct Response"]
    end
    
    subgraph "Few-shot Example"
        H["Task Description + Examples"] --> I["Pattern Matching"] --> J["Generated Response"]
    end
```

### Example Structure for Few-shot Learning

```
Task Description: Classify the sentiment of the movie review as positive or negative.

Example 1:
Review: The plot was predictable and the acting was terrible.
Sentiment: Negative

Example 2:
Review: I was captivated from beginning to end, and the performances were outstanding.
Sentiment: Positive

Now classify:
Review: [new review text]
Sentiment:
```

Sources: [readme.md:55]()

## Chain of Thought (3.3)

Chain of Thought (CoT) is a prompting technique that encourages LLMs to generate intermediate reasoning steps before arriving at a final answer. This approach significantly improves performance on complex reasoning tasks by mimicking human problem-solving processes.

### Chain of Thought Mechanism

```mermaid
flowchart TB
    A["Problem Statement"] --> B["CoT Prompt"]
    
    subgraph "Chain of Thought Process"
        B --> C["Step 1: Initial Understanding"]
        C --> D["Step 2: Breaking Down Problem"]
        D --> E["Step 3: Intermediate Calculations"]
        E --> F["Step 4: Synthesizing Solution"]
    end
    
    F --> G["Final Answer"]
    
    H["Standard Prompt"] --> I["Direct Answer"]
```

### CoT Variants

1. **Zero-shot CoT**: Triggered by appending phrases like "Let's think step by step" to a standard prompt
2. **Few-shot CoT**: Provides examples demonstrating step-by-step reasoning
3. **Self-consistency CoT**: Generates multiple reasoning paths and selects the most consistent answer

### Example: Mathematical Reasoning with CoT

```
Question: A train travels 120 miles at an average speed of 60 miles per hour. How long does the journey take?

Standard answer: 2 hours

Chain of Thought answer:
Step 1: I need to find the time for the journey.
Step 2: I know that Time = Distance / Speed
Step 3: Distance = 120 miles, Speed = 60 miles per hour
Step 4: Time = 120 miles / 60 miles per hour = 2 hours
Therefore, the journey takes 2 hours.
```

Sources: [readme.md:56]()

## Prompt Techniques (3.4)

This section covers various advanced prompt engineering strategies that can be used to enhance LLM performance across different tasks.

### Common Prompt Patterns

| Pattern | Description | Example Use Case |
|---------|-------------|-----------------|
| Role Prompting | Assigning a specific role to the LLM | "As an expert physicist, explain..." |
| Task Decomposition | Breaking complex tasks into smaller subtasks | Multi-step reasoning problems |
| Output Structuring | Specifying exact output format | JSON/CSV format requirements |
| System Instructions | Setting the overall behavior mode | Setting tone, style, or constraints |
| Reflection Prompts | Asking the model to evaluate its own outputs | Self-correction for factual accuracy |

### Prompt Optimization Framework

```mermaid
graph TB
    A["Initial Prompt"] --> B["Test Response"]
    B --> C{"Satisfactory?"}
    C -->|"No"| D["Identify Issues"]
    D --> E["Refine Prompt"]
    E --> B
    C -->|"Yes"| F["Final Prompt"]
    
    subgraph "Common Refinements"
        G["Add Constraints"]
        H["Provide Examples"]
        I["Simplify Instructions"]
        J["Specify Format"]
    end
    
    D --> G & H & I & J
    G & H & I & J --> E
```

Sources: [readme.md:57]()

## Applications of Prompt Engineering (3.5)

Prompt engineering enables a wide range of applications across different domains, leveraging LLMs' capabilities without the need for fine-tuning.

### Key Application Areas

```mermaid
mindmap
    root("Prompt Engineering Applications")
        ("Text Generation")
            ("Content Creation")
            ("Summarization")
            ("Translation")
        ("Knowledge Extraction")
            ("Information Retrieval")
            ("Fact Extraction")
            ("Knowledge Mining")
        ("Reasoning Tasks")
            ("Mathematical Problem Solving")
            ("Logical Deduction")
            ("Planning")
        ("Coding Assistance")
            ("Code Generation")
            ("Debugging")
            ("Documentation")
        ("Domain-Specific Tasks")
            ("Legal Analysis")
            ("Medical Diagnostics")
            ("Financial Analysis")
```

### Integration with Other LLM Enhancement Techniques

Prompt engineering can be combined with other techniques covered in the textbook for enhanced performance:

```mermaid
flowchart LR
    A["Large Language Model"] --> B["Prompt Engineering"]
    
    B --> C["Parameter-Efficient Fine-Tuning"]
    B --> D["Model Editing"]
    B --> E["Retrieval-Augmented Generation"]
    
    C & D & E --> F["Enhanced LLM Performance"]
    
    subgraph "Integration Examples"
        G["Prompt + RAG for Knowledge-intensive Tasks"]
        H["Prompt + PEFT for Domain Adaptation"]
        I["Prompt + Model Editing for Targeted Knowledge Updates"]
    end
```

Sources: [readme.md:58-61]()

## Practical Considerations

### Prompt Engineering Best Practices

1. **Clarity and Precision**: Provide clear, unambiguous instructions
2. **Specificity**: Be specific about the desired output format and content
3. **Contextual Information**: Include relevant context for the task
4. **Iterative Refinement**: Test and refine prompts based on model outputs
5. **Task Decomposition**: Break complex tasks into manageable chunks
6. **Example Selection**: Choose representative examples for few-shot learning

### Common Challenges

| Challenge | Description | Mitigation Strategy |
|-----------|-------------|---------------------|
| Prompt Sensitivity | Small wording changes causing large output differences | Systematic prompt testing |
| Token Limitations | Context window constraints | Efficient prompt design, prioritizing critical information |
| Hallucinations | Generation of incorrect information | Explicit fact verification instructions |
| Instruction Following | Inconsistent adherence to complex instructions | Clear, step-by-step instructions |
| Output Formatting | Difficulty maintaining specific output formats | Templates with explicit structure markers |

Sources: [readme.md:54-61]()

## Conclusion

Prompt engineering represents a powerful approach to directing LLM behavior without modifying model parameters. By understanding and applying the techniques covered in Chapter 3 of the Foundations of LLMs textbook, practitioners can effectively leverage LLMs for a wide range of applications.

As the field evolves, prompt engineering continues to develop increasingly sophisticated techniques that expand the capabilities of large language models and make them more accessible to users with diverse technical backgrounds.

Sources: [readme.md:52-62]()

---

# Page: Parameter-Efficient Fine-Tuning (Chapter 4)

# Parameter-Efficient Fine-Tuning (Chapter 4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides an overview of parameter-efficient fine-tuning (PEFT) techniques covered in Chapter 4 of the Foundations of LLMs textbook. Parameter-efficient fine-tuning enables the adaptation of large language models to specific tasks while updating only a small fraction of the model parameters, significantly reducing computational and storage requirements compared to full fine-tuning. For related topics such as prompting techniques, see [Prompt Engineering](#2.3), and for knowledge editing approaches, see [Model Editing](#2.5).

## Introduction to Parameter-Efficient Fine-Tuning

Parameter-efficient fine-tuning refers to a set of techniques that allow for customizing large pre-trained language models for specific downstream tasks while only updating a small subset of parameters or introducing a limited number of new parameters. These methods stand in contrast to full fine-tuning, which updates all parameters of a pre-trained model.

The primary benefits of PEFT techniques include:

- **Resource efficiency**: Requires significantly less computational resources (memory, GPU, training time)
- **Storage efficiency**: Smaller storage footprint as only a fraction of parameters need to be stored
- **Catastrophic forgetting prevention**: Minimizes the risk of losing general knowledge when adapting to specific tasks
- **Task composability**: Enables using different parameter sets for different tasks on the same base model

Parameter-efficient fine-tuning has become increasingly important as language models grow larger, making full fine-tuning impractical for many applications.

```mermaid
flowchart TB
    subgraph "Fine-Tuning Approaches"
        A["Traditional Fine-Tuning<br>(Updates All Parameters)"] --- B["Parameter-Efficient Fine-Tuning<br>(Updates Small Subset)"]
    end

    subgraph "PEFT Methods"
        C["Parameter Addition<br>Methods"]
        D["Parameter Selection<br>Methods"]
        E["Low-Rank Adaptation<br>Methods"]
    end

    B --> C
    B --> D
    B --> E
```

Sources: readme.md:64-73

## Parameter Addition Methods

Parameter addition methods introduce a small number of new trainable parameters while keeping the original pre-trained parameters frozen. These approaches are particularly effective for large language models as they add minimal computational overhead.

### Adapter-Based Methods

Adapter-based methods insert small trainable modules (adapters) between layers of the frozen pre-trained model. Typically, these adapters consist of a down-projection followed by an up-projection with a nonlinearity in between.

```mermaid
flowchart LR
    subgraph "Adapter Architecture"
        A["Input"] --> B["Down-Projection<br>(Trainable)"]
        B --> C["Activation Function<br>(ReLU/GELU)"]
        C --> D["Up-Projection<br>(Trainable)"]
        D --> E["Output"]
        A -- "Skip Connection" --> E
    end
```

### Prompt-Based Methods

Prompt-based methods extend the input sequence with trainable embedding vectors to steer the model toward specific tasks. Unlike discrete text prompts, these parameters are learned during fine-tuning.

#### Prompt Tuning

Continuous prompt vectors are added only to the input layer of the model.

#### Prefix Tuning

Extends prompt tuning by adding trainable prefix vectors to all transformer layers, not just the input.

```mermaid
flowchart TD
    subgraph "Prefix Tuning"
        A["Frozen Pre-trained<br>Parameters"]
        B["Trainable Prefix<br>Parameters"]
        
        B -->|"Added to"| C["Layer 1<br>Key/Value States"]
        B -->|"Added to"| D["Layer 2<br>Key/Value States"]
        B -->|"Added to"| E["Layer N<br>Key/Value States"]
        
        A --- C
        A --- D
        A --- E
    end
```

Sources: readme.md:64-73

## Parameter Selection Methods

Instead of adding new parameters, parameter selection methods identify and update only a subset of the existing model parameters, keeping the rest frozen.

### BitFit

BitFit selectively updates only the bias terms in the model while keeping all other parameters frozen. This approach is extremely parameter-efficient, typically affecting less than 0.1% of the total parameters.

### Sparse Fine-Tuning

Sparse fine-tuning techniques involve identifying and updating only the most important parameters for the specific downstream task, based on various selection criteria such as gradient magnitude or layer importance.

```mermaid
flowchart LR
    subgraph "Parameter Selection Methods"
        A["Pre-trained Model<br>Parameters"] --> B["Parameter<br>Selection Criteria"]
        B --> C["Selected<br>Parameters"]
        B --> D["Frozen<br>Parameters"]
        
        C -->|"Update"| E["Fine-tuned<br>Model"]
        D -->|"Keep Frozen"| E
    end
```

Sources: readme.md:64-73

## Low-Rank Adaptation Methods

Low-rank adaptation methods exploit the fact that updates to model weights often lie in a low-dimensional subspace, allowing for efficient parameterization of these updates.

### LoRA (Low-Rank Adaptation)

LoRA approximates weight updates using low-rank decomposition. For a weight matrix W, instead of directly updating W, LoRA introduces two smaller matrices A and B to compute the update as A×B, where the rank r is much smaller than the original dimensions.

```mermaid
flowchart LR
    subgraph "LoRA Architecture"
        direction TB
        A["Original Input<br>(dim d)"] --> B["Frozen Weight Matrix W<br>(dim d×k)"]
        A --> C["Low-Rank Update Path"]
        
        subgraph "Low-Rank Update Path"
            D["Matrix A<br>(dim d×r, trainable)"] --> E["Matrix B<br>(dim r×k, trainable)"]
        end
        
        B --> F["Original Output<br>(dim k)"]
        E --> G["Low-Rank Update<br>(dim k)"]
        
        F --> H["Combined Output<br>(Original + Update)"]
        G --> H
    end
```

### AdaLoRA

AdaLoRA (Adaptive Low-Rank Adaptation) dynamically allocates parameter budgets across different weight matrices based on their importance, allowing for more efficient use of the parameter budget.

### QLoRA

QLoRA combines quantization with low-rank adaptation, enabling efficient fine-tuning of large language models with limited computational resources by using 4-bit quantization for the frozen weights and low-rank adapters for updates.

Sources: readme.md:64-73

## Implementation and Applications

Parameter-efficient fine-tuning methods have wide-ranging applications in adapting large language models to specific domains and tasks.

### Implementation Considerations

When implementing PEFT techniques, practitioners should consider:

- Trade-offs between performance and parameter efficiency
- Task complexity and required adaptation capacity
- Hardware constraints and inference requirements
- Compatibility with the base model architecture

### Comparative Analysis

The following table compares the main parameter-efficient fine-tuning approaches:

| Method | Trainable Parameters | Location | Complexity | Performance |
|--------|---------------------|----------|------------|-------------|
| Adapter | 0.1-3% | Between layers | Medium | High |
| Prompt Tuning | <0.1% | Input only | Low | Moderate |
| Prefix Tuning | 0.1-1% | All layers | Medium | High |
| BitFit | <0.1% | Bias terms | Low | Moderate |
| LoRA | 0.1-1% | Weight matrices | Low | High |
| QLoRA | 0.1-1% | Weight matrices | Medium | High |

### Application Scenarios

```mermaid
flowchart TD
    A["Large Pre-trained<br>Language Model"] --> B["Parameter-Efficient<br>Fine-Tuning"]
    
    B --> C["Domain Adaptation<br>(Legal, Medical, Financial)"]
    B --> D["Task Specialization<br>(Summarization, Translation, QA)"]
    B --> E["Personalization<br>(User-specific Adaptation)"]
    B --> F["Multi-task Learning<br>(Switching between tasks)"]
    
    subgraph "Deployment Options"
        G["Full Model + PEFT Parameters"]
        H["Base Model with<br>Swappable PEFT Modules"]
    end
    
    F --> G
    F --> H
```

Sources: readme.md:64-73

## Integration with Other Techniques

Parameter-efficient fine-tuning complements other LLM enhancement techniques and can be used in combination with them for improved performance.

```mermaid
flowchart LR
    A["Base LLM"] --> B["Parameter-Efficient<br>Fine-Tuning"]
    
    B --> C["Enhanced LLM"]
    
    D["Prompt Engineering<br>(Chapter 3)"] --> C
    E["Model Editing<br>(Chapter 5)"] --> C
    F["Retrieval-Augmented<br>Generation (Chapter 6)"] --> C
```

In this integrated approach:
- Prompt engineering provides effective input structuring
- PEFT adapts the model to specific domains/tasks
- Model editing corrects specific knowledge or behaviors
- Retrieval augmentation provides external knowledge

Sources: readme.md:64-73

## Summary

Parameter-efficient fine-tuning represents a critical advancement in making large language models more accessible and adaptable. By updating only a small fraction of parameters, these techniques allow for customization of massive models with limited computational resources.

The main categories of PEFT methods include:
- Parameter addition (adapters, prompt tuning, prefix tuning)
- Parameter selection (BitFit, sparse fine-tuning)
- Low-rank adaptation (LoRA, AdaLoRA, QLoRA)

These approaches enable efficient adaptation of LLMs to specific domains and tasks while maintaining the general knowledge encoded in the pre-trained weights, facilitating the practical deployment of these powerful models across diverse applications.

---

# Page: Model Editing (Chapter 5)

# Model Editing (Chapter 5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document details the model editing techniques covered in Chapter 5 of the Foundations of LLMs textbook. Model editing focuses on methods to modify trained Large Language Models (LLMs) to update specific knowledge or behaviors without full retraining. Unlike Parameter-Efficient Fine-Tuning ([PEFT](#2.4)) which adapts models to new tasks, model editing typically targets precise factual corrections or behavioral changes in specific contexts while preserving general capabilities.

## Overview of Model Editing

Model editing allows targeted modifications to LLMs after their initial training. This capability is crucial for:

- Correcting factual errors or outdated information
- Addressing harmful or biased behaviors in specific scenarios
- Incorporating new knowledge without expensive retraining
- Personalizing models for specific use cases

```mermaid
flowchart TD
    A["Pre-trained LLM"] --> B["Identify Knowledge\nor Behavior to Edit"]
    B --> C["Apply Model\nEditing Technique"]
    C --> D["Specific Knowledge\nUpdated"]
    C --> E["General Knowledge\nPreserved"]
    
    subgraph "Model Editing Process"
    B
    C
    end
    
    subgraph "Desired Outcome"
    D
    E
    end
```

Sources: [readme.md:75-84]()

## Key Challenges in Model Editing

Effective model editing must balance several competing objectives:

| Challenge | Description |
|-----------|-------------|
| Specificity | Ensuring edits affect only the targeted knowledge |
| Generalization | Allowing edits to transfer to related contexts |
| Locality | Minimizing changes to model parameters |
| Persistence | Maintaining edits over multiple inference steps |
| Consistency | Preserving logical relationships between facts |

## Model Editing Approaches

Model editing techniques can be categorized into several major approaches:

```mermaid
flowchart LR
    A["Model Editing\nTechniques"] --> B["Memory-Based\nMethods"]
    A --> C["Parameter\nAddition Methods"]
    A --> D["Localization\nEditing Methods"]
    A --> E["Meta-Learning\nMethods"]
    
    B --> B1["External Knowledge\nBases"]
    B --> B2["In-Context Examples"]
    
    C --> C1["T-Patcher"]
    C --> C2["Adapter-based\nEditing"]
    
    D --> D1["ROME"]
    D --> D2["MEMIT"]
    
    E --> E1["Knowledge\nEditor Training"]
```

Sources: [readme.md:76-77]()

### Classic Model Editing Methods

These foundational approaches established early techniques for modifying LLM behavior:

1. **Fine-tuning on Counterfactual Data**: Training models on examples that contradict existing knowledge
2. **Constrained Generation**: Using decoding strategies to prevent specific outputs
3. **External Memory Augmentation**: Storing correct information in retrievable external memory
4. **Knowledge Distillation**: Teaching edited behavior from one model to another

```mermaid
flowchart TD
    A["Input Query"] --> B["LLM"]
    B --> C["Original Response"]
    
    A --> D["Edited LLM"]
    D --> E["Modified Response"]
    
    subgraph "Classic Editing Methods"
        F["Fine-tuning on\nCounterfactuals"]
        G["Constrained\nGeneration"]
        H["External Memory\nAugmentation"]
        I["Knowledge\nDistillation"]
    end
    
    F --> D
    G --> D
    H --> D
    I --> D
```

Sources: [readme.md:77]()

## Parameter Addition Method: T-Patcher

T-Patcher represents a modern approach to model editing through parameter addition. This method adds small task-specific modules to the model architecture without changing the base parameters.

### T-Patcher Architecture

```mermaid
flowchart TD
    A["Input"] --> B["Original LLM\nTransformer Layers"]
    
    B --> C["Layer N-1"]
    C --> D["Layer N"]
    D --> E["Layer N+1"]
    
    F["T-Patcher Module"] --> D
    
    E --> G["Output"]
    
    subgraph "Editing Process"
        H["Identify Layer for\nTarget Knowledge"]
        I["Initialize T-Patcher\nParameters"]
        J["Train T-Patcher\non Edit Examples"]
    end
    
    H --> F
    I --> F
    J --> F
```

### Key Characteristics of T-Patcher

- **Targeted Modification**: Identifies specific layers where factual knowledge is stored
- **Parameter Efficiency**: Adds only a small number of new parameters
- **Preservation**: Maintains overall model performance on unrelated tasks
- **Adaptability**: Can be applied to multiple edits simultaneously

Sources: [readme.md:78]()

## Localization Editing Method: ROME

ROME (Rank-One Model Editing) represents a sophisticated approach to precisely locate and modify the exact model weights that encode specific facts.

### ROME Architecture and Process

```mermaid
flowchart TD
    A["Knowledge to Edit\n(e.g., 'Capital of France')"] --> B["Causal Tracing\nto Identify Layers"]
    B --> C["Locate MLP Layers\nStoring Knowledge"]
    C --> D["Compute Rank-One\nUpdate Matrix"]
    D --> E["Apply Targeted\nWeight Changes"]
    
    F["Input Query"] --> G["Modified LLM"]
    E --> G
    G --> H["Updated Response\n(e.g., 'Paris' → 'Lyon')"]
```

### ROME Technical Components

| Component | Description |
|-----------|-------------|
| Causal Tracing | Technique to identify which model components are responsible for specific facts |
| Knowledge Neurons | Individual neurons that strongly activate for particular factual associations |
| Rank-One Updates | Mathematical approach to make minimal, targeted weight modifications |
| Counterfactual Evaluation | Testing whether edits generalize appropriately to related queries |

Sources: [readme.md:81]()

## Comparison of Editing Approaches

```mermaid
flowchart LR
    A["Editing Approach\nComparison"] --> B["Parameter\nEfficiency"]
    A --> C["Editing\nSpecificity"]
    A --> D["Implementation\nComplexity"]
    A --> E["Generalization\nCapability"]
    
    subgraph "T-Patcher"
        B1["Medium-High"]
        C1["Medium"]
        D1["Medium"]
        E1["Good"]
    end
    
    subgraph "ROME"
        B2["Very High"]
        C2["Very High"]
        D2["High"]
        E2["Moderate"]
    end
    
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
    E --> E1
    E --> E2
```

Sources: [readme.md:78-81]()

## Model Editing Applications

Model editing enables several practical applications for maintaining and improving LLMs:

### Factual Updates

Keeping models current with changing real-world information:
- Updating company leadership information
- Correcting geographic or political changes
- Revising scientific facts based on new discoveries

### Bias and Harm Mitigation

Addressing specific problematic behaviors:
- Removing inappropriate associations
- Correcting gender, racial, or cultural biases
- Eliminating harmful outputs for specific topics

### Personalization

Tailoring models for individual or organizational needs:
- Adding company-specific terminology or facts
- Customizing responses for particular domains
- Creating specialized knowledge for vertical applications

```mermaid
flowchart TD
    A["Model Editing\nApplications"] --> B["Factual\nUpdates"]
    A --> C["Bias\nMitigation"]
    A --> D["Personalization"]
    A --> E["Alignment\nRefinement"]
    
    B --> B1["News Events"]
    B --> B2["Scientific\nDiscoveries"]
    
    C --> C1["Harmful\nAssociations"]
    C --> C2["Fairness\nImprovements"]
    
    D --> D1["Domain\nSpecialization"]
    D --> D2["User\nPreferences"]
    
    E --> E1["Safety\nGuardrails"]
    E --> E2["Ethical\nConsiderations"]
```

Sources: [readme.md:82]()

## Evaluation of Model Editing Techniques

Effective evaluation of model editing requires assessing multiple dimensions:

| Evaluation Dimension | Metrics | Considerations |
|----------------------|---------|----------------|
| Edit Success | Accuracy on edited facts | Does the model correctly output the edited information? |
| Edit Specificity | Performance on related facts | Do edits affect only the targeted knowledge? |
| Generalization | Paraphrase accuracy | Do edits apply when questions are rephrased? |
| Knowledge Preservation | Accuracy on unrelated tasks | Does the model maintain performance on other tasks? |
| Edit Persistence | Multi-turn consistency | Do edits persist over extended interactions? |

## Relationship to Other LLM Enhancement Techniques

Model editing complements other techniques covered in the textbook:

```mermaid
flowchart TD
    A["LLM Enhancement\nTechniques"] --> B["Prompt Engineering\n(Chapter 3)"]
    A --> C["Parameter-Efficient\nFine-Tuning (Chapter 4)"]
    A --> D["Model Editing\n(Chapter 5)"]
    A --> E["Retrieval-Augmented\nGeneration (Chapter 6)"]
    
    B --> B1["Improves Performance\nWithout Model Changes"]
    C --> C1["Adapts Model to\nNew Tasks/Domains"]
    D --> D1["Targeted Knowledge\nModifications"]
    E --> E1["Augments with\nExternal Knowledge"]
    
    subgraph "Comparison"
        F["Scope"] --> F1["Broad Tasks"] --> C
        F["Scope"] --> F2["Specific Facts"] --> D
        
        G["Implementation"] --> G1["Additional Parameters"] --> C
        G["Implementation"] --> G2["Parameter Modification"] --> D
        
        H["Persistence"] --> H1["Permanent Changes"] --> D
        H["Persistence"] --> H2["Ephemeral Changes"] --> B
    end
```

Sources: [readme.md:31-96]()

## Future Directions in Model Editing

As model editing techniques continue to evolve, several promising research directions are emerging:

1. **Multi-Modal Editing**: Extending editing techniques to multi-modal models
2. **Compositional Edits**: Making multiple interdependent edits consistently
3. **Hierarchical Knowledge Editing**: Editing abstract concepts and their relationships
4. **Edit Verification**: Automatically validating the specificity and effectiveness of edits
5. **Collaborative Editing**: Frameworks for multiple users to safely edit shared models

Model editing represents a crucial capability for maintaining and improving LLMs throughout their lifecycle, enabling precise updates without sacrificing overall model performance.

---

# Page: Retrieval-Augmented Generation (Chapter 6)

# Retrieval-Augmented Generation (Chapter 6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a technical overview of Retrieval-Augmented Generation (RAG), as covered in Chapter 6 of the Foundations of LLMs textbook. RAG is an advanced technique that enhances Large Language Model capabilities by incorporating external knowledge retrieval systems. This page explains RAG architecture, components, knowledge retrieval mechanisms, generation enhancement techniques, and practical applications.

For information about enhancing LLMs through parameter modifications, see [Parameter-Efficient Fine-Tuning (Chapter 4)](#2.4) or [Model Editing (Chapter 5)](#2.5).

Sources: [readme.md:85-95]()

## 1. Introduction to Retrieval-Augmented Generation

Retrieval-Augmented Generation (RAG) addresses a fundamental limitation of Large Language Models: they can only output information contained in their parameters, trained at a specific point in time. RAG systems enhance LLM capabilities by retrieving relevant information from external knowledge sources before generating responses, enabling:

- Access to up-to-date information beyond the training cutoff
- Reduced hallucination by grounding responses in factual sources
- Transparent citation of information sources
- Domain-specific knowledge integration without full model retraining

### Core RAG Workflow

```mermaid
flowchart LR
    A["User Query"] --> B["Retriever"]
    B --> C["External Knowledge Source"]
    C --> D["Retrieved Documents"]
    D --> E["Context Augmentation"]
    A --> E
    E --> F["Large Language Model"]
    F --> G["Enhanced Response"]
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
```

Sources: [readme.md:87-88]()

## 2. RAG Architecture Components

RAG systems generally consist of three primary components that work together to enhance LLM responses with external knowledge.

### 2.1 RAG Architecture Overview

```mermaid
flowchart TD
    subgraph "RAG System"
        subgraph "Knowledge Base"
            KB["Documents/Data"]
            VDB["Vector Database"]
        end
        
        subgraph "Retriever"
            QP["Query Processor"]
            IR["Information Retrieval"]
            RM["Relevance Matching"]
        end
        
        subgraph "Generator"
            LLM["Large Language Model"]
            CA["Context Augmentation"]
            PG["Prompt Generation"]
        end
    end
    
    User["User Query"] --> QP
    QP --> IR
    IR --> VDB
    VDB --> RM
    KB --> VDB
    RM --> CA
    User --> PG
    PG --> LLM
    CA --> LLM
    LLM --> Response["Enhanced Response"]
    
    style User stroke-width:1px
    style KB stroke-width:1px
    style VDB stroke-width:1px
    style QP stroke-width:1px
    style IR stroke-width:1px
    style RM stroke-width:1px
    style LLM stroke-width:1px
    style CA stroke-width:1px
    style PG stroke-width:1px
    style Response stroke-width:1px
```

The primary components of a RAG system include:

1. **Knowledge Base**: External information repository
   - Document stores with original content
   - Vector databases for efficient similarity search
   - Metadata to enhance retrieval precision

2. **Retriever**: Identifies and retrieves relevant information
   - Query processing to understand information needs
   - Embedding generation for semantic matching
   - Ranking mechanisms to prioritize most relevant content

3. **Generator**: Produces enhanced responses
   - Context integration with retrieved information
   - Large Language Model for text generation
   - Response formatting and citation management

Sources: [readme.md:88]()

### 2.2 Architectural Variations

RAG systems can be implemented with different architectural approaches:

| Architecture Type | Description | Advantages | Challenges |
|-------------------|-------------|------------|------------|
| **Query-based RAG** | Uses original query to retrieve documents | Simplicity, computational efficiency | May miss context-dependent information |
| **Multi-step RAG** | Performs iterative retrieval based on intermediate generation | Better handling of complex queries | Higher computational cost |
| **Adaptive RAG** | Dynamically decides whether to retrieve information | Resource efficiency, reduced noise | More complex decision logic |
| **Multi-vector RAG** | Splits documents into chunks with multiple vectors | More precise retrieval | Storage and indexing complexity |
| **Reranking RAG** | Two-stage retrieval with initial broad search followed by reranking | Better precision | Additional computational overhead |

Sources: [readme.md:88]()

## 3. Knowledge Retrieval

The retrieval component is responsible for finding relevant information from external sources. This section details various retrieval methods and their implementations.

### 3.1 Retrieval Process

```mermaid
flowchart LR
    A["User Query"] --> B["Query Embedding"]
    B --> C["Similarity Search"]
    D["Document Corpus"] --> E["Document Embeddings"]
    E --> C
    C --> F["Top-k Results"]
    F --> G["Reranking"]
    G --> H["Retrieved Context"]
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
    style H stroke-width:1px
```

Sources: [readme.md:89]()

### 3.2 Embedding and Indexing Techniques

Effective RAG systems rely on high-quality embeddings and efficient indexing:

| Technique | Description | Common Implementation |
|-----------|-------------|------------------------|
| **Dense Retrieval** | Uses neural embeddings to capture semantic meaning | Sentence-BERT, DPR, SBERT |
| **Sparse Retrieval** | Uses traditional keyword-based methods | BM25, TF-IDF |
| **Hybrid Retrieval** | Combines dense and sparse methods | ColBERT, SPLADE |
| **Cross-encoders** | Direct comparison of query-document pairs | Cross-encoder BERT models |
| **Approximate Nearest Neighbors** | Efficient similarity search | HNSW, FAISS, Annoy |

### 3.3 Knowledge Source Preprocessing

Optimal retrieval requires careful preparation of knowledge sources:

1. **Document Chunking**: Strategic approaches to break documents into retrievable units
   - Fixed-size chunking (token or character count)
   - Semantic chunking (by paragraph, section, or semantic unit)
   - Overlapping chunks to maintain context across boundaries

2. **Metadata Enhancement**: Additional information to improve retrieval
   - Document source and creation date
   - Topic classification and categories
   - Authority or reliability scores

3. **Indexing Optimization**: Methods to improve search efficiency
   - Hierarchical indexes
   - Clustering related content
   - Compression techniques

Sources: [readme.md:89]()

## 4. Generation Enhancement

This section covers how retrieved information is integrated with LLMs to produce enhanced responses.

### 4.1 Context Integration Methods

```mermaid
flowchart LR
    A["User Query"] --> B["Augmented Prompt"]
    C["Retrieved Documents"] --> D["Context Processing"]
    D --> B
    B --> E["LLM"]
    E --> F["Response Generation"]
    F --> G["Post-processing"]
    G --> H["Final Response"]
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
    style H stroke-width:1px
```

Different methods for integrating retrieved context with the generation process:

| Method | Description | Benefits | Considerations |
|--------|-------------|----------|---------------|
| **Concatenation** | Direct addition of retrieved text to prompt | Simplicity | Context length limitations |
| **Summarization** | Condensing retrieved information | Handles more information | May lose details |
| **Structured Formatting** | Organizing retrieval results in specific formats | Better LLM utilization | Requires prompt engineering |
| **Multi-step Integration** | Progressive incorporation of information | Handles complex questions | Higher latency |
| **Cross-attention Fusion** | Architectural modifications to LLM for better integration | More effective information use | Requires model modification |

Sources: [readme.md:92]()

### 4.2 Prompt Engineering for RAG

Effective prompting is critical for RAG systems to properly utilize retrieved information:

1. **Instructional Components**
   - Clear directives on how to use retrieved information
   - Guidance on citation formats
   - Instructions for handling contradictory information

2. **Context Window Management**
   - Prioritizing most relevant information
   - Handling context overflow
   - Strategic truncation techniques

3. **Source Attribution Methods**
   - In-line citation formats
   - Reference list generation
   - Confidence signaling

Sources: [readme.md:92-93]()

## 5. Practical Applications and Implementation

RAG systems have been successfully applied across numerous domains and use cases.

### 5.1 Common RAG Applications

| Application Area | Benefits | Example Use Cases |
|------------------|----------|-------------------|
| **Question Answering** | Factual accuracy, up-to-date information | Customer support, educational tools |
| **Document Summarization** | Grounded in source material | Legal document analysis, research paper summaries |
| **Content Generation** | Factually accurate content creation | Technical writing, documentation |
| **Search Enhancement** | More relevant, detailed results | Enterprise search, research tools |
| **Domain Adaptation** | Specialized knowledge without retraining | Medical, legal, financial applications |

### 5.2 RAG System Architecture in Production

```mermaid
flowchart TD
    subgraph "Frontend"
        UI["User Interface"]
    end
    
    subgraph "API Layer"
        API["API Gateway"]
        QP["Query Processor"]
    end
    
    subgraph "Retrieval System"
        EM["Embedding Model"]
        VS["Vector Store"]
        RR["Result Ranker"]
    end
    
    subgraph "Knowledge Management"
        DC["Document Crawler"]
        DP["Document Processor"]
        KC["Knowledge Curator"]
    end
    
    subgraph "Generation System"
        PM["Prompt Manager"]
        LLM["Large Language Model"]
        RP["Response Processor"]
    end
    
    subgraph "Monitoring & Feedback"
        TL["Telemetry Logger"]
        FB["Feedback Collector"]
        PA["Performance Analyzer"]
    end
    
    UI --> API
    API --> QP
    QP --> EM
    EM --> VS
    VS --> RR
    RR --> PM
    
    DC --> DP
    DP --> KC
    KC --> VS
    
    PM --> LLM
    QP --> PM
    LLM --> RP
    RP --> UI
    
    UI --> FB
    FB --> PA
    API --> TL
    TL --> PA
    PA --> KC
    
    style UI stroke-width:1px
    style API stroke-width:1px
    style QP stroke-width:1px
    style EM stroke-width:1px
    style VS stroke-width:1px
    style RR stroke-width:1px
    style DC stroke-width:1px
    style DP stroke-width:1px
    style KC stroke-width:1px
    style PM stroke-width:1px
    style LLM stroke-width:1px
    style RP stroke-width:1px
    style TL stroke-width:1px
    style FB stroke-width:1px
    style PA stroke-width:1px
```

Sources: [readme.md:94]()

### 5.3 Implementation Considerations

Several important factors affect RAG system performance:

1. **Latency and Performance**
   - Vector database optimization
   - Embedding model selection (speed vs. quality)
   - Caching strategies

2. **Quality and Evaluation**
   - Relevance assessment
   - Factual accuracy verification
   - A/B testing methodologies

3. **Scalability**
   - Handling growing knowledge bases
   - Load distribution
   - Incremental updates

4. **Privacy and Security**
   - Handling sensitive information
   - Access control for knowledge sources
   - User data protection

Sources: [readme.md:94]()

## 6. Evaluation and Metrics

Measuring RAG system effectiveness requires comprehensive evaluation approaches:

| Metric Category | Specific Metrics | What They Measure |
|-----------------|------------------|-------------------|
| **Retrieval Quality** | Precision, Recall, NDCG | Accuracy and relevance of retrieved documents |
| **Generation Quality** | ROUGE, BLEU, BERTScore | Text quality compared to reference answers |
| **Factual Accuracy** | Hallucination rate, Factual consistency | Correctness of generated information |
| **End-to-end Performance** | Task completion rate, User satisfaction | Overall system effectiveness |
| **Operational Metrics** | Latency, Throughput, Cost | System efficiency and resource usage |

Sources: [readme.md:94-95]()

## Summary

Retrieval-Augmented Generation represents a significant advancement in LLM capabilities by addressing the inherent limitations of parametric knowledge. By integrating external knowledge sources with generative language models, RAG systems provide more accurate, up-to-date, and transparent responses across a wide range of applications.

The key components—knowledge base, retriever, and generator—work together in various architectural configurations to achieve this enhancement. Ongoing research continues to improve each component, with particular focus on retrieval accuracy, efficient context integration, and evaluation methodologies.

Sources: [readme.md:85-95]()

---

# Page: Learning Pathways

# Learning Pathways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



This document outlines the recommended learning progression for studying Large Language Models (LLMs) using the Foundations of LLMs textbook. It describes the logical dependencies between topics, suggests optimal learning sequences, and provides guidance for readers with different backgrounds and learning objectives. For information about specific chapter content, see [Textbook Structure and Content](#2), and for accessing the materials, see [Resource Access Guide](#4).

## Introduction to Learning Progression

The Foundations of LLMs textbook is organized with a carefully designed learning progression that allows readers to build knowledge systematically. Understanding this progression helps readers navigate the material efficiently and comprehensively.

Sources: [readme.md:15-23]()

## Prerequisites and Background Knowledge

Before diving into the textbook, readers should have the following foundational knowledge:

| Area | Recommended Background |
|------|------------------------|
| Programming | Basic Python knowledge |
| Machine Learning | Fundamentals of neural networks |
| Natural Language Processing | Basic concepts in text processing |
| Mathematics | Linear algebra, probability, and statistics |

For readers lacking background in any area, Chapter 1 provides essential foundations in language modeling that can serve as an entry point.

## Core Learning Path

The following diagram illustrates the primary recommended learning path through the textbook:

```mermaid
flowchart TD
    A["Chapter 1: Language Model Basics"] --> B["Chapter 2: Large Language Model Architecture"]
    B --> C["Chapter 3: Prompt Engineering"]
    C --> D["Chapter 4: Parameter-Efficient Fine-Tuning"]
    D --> E["Chapter 5: Model Editing"]
    E --> F["Chapter 6: Retrieval-Augmented Generation"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

Sources: [readme.md:21-95]()

This sequential approach ensures that readers understand foundational concepts before moving on to more advanced topics. The textbook is designed to build upon previous knowledge in each chapter.

## Topic Dependencies and Relationships

The following diagram shows a more detailed view of the dependencies between specific topics across chapters:

```mermaid
graph TD
    subgraph "Ch1_LM_Basics" ["Chapter 1: Language Model Basics"]
        StatLM["1.1 Statistical Language Models"]
        RNNLM["1.2 RNN-based Language Models"]
        TransLM["1.3 Transformer-based Models"]
        Sampling["1.4 Sampling Methods"]
        Evaluation["1.5 Model Evaluation"]
        
        StatLM --> RNNLM
        RNNLM --> TransLM
        TransLM --> Sampling
        TransLM --> Evaluation
    end
    
    subgraph "Ch2_LLM_Architecture" ["Chapter 2: LLM Architecture"]
        BigData["2.1 Big Data + Big Models → New Intelligence"]
        Overview["2.2 LLM Architecture Overview"]
        Encoder["2.3 Encoder-only Architecture"]
        EncDec["2.4 Encoder-Decoder Architecture"]
        Decoder["2.5 Decoder-only Architecture"]
        NonTrans["2.6 Non-Transformer Architecture"]
        
        BigData --> Overview
        Overview --> Encoder
        Overview --> EncDec
        Overview --> Decoder
        Overview --> NonTrans
    end
    
    subgraph "Ch3_Prompt" ["Chapter 3: Prompt Engineering"]
        PromptIntro["3.1 Prompt Engineering Introduction"]
        ICL["3.2 In-Context Learning"]
        CoT["3.3 Chain-of-Thought"]
        PromptTech["3.4 Prompt Techniques"]
        PromptApp["3.5 Applications"]
    end
    
    subgraph "Ch4_PEFT" ["Chapter 4: Parameter-Efficient Fine-Tuning"]
        PEFTIntro["4.1 PEFT Introduction"]
        AddParam["4.2 Parameter Addition Methods"]
        ParamSelect["4.3 Parameter Selection Methods"]
        LowRank["4.4 Low-Rank Adaptation Methods"]
        PEFTApp["4.5 Practice and Applications"]
    end
    
    subgraph "Ch5_Editing" ["Chapter 5: Model Editing"]
        EditIntro["5.1 Model Editing Introduction"]
        ClassicEdit["5.2 Classic Editing Methods"]
        TPatcher["5.3 T-Patcher"]
        ROME["5.4 ROME"]
        EditApp["5.5 Editing Applications"]
    end
    
    subgraph "Ch6_RAG" ["Chapter 6: Retrieval-Augmented Generation"]
        RAGIntro["6.1 RAG Introduction"]
        RAGArch["6.2 RAG Architecture"]
        Knowledge["6.3 Knowledge Retrieval"]
        Generation["6.4 Generation Enhancement"]
        RAGApp["6.5 Practice and Applications"]
    end
    
    TransLM --> BigData
    Ch1_LM_Basics --> Ch2_LLM_Architecture
    Ch2_LLM_Architecture --> Ch3_Prompt
    Ch2_LLM_Architecture --> Ch4_PEFT
    Ch2_LLM_Architecture --> Ch5_Editing
    Ch2_LLM_Architecture --> Ch6_RAG
    
    Ch3_Prompt -.-> Ch4_PEFT
    Ch4_PEFT -.-> Ch5_Editing
    Ch5_Editing -.-> Ch6_RAG
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

Sources: [readme.md:21-95]()

In this diagram:
- Solid lines represent strong dependencies (prerequisites)
- Dashed lines indicate related concepts that build on each other but can be studied somewhat independently

## Alternative Learning Paths

Depending on your background and goals, several alternative paths through the material are possible:

### For NLP Practitioners with Prior Experience

```mermaid
flowchart LR
    A["Chapter 2: LLM Architecture"] --> B["Chapter 3: Prompt Engineering"]
    A --> C["Chapter 4: PEFT"]
    A --> D["Chapter 5: Model Editing"]
    A --> E["Chapter 6: RAG"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

NLP practitioners with experience in traditional language models can start with Chapter 2 and then selectively focus on enhancement techniques based on their specific interests.

### For Application Developers

```mermaid
flowchart TD
    A["Chapter 1: Language Model Basics (Overview)"]
    A --> B["Chapter 2: LLM Architecture (Overview)"]
    B --> C["Chapter 3: Prompt Engineering (Full)"]
    C --> D["Chapter 6: RAG (Full)"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

Application developers may focus on practical techniques for leveraging existing LLMs rather than the theoretical details of model architecture and training.

### For Researchers

```mermaid
flowchart TD
    A["Chapter 1: Language Model Basics (Full)"]
    A --> B["Chapter 2: LLM Architecture (Full)"]
    B --> C["Chapter 4: PEFT (Full)"]
    C --> D["Chapter 5: Model Editing (Full)"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

Researchers interested in advancing LLM capabilities may want to focus on the more technical chapters that explain model architectures and modification techniques.

Sources: [readme.md:21-95]()

## Learning Pathway by Background

The following table provides recommended starting points and learning sequences based on your background:

| Background | Recommended Starting Point | Suggested Pathway |
|------------|----------------------------|-------------------|
| General CS/Engineering | Chapter 1: Language Model Basics | Sequential (1→2→3→4→5→6) |
| Machine Learning | Chapter 1: Language Model Basics (skim) | 1 (skim)→2→3→4→5→6 |
| NLP Specialist | Chapter 2: LLM Architecture | 2→3→4→5→6 |
| Application Developer | Chapter 3: Prompt Engineering | 3→6→4→5 |
| Industry Practitioner | Chapter 3: Prompt Engineering | 3→6→2 (skim)→4→5 |

## Learning Tracks by Goal

Different learning goals may require different focus areas within the textbook:

```mermaid
graph TD
    subgraph "Learning_Goals" ["Learning Tracks by Goal"]
        A["Understanding LLMs"] --> FocusA["Focus: Chapters 1-2 (Full)"]
        B["Using Existing LLMs"] --> FocusB["Focus: Chapters 3, 6 (Full)<br>Chapters 1, 2 (Overview)"]
        C["Customizing LLMs"] --> FocusC["Focus: Chapters 4-5 (Full)<br>Chapters 1-3 (Solid Understanding)"]
        D["Researching LLMs"] --> FocusD["Focus: All Chapters (Full)<br>Additional Research Papers"]
    end
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

Sources: [readme.md:15-95]()

## Topic Interrelations

The following diagram illustrates how concepts from different chapters relate to and build upon each other:

```mermaid
graph TD
    LM["Language Models (Ch.1)"] --> LLM["Large Language Models (Ch.2)"]
    
    LLM --> PE["Prompt Engineering (Ch.3)"]
    LLM --> PEFT["Parameter-Efficient Fine-Tuning (Ch.4)"]
    LLM --> ME["Model Editing (Ch.5)"]
    LLM --> RAG["Retrieval-Augmented Generation (Ch.6)"]
    
    PE -.-> |"Enhances"| RAG
    PEFT -.-> |"Enables"| ME
    ME -.-> |"Complements"| RAG
    
    subgraph "Knowledge_Updates"
        ME
        RAG
    end
    
    subgraph "Model_Adaptation"
        PE
        PEFT
    end
    
    classDef default fill:white,stroke:#333,stroke-width:1px
```

This diagram shows how techniques like Prompt Engineering and PEFT focus on adapting models to new tasks, while Model Editing and RAG address knowledge updates and enhancement.

Sources: [readme.md:21-95]()

## Practical Learning Timeline

For those planning their learning journey, here's a suggested timeline:

| Week | Focus Area | Chapters | Recommended Approach |
|------|------------|----------|---------------------|
| 1-2 | Foundations | 1-2 | Read thoroughly, understand core concepts |
| 3-4 | Prompt Engineering | 3 | Study examples, practice writing prompts |
| 5-6 | Parameter-Efficient Fine-Tuning | 4 | Focus on conceptual understanding first |
| 7-8 | Model Editing | 5 | Understand the basic techniques |
| 9-10 | Retrieval-Augmented Generation | 6 | Study architecture and implementation details |

## Supplementary Learning Resources

Each chapter includes references to relevant research papers that can provide deeper insights into specific topics. For a comprehensive list of papers for each topic, see [Research Paper Collections](#4.1).

Sources: [readme.md:19]()

## Conclusion

The Foundations of LLMs textbook offers a comprehensive learning journey from basic language models to advanced LLM techniques. By following the recommended learning pathways outlined in this document, readers can efficiently navigate the material according to their background, interests, and goals. The modular structure of the textbook allows for both sequential learning and focused study of specific topics, making it accessible to a wide range of readers.

---

# Page: Resource Access Guide

# Resource Access Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Foundations_of_LLMs(English_version)/Foundation_of_LLMs.pdf](Foundations_of_LLMs(English_version)/Foundation_of_LLMs.pdf)
- [Foundations_of_LLMs(English_version)/readme.md](Foundations_of_LLMs(English_version)/readme.md)
- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



This guide provides comprehensive information on how to access all materials in the Foundations of LLMs repository, including the Chinese textbook, English translation, individual chapter PDFs, and associated research papers. For information about textbook content and structure, see [Textbook Structure and Content](#2).

## Repository Overview

The Foundations of LLMs repository contains educational materials focused on Large Language Models (LLMs). The repository is primarily centered around a Chinese textbook titled "大模型基础" (Foundations of LLMs), with an English translation, individual chapter PDFs, and curated research paper collections.

### Repository Structure

```mermaid
graph TD
    A["Repository Root"] --> B["Complete PDF:<br/>大模型基础 完整版.pdf"]
    A --> C["Chapter PDFs Directory:<br/>《大模型基础》分章节内容/"]
    A --> D["Research Papers:<br/>大模型经典论文列表/"]
    A --> E["English Version:<br/>Foundations_of_LLMs/"]
    
    C --> C1["Ch 1: 语言模型基础.pdf"]
    C --> C2["Ch 2: 大语言模型架构.pdf"]
    C --> C3["Ch 3: Prompt 工程.pdf"]
    C --> C4["Ch 4: 参数高效微调.pdf"]
    C --> C5["Ch 5: 模型编辑.pdf"]
    C --> C6["Ch 6: 检索增强生成.pdf"]
```

Sources: [readme.md:19-19]()

## Accessing the Complete Textbook

The complete textbook is available as a single PDF file in the repository root. This is the primary resource for studying all aspects of Large Language Models covered in the course.

**Path to Complete PDF:** `《大模型基础》教材/大模型基础 完整版.pdf`

This PDF contains all six chapters in one document, providing a comprehensive view of the entire curriculum.

Sources: [readme.md:19-19]()

## Accessing Individual Chapters

For more focused study, each chapter is available as an individual PDF file in the chapter directory. This allows readers to access specific topics without navigating through the entire textbook.

### Chapter Files Directory Structure

```mermaid
graph LR
    A["《大模型基础》分章节内容/"] --> B["第1章 语言模型基础.pdf"]
    A --> C["第2章 大语言模型架构.pdf"]
    A --> D["第3章 Prompt 工程.pdf"]
    A --> E["第4章 参数高效微调.pdf"]
    A --> F["第5章 模型编辑.pdf"]
    A --> G["第6章 检索增强生成.pdf"]
```

Sources: [readme.md:19-19]()

### Chapter Topics and File Paths

| Chapter | File Name | Primary Topics |
|---------|-----------|----------------|
| Chapter 1 | 第1章 语言模型基础.pdf | Statistical language models, RNN-based models, Transformer-based models, Sampling methods, Evaluation |
| Chapter 2 | 第2章 大语言模型架构.pdf | LLM architecture overview, Encoder-only architectures, Encoder-Decoder architectures, Decoder-only architectures, Non-Transformer architectures |
| Chapter 3 | 第3章 Prompt 工程.pdf | Prompt engineering introduction, Few-shot learning, Chain-of-Thought, Prompt techniques, Applications |
| Chapter 4 | 第4章 参数高效微调.pdf | Parameter-efficient fine-tuning introduction, Parameter addition methods, Parameter selection methods, Low-rank adaptation methods, Practical applications |
| Chapter 5 | 第5章 模型编辑.pdf | Model editing introduction, Classic methods, Parameter addition methods (T-Patcher), Localization editing methods (ROME), Applications |
| Chapter 6 | 第6章 检索增强生成.pdf | RAG introduction, RAG architecture, Knowledge retrieval, Generation enhancement, Practical applications |

Sources: [readme.md:21-96]()

## Accessing Research Papers

The repository includes collections of classic and important research papers related to each chapter. These papers provide deeper insights into the theoretical foundations and cutting-edge developments in LLM technology.

### Research Papers Directory

**Path to Research Papers:** `大模型经典论文列表/`

Within this directory, papers are organized by chapter topics, allowing readers to explore the academic literature related to specific aspects of LLMs.

```mermaid
graph TD
    A["大模型经典论文列表/"] --> B["Language Model<br/>Basics Papers"]
    A --> C["LLM Architecture<br/>Papers"]
    A --> D["Prompt Engineering<br/>Papers"]
    A --> E["Parameter-Efficient<br/>Fine-Tuning Papers"]
    A --> F["Model Editing<br/>Papers"]
    A --> G["Retrieval-Augmented<br/>Generation Papers"]
    
    B --> B1["Statistical LM Papers"]
    B --> B2["Neural LM Papers"]
    B --> B3["Transformer Papers"]
    
    C --> C1["Encoder-only Papers"]
    C --> C2["Encoder-Decoder Papers"]
    C --> C3["Decoder-only Papers"]
    
    D --> D1["Few-shot Learning Papers"]
    D --> D2["Chain-of-Thought Papers"]
    D --> D3["Prompt Techniques Papers"]
```

Sources: [readme.md:19-19]()

## Accessing the English Version

An English translation of the textbook is available for non-Chinese speakers. This version is currently a draft translated using GPT, with refinements planned for future releases.

**Path to English Version:** `Foundations_of_LLMs(English_version)/Foundation_of_LLMs.pdf`

> Note: According to the repository information, the English version is a machine translation that will be refined in future updates.

### English Version Status

```mermaid
graph LR
    A["Foundations_of_LLMs(English_version)/"] --> B["Foundation_of_LLMs.pdf<br/>(GPT-translated draft)"]
    A --> C["readme.md<br/>(Version information)"]
    
    B --> D["Will be refined<br/>in future updates"]
```

Sources: [Foundations_of_LLMs(English_version)/readme.md:1-1]()

## Resource Relationships

The following diagram illustrates how different resources in the repository relate to each other, showing the connections between chapters and their associated materials.

```mermaid
graph TD
    A["Repository Root"] --> B["Chinese Textbook"]
    A --> C["English Translation"]
    A --> D["Research Papers"]
    
    B --> CH1["Chapter 1:<br/>Language Model Basics"]
    B --> CH2["Chapter 2:<br/>LLM Architecture"]
    B --> CH3["Chapter 3:<br/>Prompt Engineering"]
    B --> CH4["Chapter 4:<br/>Parameter-Efficient Fine-Tuning"]
    B --> CH5["Chapter 5:<br/>Model Editing"]
    B --> CH6["Chapter 6:<br/>Retrieval-Augmented Generation"]
    
    CH1 --> P1["Language Model<br/>Basics Papers"]
    CH2 --> P2["LLM Architecture<br/>Papers"]
    CH3 --> P3["Prompt Engineering<br/>Papers"]
    CH4 --> P4["Parameter-Efficient<br/>Fine-Tuning Papers"]
    CH5 --> P5["Model Editing<br/>Papers"]
    CH6 --> P6["RAG Papers"]
    
    C -.-> CH1
    C -.-> CH2
    C -.-> CH3
    C -.-> CH4
    C -.-> CH5
    C -.-> CH6
```

Sources: [readme.md:15-19]()

## Community Access and Support

For questions or issues related to accessing materials in the repository, users can reach out through the following channels:

1. GitHub Issues: Create an issue in the repository to report problems or request clarification
2. Email Contact: Send inquiries to xuwenyi@zju.edu.cn
3. WeChat: A QR code is available in the repository for WeChat communication

The repository maintainers welcome feedback and suggestions to improve resource accessibility.

Sources: [readme.md:102-116](), [figure/wechat_QR_code.jpg:1-508]()

## Material Update Schedule

The repository follows a monthly update schedule to ensure content remains current with the latest developments in LLM technology. Users should periodically check for new versions of materials, especially in the research papers directory where updates are most frequent.

Sources: [readme.md:15-17]()

---

# Page: Research Paper Collections

# Research Paper Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figure/wechat_QR_code.jpg](figure/wechat_QR_code.jpg)
- [readme.md](readme.md)

</details>



This document provides a comprehensive overview of the research paper collections available in the Foundations of LLMs repository. These curated lists serve as valuable supplementary materials to the textbook chapters, allowing readers to explore original research papers that form the foundation of each topic and track the latest developments in the field.

For information about accessing the complete textbook materials, see [Resource Access Guide](#4).

## Purpose and Organization

The research paper collections in this repository are specifically designed to:

1. Provide readers with original source materials referenced in the textbook
2. Enable deeper exploration of specific topics of interest 
3. Track the latest developments in LLM research
4. Serve as a roadmap for readers to follow the evolution of key concepts

The paper collections are organized by chapter, directly corresponding to the structure of the main textbook.

```mermaid
flowchart TD
    A["Research Paper Collections<br/>(大模型经典论文列表)"] --> B["Chapter 1 Papers:<br/>Language Model Basics"]
    A --> C["Chapter 2 Papers:<br/>LLM Architectures"]
    A --> D["Chapter 3 Papers:<br/>Prompt Engineering"]
    A --> E["Chapter 4 Papers:<br/>Parameter-Efficient Fine-Tuning"]
    A --> F["Chapter 5 Papers:<br/>Model Editing"]
    A --> G["Chapter 6 Papers:<br/>Retrieval-Augmented Generation"]
    
    B --> B1["Statistical LMs"]
    B --> B2["RNN-based LMs"]
    B --> B3["Transformer-based LMs"]
    B --> B4["Sampling Methods"]
    B --> B5["Evaluation Methods"]
    
    C --> C1["Encoder-only Models"]
    C --> C2["Encoder-Decoder Models"]
    C --> C3["Decoder-only Models"]
    C --> C4["Non-Transformer Architectures"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [readme.md:15-19](), [readme.md:21-96]()

## Accessing the Paper Collections

The research paper collections are available in the repository under the "大模型经典论文列表" (LLM Classic Paper List) directory. These collections are maintained separately from the textbook PDFs to facilitate ongoing updates.

```mermaid
flowchart TD
    A["Repository Root"] --> B["Complete PDF:<br/>大模型基础 完整版.pdf"]
    A --> C["Chapter PDFs Directory:<br/>《大模型基础》分章节内容/"]
    A --> D["Research Papers:<br/>大模型经典论文列表/"]
    
    D --> D1["Chapter 1 Papers"]
    D --> D2["Chapter 2 Papers"]
    D --> D3["Chapter 3 Papers"]
    D --> D4["Chapter 4 Papers"]
    D --> D5["Chapter 5 Papers"]
    D --> D6["Chapter 6 Papers"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [readme.md:19]()

## Chapter-Specific Paper Collections

The paper collections are aligned with the textbook chapters and follow the same thematic organization. Below is an overview of the content focus for each chapter's paper collection:

### Chapter 1: Language Model Basics

Papers in this collection cover foundational language modeling approaches, including:
- Statistical language models
- RNN-based language models
- Transformer-based language models
- Language model sampling techniques
- Evaluation methodologies for language models

These papers trace the evolution of language modeling from traditional n-gram models to neural approaches, providing essential background for understanding modern LLMs.

### Chapter 2: Large Language Model Architectures

This collection includes research on the architectural evolution of large language models:
- Encoder-only architectures (e.g., BERT family)
- Encoder-Decoder architectures (e.g., T5 family)
- Decoder-only architectures (e.g., GPT and LLaMA families)
- Non-Transformer architectural approaches

These papers document the structural innovations that have enabled the scaling of language models to billions of parameters and beyond.

### Chapter 3: Prompt Engineering

Papers in this collection focus on techniques for effectively instructing and steering LLMs:
- Prompt engineering fundamentals
- Few-shot and zero-shot learning
- Chain-of-thought reasoning
- Advanced prompting techniques
- Application-specific prompt strategies

This collection highlights the critical role of effective prompt design in unlocking LLM capabilities.

### Chapter 4: Parameter-Efficient Fine-Tuning

This collection covers approaches for adapting LLMs with minimal computational resources:
- Parameter addition methods (adapters, prefixes, prompts)
- Parameter selection methods (BitFit, LoRA)
- Low-rank adaptation techniques
- Practical applications and implementation strategies

These papers demonstrate how to customize large models efficiently without full fine-tuning.

### Chapter 5: Model Editing

Papers in this collection address targeted knowledge modification in pre-trained models:
- Classic model editing approaches
- T-Patcher and parameter addition methods
- ROME and localization-based editing techniques
- Applications for factual correction and knowledge updating

This collection explores how to precisely update specific knowledge in LLMs without retraining.

### Chapter 6: Retrieval-Augmented Generation

This collection focuses on enhancing LLMs with external knowledge sources:
- Retrieval-augmented generation architectures
- Knowledge retrieval methodologies
- Generation enhancement techniques
- Implementation considerations and applications

These papers demonstrate how to expand LLM capabilities through integration with external information systems.

## Update Frequency

As stated in the repository readme, the research paper collections are actively maintained with **monthly updates** to track the latest developments in LLM research. This ensures that readers have access to both foundational works and cutting-edge advances.

| Collection Type | Update Frequency | Purpose |
|-----------------|------------------|---------|
| Core Papers | Initial release | Foundational works that defined each field |
| Recent Advances | Monthly | Latest research developments and breakthroughs |

Sources: [readme.md:15]()

## Relationship to Textbook Chapters

The paper collections are designed to complement the textbook content, providing deeper technical details and research context for concepts introduced in each chapter.

```mermaid
flowchart LR
    subgraph "Textbook Chapter"
        A1["Concept Introduction"]
        A2["Technical Explanation"]
        A3["Examples & Applications"]
        A1 --> A2 --> A3
    end
    
    subgraph "Research Paper Collection"
        B1["Foundational Papers"]
        B2["Technical Development Papers"]
        B3["State-of-the-Art Papers"]
        B4["Application Papers"]
        B1 --> B2 --> B3 --> B4
    end
    
    A1 -.-> B1
    A2 -.-> B2
    A2 -.-> B3
    A3 -.-> B4
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [readme.md:15-19]()

## Using the Research Paper Collections

The paper collections are valuable resources for several different usage scenarios:

1. **Supplementary Reading**: Deepen understanding of topics introduced in the textbook
2. **Research Starting Points**: Begin exploration of specific LLM sub-fields
3. **Implementation References**: Find technical details for implementing described techniques
4. **Literature Reviews**: Trace the development of key concepts and methodologies
5. **Staying Current**: Track the latest advances in rapidly evolving LLM research

Readers are encouraged to use these collections as a guided pathway through the extensive research literature, focusing on papers most relevant to their specific interests and learning goals.

## Contribution to Paper Collections

The repository welcomes contributions to the paper collections through issues and pull requests. Readers who identify important papers that should be included can suggest additions, helping to maintain the comprehensiveness and currency of these resources.

Sources: [readme.md:105-107]()

---

# Page: English Version of the Textbook

# English Version of the Textbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Foundations_of_LLMs(English_version)/Foundation_of_LLMs.pdf](Foundations_of_LLMs(English_version)/Foundation_of_LLMs.pdf)
- [Foundations_of_LLMs(English_version)/readme.md](Foundations_of_LLMs(English_version)/readme.md)

</details>



## Purpose and Scope
The English version of "Foundations of LLMs" is a translation of the original Chinese textbook "大模型基础" (Foundations of LLMs). It makes the comprehensive educational materials about Large Language Models accessible to English-speaking audiences. This document provides information about the status, accessibility, and content of the English translation.

For information about the complete textbook content and structure, see [Textbook Structure and Content](#2).

## Current Status and Translation Method

The English version of the textbook is currently in draft status. As documented in the repository's readme file, the translation has been automatically generated from the Chinese version using GPT language models. This machine translation approach has enabled relatively quick availability of the content in English, though with expected limitations in linguistic refinement.

```mermaid
flowchart LR
    A["Chinese Original<br>(大模型基础)"] -->|"GPT Translation"| B["Current English Draft<br>(Foundations of LLMs)"]
    B -->|"Planned Manual<br>Refinement"| C["Future Refined<br>English Version"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333,stroke-dasharray: 5 5
```

Title: Translation Status and Development Roadmap

Sources: [Foundations_of_LLMs(English_version)/readme.md:1]()

## Repository Location and Access

The English version is stored in the 'Foundations_of_LLMs(English_version)' directory within the repository. Users can access this translation by navigating to this directory, where they will find the readme.md file with status information and likely PDF files containing the translated content.

```mermaid
graph TD
    A["Repository Root<br>ZJU-LLMs/Foundations-of-LLMs"] --> B["Foundations_of_LLMs(English_version)/"]
    A --> C["Chinese Version<br>(大模型基础)"]
    A --> D["Research Papers<br>(大模型经典论文列表)"]
    
    B --> E["readme.md"]
    B --> F["Translated Textbook<br>Content (PDF format)"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

Title: Repository Structure and English Version Location

Sources: [Foundations_of_LLMs(English_version)/readme.md:1]()

## Content Correspondence with Chinese Original

The English version maintains a one-to-one correspondence with the Chinese original in terms of chapters, sections, and technical content. The following table illustrates this relationship:

| Chinese Chapter Title | English Chapter Title | Content Focus |
|----------------------|----------------------|---------------|
| 语言模型基础 | Language Model Basics | Traditional language models through Transformer-based models |
| 大语言模型架构 | Large Language Model Architecture | LLM architectural paradigms (Encoder-only, Encoder-Decoder, Decoder-only) |
| Prompt 工程 | Prompt Engineering | Prompt engineering concepts and techniques |
| 参数高效微调 | Parameter-Efficient Fine-Tuning | Approaches for efficiently fine-tuning large models |
| 模型编辑 | Model Editing | Techniques for post-training model modification |
| 检索增强生成 | Retrieval-Augmented Generation | Methods for augmenting LLM generation with retrieved information |

Sources: [Foundations_of_LLMs(English_version)/readme.md:1]()

## Translation Characteristics and Limitations

The GPT-based machine translation has several implications for the current quality and limitations of the English version:

```mermaid
flowchart TD
    subgraph "Translation Process"
        A["Chinese Source Text<br>(大模型基础)"] --> B["GPT Translation System"]
        B --> C["Draft English Version<br>(Foundations_of_LLMs)"]
    end
    
    subgraph "Current Characteristics"
        C --> D["Complete Content Coverage"]
        C --> E["Preserved Technical Information"]
        C --> F["Maintained Structure"]
    end
    
    subgraph "Potential Limitations"
        C --> G["Technical Terminology<br>Inconsistencies"]
        C --> H["Non-idiomatic English<br>Expressions"]
        C --> I["Translation Artifacts"]
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

Title: GPT Translation Characteristics and Current Limitations

Sources: [Foundations_of_LLMs(English_version)/readme.md:1]()

## Future Development

According to the repository's readme, the maintainers plan to refine the English writing in future updates. The statement "It will be coming soon!" suggests active development and prioritization of improving the English version beyond its current machine-translated draft status.

The planned refinements will likely address:
- Technical terminology consistency
- Natural English expression and flow
- Academic writing standards
- Diagram and figure labels
- Bibliographic references

## Usage Recommendations

Given the current draft status of the English translation, users should consider the following recommendations:

1. **For native English speakers with no Chinese proficiency**: The English version provides access to the valuable educational content, though some technical nuances may be affected by the machine translation.

2. **For bilingual users**: Referencing both versions may provide the most comprehensive understanding, using the Chinese original for precision and the English version for convenience.

3. **For educational settings**: Instructors may want to supplement the textbook with additional materials to clarify any sections where the machine translation may be imprecise.

## Related Resources

While the English version provides translated textbook content, it's unclear whether the accompanying research paper collections have been similarly translated. Users interested in these supporting materials may need to navigate the Chinese paper collections or seek out the original English-language research papers referenced.

For information about the research paper collections accompanying the textbook, see [Research Paper Collections](#4.1).

Sources: [Foundations_of_LLMs(English_version)/readme.md:1]()