<!-- source: DeepWiki mcp.deepwiki.com · repo ZJU-LLMs/Foundations-of-LLMs · page 4 Resource Access Guide · fetched 2026-11-19 -->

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

