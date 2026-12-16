<!-- source: DeepWiki mcp.deepwiki.com · repo ZJU-LLMs/Foundations-of-LLMs · page 3 Learning Pathways · fetched 2026-11-19 -->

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

