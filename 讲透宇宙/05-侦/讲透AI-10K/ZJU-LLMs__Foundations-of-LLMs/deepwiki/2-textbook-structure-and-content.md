<!-- source: DeepWiki mcp.deepwiki.com · repo ZJU-LLMs/Foundations-of-LLMs · page 2 Textbook Structure and Content · fetched 2026-11-19 -->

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

