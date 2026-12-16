<!-- source: DeepWiki mcp.deepwiki.com · repo aishwaryanr/awesome-generative-ai-guide · page 3 LLM Core Techniques · fetched 2026-11-19 -->

# LLM Core Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the fundamental techniques and methodologies for working with Large Language Models (LLMs). It covers the essential building blocks that developers and researchers use to create effective LLM-powered applications, from basic prompting strategies to advanced deployment considerations.

The core techniques covered include prompting and prompt engineering, fine-tuning approaches, retrieval augmented generation (RAG), evaluation methodologies, and operational deployment practices (LLMOps). Each technique is introduced at a conceptual level with references to detailed implementation guidance found in the child pages.

For specific implementation details on individual techniques, see [Prompting Techniques](#3.1), [Fine-tuning LLMs](#3.2), [Retrieval Augmented Generation (RAG)](#3.3), [LLM Evaluation](#3.4), and [LLMOps and Deployment](#3.5). For information about LLM agent architectures and multi-agent systems, see [LLM Agents](#4).

## Core Techniques Overview

The following diagram illustrates the relationship between the fundamental LLM techniques and their typical application sequence in LLM development workflows:

```mermaid
graph TB
    subgraph "LLM Core Techniques Ecosystem"
        A["Prompting Techniques"]
        B["Fine-tuning LLMs"]
        C["Retrieval Augmented Generation"]
        D["LLM Evaluation"]
        E["LLMOps and Deployment"]
    end
    
    subgraph "Learning Resources"
        F["week2_prompting.md"]
        G["week3_finetuning_llms.md"]
        H["week4_RAG.md"]
        I["week6_llm_evaluation.md"]
        J["week8_advanced_features.md"]
    end
    
    subgraph "Roadmaps and Guides"
        K["genai_roadmap.md"]
        L["RAG_roadmap.md"]
        M["agents_roadmap.md"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    
    K -.-> A
    K -.-> B
    L -.-> C
    M -.-> C
    
    A -->|"Foundation for"| B
    A -->|"Enhanced by"| C
    B -->|"Requires"| D
    C -->|"Requires"| D
    D -->|"Enables"| E
```

Sources: [README.md:61-120](), [README.md:193-227]()

## LLM Application Development Patterns

The core techniques combine in different patterns depending on the application requirements. The following diagram shows common development patterns and their associated technique combinations:

```mermaid
flowchart TD
    subgraph "Application Patterns"
        A["Basic LLM Application"]
        B["Domain-Specific Application"]
        C["Knowledge-Grounded Application"]
        D["Production LLM System"]
    end
    
    subgraph "Technique Combinations"
        E["Prompting + Evaluation"]
        F["Fine-tuning + Evaluation"]
        G["RAG + Prompting + Evaluation"]
        H["Fine-tuning + RAG + LLMOps + Evaluation"]
    end
    
    subgraph "Learning Paths"
        I["week1_part1_foundations.md"]
        J["week7_build_llm_app.md"]
        K["Applied_LLMs_Mastery_2024"]
        L["generative_ai_genius"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    I -.-> A
    J -.-> B
    J -.-> C
    K -.-> D
    L -.-> A
    L -.-> B
```

Sources: [README.md:47-120](), [README.md:12]()

## Prompting Techniques

Prompting forms the foundation of all LLM interactions and involves crafting effective inputs to elicit desired outputs from language models. This encompasses basic prompting principles, advanced techniques like Chain-of-Thought reasoning, and prompt optimization strategies.

Key areas include:
- **Basic Prompting Principles**: Fundamental patterns for structuring prompts
- **Advanced Prompting**: Chain-of-Thought, few-shot learning, and ReACT patterns
- **Prompt Engineering**: Systematic approaches to prompt optimization and testing

Prompting techniques are covered in the Applied LLMs Mastery course Week 2 content and serve as the foundation for all other LLM techniques.

For comprehensive coverage of prompting strategies and implementation guidance, see [Prompting Techniques](#3.1).

Sources: [README.md:61-67]()

## Fine-tuning LLMs

Fine-tuning adapts pre-trained language models to specific domains, tasks, or behavioral patterns through continued training on specialized datasets. This technique enables customization of model behavior while leveraging the general knowledge acquired during pre-training.

Core fine-tuning approaches include:
- **Full Fine-tuning**: Training all model parameters on task-specific data
- **Parameter-Efficient Fine-tuning (PEFT)**: Techniques like LoRA and adapters
- **Alignment Methods**: RLHF and other techniques for behavioral alignment

Fine-tuning is essential for creating domain-specific applications and is covered extensively in Week 3 of the Applied LLMs Mastery course.

For detailed implementation guidance and best practices, see [Fine-tuning LLMs](#3.2).

Sources: [README.md:68-73](), [README.md:201](), [README.md:304-306]()

## Retrieval Augmented Generation (RAG)

RAG systems enhance LLM capabilities by incorporating external knowledge through information retrieval. This technique addresses knowledge limitations and enables dynamic information access without model retraining.

Key RAG components include:
- **Retrieval Systems**: Vector databases and search mechanisms  
- **Knowledge Integration**: Techniques for combining retrieved information with prompts
- **Advanced RAG**: Multi-step reasoning and agentic RAG approaches

RAG is covered in Week 4 of the Applied LLMs Mastery course and has dedicated learning resources including a 3-day roadmap.

For implementation details and advanced RAG strategies, see [Retrieval Augmented Generation (RAG)](#3.3).

Sources: [README.md:74-79](), [README.md:35](), [README.md:208-218]()

## LLM Evaluation

Evaluation provides systematic approaches to assess LLM performance, behavior, and alignment with intended use cases. This includes both automated metrics and human evaluation frameworks.

Evaluation encompasses:
- **Performance Metrics**: Accuracy, relevance, and task-specific measures
- **Behavioral Assessment**: Safety, bias, and alignment evaluation
- **Benchmarking**: Standardized evaluation datasets and protocols

Evaluation techniques are essential for production deployment and are covered in Week 6 of the Applied LLMs Mastery course.

For comprehensive evaluation frameworks and implementation guidance, see [LLM Evaluation](#3.4).

Sources: [README.md:86-91](), [README.md:221-227]()

## LLMOps and Deployment

LLMOps encompasses the operational practices for deploying, monitoring, and maintaining LLM systems in production environments. This includes infrastructure considerations, monitoring strategies, and lifecycle management.

Key operational areas include:
- **Deployment Strategies**: Model serving and scaling approaches
- **Monitoring and Observability**: Performance tracking and behavioral monitoring  
- **Lifecycle Management**: Model updates, versioning, and rollback procedures

LLMOps practices are covered in Week 8 of the Applied LLMs Mastery course and are essential for production LLM systems.

For detailed operational guidance and best practices, see [LLMOps and Deployment](#3.5).

Sources: [README.md:97-102](), [README.md:163](), [README.md:177-189]()

## Learning Progression

The following diagram shows the recommended learning progression through the core techniques, with associated course materials and practical applications:

```mermaid
graph LR
    subgraph "Foundation"
        A["week1_part1_foundations.md"]
    end
    
    subgraph "Core Techniques"
        B["week2_prompting.md"]
        C["week3_finetuning_llms.md"] 
        D["week4_RAG.md"]
        E["week6_llm_evaluation.md"]
    end
    
    subgraph "Application"
        F["week7_build_llm_app.md"]
        G["week8_advanced_features.md"]
    end
    
    subgraph "Roadmaps"
        H["genai_roadmap.md"]
        I["RAG_roadmap.md"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    
    H -.-> B
    H -.-> C
    I -.-> D
```

Sources: [README.md:30-40](), [README.md:55-120]()

## Integration with Other Systems

The core LLM techniques integrate with broader AI application patterns and specialized systems:

| Technique | Integration Points | Related Systems |
|-----------|-------------------|-----------------|
| Prompting | Agent frameworks, tool calling | [LLM Agents](#4), [Multi-Agent Systems](#4.3) |
| Fine-tuning | Domain adaptation, model alignment | [Multimodal LLMs](#5.1), [LLM Foundations](#5.2) |
| RAG | Knowledge management, search systems | [Agentic RAG Systems](#4.2) |
| Evaluation | Quality assurance, benchmarking | [Agent Evaluation](#4.4) |
| LLMOps | Production infrastructure, monitoring | [Advanced Topics](#5) |

The techniques serve as building blocks for more complex systems including autonomous agents, multimodal applications, and specialized domain solutions covered in other sections of this guide.

Sources: [README.md:236-250](), [README.md:237]()

---

