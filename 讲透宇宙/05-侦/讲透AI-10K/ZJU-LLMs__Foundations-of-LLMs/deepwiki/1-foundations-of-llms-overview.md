<!-- source: DeepWiki mcp.deepwiki.com · repo ZJU-LLMs/Foundations-of-LLMs · page 1 Foundations of LLMs Overview · fetched 2026-11-19 -->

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

