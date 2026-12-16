<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/nlp_course · page 1 NLP Course Overview · fetched 2026-11-19 -->

# NLP Course Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the Yandex School of Data Analysis (YSDA) Natural Language Processing course repository. It describes the educational structure, repository organization, and learning progression of the course materials. This repository contains a comprehensive curriculum covering the spectrum of modern NLP techniques, from foundational concepts to advanced language models.

For detailed information about specific course components, please refer to:
- [Core NLP Fundamentals](#2) for foundational techniques (weeks 1-4)
- [Advanced NLP Techniques](#3) for cutting-edge methods (weeks 5-8)
- [Special Topics](#4) for supplementary specialized content
- [Development Environment](#5) for technical setup information

## Repository Structure

The repository follows a consistent organizational pattern with separate directories for each week's content:

```mermaid
graph TD
    A["nlp_course (Repository Root)"] --> B["README.md (Syllabus)"]
    A --> W1["week01_embeddings/"]
    A --> W2["week02_classification/"]
    A --> W3["week03_lm/"]
    A --> W4["week04_seq2seq/"]
    A --> W5["week05_transfer/"]
    A --> W6["week06_llm/"]
    A --> W7["week07_peft/"]
    A --> W8["week08_rlhf/"]
    A --> E1["week_extra/domain_adaptation/"]
    A --> W10["week10_efficiency/"]
    A --> E2["week_extra/retrieval/"]
    
    W1 --> W1A["README.md"]
    W1 --> W1B["Seminar_*.ipynb"]
    W1 --> W1C["Homework_*.ipynb"]
    
    W2 --> W2A["README.md"]
    W2 --> W2B["Seminar_*.ipynb"]
    W2 --> W2C["Homework_*.ipynb"]
    
    subgraph "Standard Weekly Structure"
        W1A["README.md"]
        W1B["Seminar Notebooks"]
        W1C["Homework Notebooks"]
    end
```

Sources: [README.md:1-56]()

## Educational Curriculum

The course is organized into three main sections, each with specific learning objectives and technical content:

### Course Content Organization

```mermaid
graph TD
    A["NLP Course Content"] --> F["Core Fundamentals (Weeks 1-4)"]
    A --> G["Advanced Techniques (Weeks 5-8)"]
    A --> H["Special Topics"]
    
    F --> W1["week01_embeddings: Word Embeddings"]
    F --> W2["week02_classification: Text Classification"]
    F --> W3["week03_lm: Language Modeling"]
    F --> W4["week04_seq2seq: Seq2Seq & Attention"]
    
    G --> W5["week05_transfer: Transfer Learning"]
    G --> W6["week06_llm: LLMs & Prompting"]
    G --> W7["week07_peft: Parameter-Efficient Fine-Tuning"]
    G --> W8["week08_rlhf: RLHF"]
    
    H --> W9["week_extra/domain_adaptation: Domain Adaptation"]
    H --> W10["week10_efficiency: Efficient Inference"]
    H --> W11["week_extra/retrieval: Retrieval Augmentation"]
    
    W1 --> W1T["Word2Vec, GloVe, Distributional Semantics"]
    W2 --> W2T["Naive Bayes, CNNs, RNNs"]
    W3 --> W3T["N-grams, Neural LMs"]
    W4 --> W4T["Encoder-Decoder, Transformers"]
    W5 --> W5T["BERT, GPT, ELMo"]
    W6 --> W6T["Scaling Laws, Prompting"]
    W7 --> W7T["Architecture Evolution, PEFT Methods"]
    W8 --> W8T["Model Alignment, ChatGPT Case Study"]
    W9 --> W9T["Reweighting, Adversarial Adaptation"]
    W10 --> W10T["Quantization, Compression"]
    W11 --> W11T["RAG, RETRO, Knowledge Integration"]
```

Sources: [README.md:9-56]()

### Technical Progression Path

The course follows a carefully designed progression where each technical concept builds upon previous ones:

```mermaid
flowchart LR
    W1["week01_embeddings: Word Representations"] --> W2["week02_classification: Classification Models"]
    W1 --> W3["week03_lm: Language Models"]
    W2 & W3 --> W4["week04_seq2seq: Sequence Transduction"]
    W4 --> W5["week05_transfer: Pre-trained Models"]
    W5 --> W6["week06_llm: Large Language Models"]
    W6 --> W7["week07_peft: Efficient Adaptation"]
    W6 --> W8["week08_rlhf: Model Alignment"]
    W5 -.-> W9["week_extra/domain_adaptation: Cross-Domain Transfer"]
    W6 -.-> W10["week10_efficiency: Model Compression"]
    W6 -.-> W11["week_extra/retrieval: Knowledge Integration"]
```

Sources: [README.md:9-56]()

## Weekly Material Components

Each week's directory contains a standardized set of educational materials:

```mermaid
graph TD
    A["Weekly Directory"] --> B["README.md"]
    A --> C["Seminar_*.ipynb"]
    A --> D["Homework_*.ipynb"]
    
    B --> B1["Topic Description"]
    B --> B2["Learning Objectives"]
    B --> B3["Material References"]
    
    C --> C1["Theoretical Background"]
    C --> C2["Code Examples"]
    C --> C3["Practice Exercises"]
    
    D --> D1["Problem Statement"]
    D --> D2["Implementation Tasks"]
    D --> D3["Evaluation Methods"]
    
    C2 --> C2A["PyTorch Implementations"]
    C2 --> C2B["TensorFlow Implementations"]
```

Sources: [README.md:9-64]()

### Material Types

1. **README.md**: Each week contains a README file with topic descriptions, learning objectives, and references to external resources including interactive lecture materials at [lena-voita.github.io](https://lena-voita.github.io/nlp_course.html).

2. **Seminar Notebooks**: Jupyter notebooks containing theoretical explanations, code implementations, and practical exercises. Many notebooks provide implementations in both PyTorch and TensorFlow frameworks.

3. **Homework Assignments**: Programming tasks designed to reinforce concepts learned in lectures and seminars, with clear evaluation criteria.

## Course Topics and Applications

The course covers a comprehensive range of NLP topics and their practical applications:

| Week | Directory | Key Techniques | Primary Applications |
|------|-----------|---------------|----------------------|
| 1 | week01_embeddings | Word2Vec, GloVe, Count-based methods | Semantic similarity, Machine translation |
| 2 | week02_classification | Naive Bayes, CNNs, RNNs | Sentiment analysis, Salary prediction |
| 3 | week03_lm | N-grams, Neural LMs, Weight tying | Text generation, Scientific text modeling |
| 4 | week04_seq2seq | Encoder-decoder, Attention, Transformer | Machine translation, Sequence transduction |
| 5 | week05_transfer | ELMo, BERT, GPT, Adaptors | Task-specific fine-tuning |
| 6 | week06_llm | Scaling laws, Emergent abilities, Prompting | In-context learning, Zero-shot capabilities |
| 7 | week07_peft | Architecture evolution, PEFT methods | Efficient model adaptation |
| 8 | week08_rlhf | Reward modeling, Policy optimization | Instruction following, Alignment |
| 9 | week_extra/domain_adaptation | Domain reweighting, Adversarial adaptation | Cross-domain NER |
| 10 | week10_efficiency | RTN, GPTQ quantization | Model compression, Deployment |
| 11 | week_extra/retrieval | RAG, RETRO | Knowledge-intensive QA |

Sources: [README.md:9-56]()

## Implementation Framework Support

The course materials provide implementation examples in multiple deep learning frameworks to accommodate different preferences:

| Framework | Support Level | Example Directories |
|-----------|--------------|---------------------|
| PyTorch | Primary | All weekly directories |
| TensorFlow | Secondary | Multiple seminar notebooks |

This multi-framework approach ensures students can work with their preferred tools while learning the core NLP concepts.

## Course Contributors

The YSDA NLP course is developed and maintained by a team of experts:

- Course author: Elena Voita
- Lecturers: Mikhail Diskin, Ignat Romanov, Ruslan Svirschevski
- Course administrator: Valentina Broner
- Additional contributors: Boris Kovarsky, David Talbot, Sergey Gubanov, Just Heuristic
- Community contributors: 30+ volunteers who have refined course materials

Sources: [README.md:57-64]()

## Version Information

The repository contains the 2024 version of the course. Materials from previous years are available in separate branches of the repository.

Sources: [README.md:1-4]()

---

