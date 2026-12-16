<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/book_cover.png](images/book_cover.png)
- [images/diffusion.png](images/diffusion.png)
- [images/mamba.png](images/mamba.png)
- [images/quant.png](images/quant.png)
- [images/toc.png](images/toc.png)

</details>



## Purpose and Scope

This document provides a technical introduction to the "Hands-On Large Language Models" codebase, a repository containing practical code examples that accompany the book of the same name authored by Jay Alammar and Maarten Grootendorst. The codebase is designed to provide hands-on experience with various aspects of Large Language Models (LLMs), from basic concepts to advanced techniques like fine-tuning and multimodal applications.

For detailed instructions on setting up your environment to run the code examples, see [Environment Setup]().

Sources: [README.md:1-13]()

## Repository Structure

The repository is organized by chapters, with each chapter having its own directory containing Jupyter notebooks and supporting files.

### Repository Organization Diagram

```mermaid
flowchart TD
    Root["HandsOnLLM Repository"] --> Ch1["chapter01: Introduction to Language Models"]
    Root --> Ch2["chapter02: Tokens and Embeddings"]
    Root --> Ch3["chapter03: Looking Inside Transformer LLMs"]
    Root --> Ch4["chapter04: Text Classification"]
    Root --> Ch5["chapter05: Text Clustering and Topic Modeling"]
    Root --> Ch6["chapter06: Prompt Engineering"]
    Root --> Ch7["chapter07: Advanced Text Generation Techniques"]
    Root --> Ch8["chapter08: Semantic Search and RAG"]
    Root --> Ch9["chapter09: Multimodal LLMs"]
    Root --> Ch10["chapter10: Creating Text Embedding Models"]
    Root --> Ch11["chapter11: Fine-tuning Representation Models"]
    Root --> Ch12["chapter12: Fine-tuning Generation Models"]
    Root --> Setup[".setup: Environment setup guides"]
    Root --> Bonus["bonus: Additional visual guides"]
```

Sources: [README.md:26-48]()

## Learning Path

The book and accompanying code follow a carefully structured learning path, building knowledge from foundational concepts to advanced applications and model development.

### Book Content Structure Diagram

```mermaid
flowchart TD
    subgraph "Foundations"
        Ch1["Chapter 1: Introduction to LMs"] --> Ch2["Chapter 2: Tokens and Embeddings"]
        Ch2 --> Ch3["Chapter 3: Inside Transformer LLMs"]
    end
    
    subgraph "BasicApplications"
        Ch3 --> Ch4["Chapter 4: Text Classification"]
        Ch4 --> Ch5["Chapter 5: Clustering and Topic Modeling"]
    end
    
    subgraph "GenerationTechniques"
        Ch5 --> Ch6["Chapter 6: Prompt Engineering"]
        Ch6 --> Ch7["Chapter 7: Advanced Text Generation"]
    end
    
    subgraph "AdvancedApplications"
        Ch7 --> Ch8["Chapter 8: Semantic Search and RAG"]
        Ch8 --> Ch9["Chapter 9: Multimodal LLMs"]
    end
    
    subgraph "ModelDevelopment"
        Ch9 --> Ch10["Chapter 10: Creating Embedding Models"]
        Ch10 --> Ch11["Chapter 11: Fine-tuning Representation Models"]
        Ch11 --> Ch12["Chapter 12: Fine-tuning Generation Models"]
    end
```

Sources: [README.md:26-43]()

## Core LLM Concepts

The code examples in this repository cover a wide range of LLM concepts, from basic building blocks to advanced applications.

### LLM Components and Hierarchy Diagram

```mermaid
graph TD
    LLM["Large Language Models"] --> Tokens["Tokens & Tokenization"]
    LLM --> Embeddings["Embeddings"]
    LLM --> Architecture["Model Architecture"]
    LLM --> Training["Training & Fine-tuning"]
    LLM --> Generation["Text Generation"]
    LLM --> Applications["Applications"]
    
    Tokens --> Vocabulary["Vocabulary"]
    Tokens --> TokenTypes["Word/Subword/Character"]
    
    Embeddings --> WordEmb["Word Embeddings"]
    Embeddings --> SentenceEmb["Sentence Embeddings"]
    Embeddings --> ContextualEmb["Contextual Embeddings"]
    
    Architecture --> TransformerArch["Transformer"]
    Architecture --> AttentionMech["Attention Mechanism"]
    Architecture --> BERTModels["BERT/Encoder Models"]
    Architecture --> GPTModels["GPT/Decoder Models"]
    Architecture --> T5Models["T5/Encoder-Decoder"]
    Architecture --> MultimodalArch["Multimodal Models"]
    
    Training --> PreTraining["Pre-training"]
    Training --> SFT["Supervised Fine-Tuning"]
    Training --> RLHF["Reinforcement Learning"]
    Training --> DPO["Direct Preference Optimization"]
    
    Generation --> Sampling["Sampling Strategies"]
    Generation --> Prompting["Prompt Engineering"]
    Generation --> CoT["Chain-of-Thought"]
    Generation --> RAG["Retrieval-Augmented Generation"]
    
    Applications --> Classification["Text Classification"]
    Applications --> Clustering["Text Clustering"]
    Applications --> Search["Semantic Search"]
    Applications --> Chat["Conversational AI"]
```

Sources: [README.md:1-43]()

## Running the Code Examples

The repository is designed for ease of use, with multiple options for running the code examples.

### Execution Environment Options Diagram

```mermaid
flowchart TD
    Decision{"Choose execution environment"} -->|"Recommended"| Colab["Google Colab (Free T4 GPU)"]
    Decision -->|"Alternative"| Local["Local Environment"]
    
    Colab --> ColabLinks["Use Open In Colab links in README"]
    Local --> SetupOptions{"Setup options"}
    
    SetupOptions -->|"Quick Start"| QuickGuide[".setup/ folder Quick-start guide"]
    SetupOptions -->|"Complete Setup"| CondaGuide[".setup/conda/ Conda & PyTorch setup"]
    
    ColabLinks --> Notebooks["Run chapter notebooks"]
    QuickGuide --> Notebooks
    CondaGuide --> Notebooks
```

Sources: [README.md:26-48]()

### Google Colab (Recommended)

The simplest way to run the code examples is through Google Colab, which provides free access to a T4 GPU [README.md:28-28](). Each chapter's notebook has an "Open in Colab" button in the README that will open the notebook directly in Google Colab [README.md:32-43]().

### Local Setup

For users who prefer to run the code locally, the repository provides setup guides:
- Quick start guide in the `.setup/` folder [README.md:46-46]().
- Complete setup guide, including Conda and PyTorch installation, in the `.setup/conda/` folder [README.md:46-46]().

Sources: [README.md:28-48]()

## Chapter Notebooks

Each chapter in the book has a corresponding Jupyter notebook in the repository:

| Chapter | Notebook | Topics Covered |
|---------|----------|----------------|
| Chapter 1 | `Chapter 1 - Introduction to Language Models.ipynb` | Basic concepts of LLMs, loading and using pre-trained models |
| Chapter 2 | `Chapter 2 - Tokens and Token Embeddings.ipynb` | Tokenization, word embeddings, contextual embeddings |
| Chapter 3 | `Chapter 3 - Looking Inside LLMs.ipynb` | Transformer architecture, attention mechanism, encoder-decoder models |
| Chapter 4 | `Chapter 4 - Text Classification.ipynb` | Using LLMs for classification tasks, fine-tuning for classification |
| Chapter 5 | `Chapter 5 - Text Clustering and Topic Modeling.ipynb` | Embedding-based clustering, topic modeling with LLMs |
| Chapter 6 | `Chapter 6 - Prompt Engineering.ipynb` | Crafting effective prompts, prompt strategies, few-shot learning |
| Chapter 7 | `Chapter 7 - Advanced Text Generation Techniques and Tools.ipynb` | Chain-of-thought, agents, memory mechanisms |
| Chapter 8 | `Chapter 8 - Semantic Search.ipynb` | Vector databases, similarity search, retrieval-augmented generation |
| Chapter 9 | `Chapter 9 - Multimodal Large Language Models.ipynb` | Vision-language models, image+text processing |
| Chapter 10 | `Chapter 10 - Creating Text Embedding Models.ipynb` | Building and training custom embedding models |
| Chapter 11 | `Chapter 11 - Fine-Tuning BERT.ipynb` | Fine-tuning encoder models like BERT |
| Chapter 12 | `Chapter 12 - Fine-tuning Generation Models.ipynb` | Fine-tuning decoder models, SFT, RLHF, DPO |

Sources: [README.md:32-43]()

## Model Paradigms and Pipelines

The codebase distinguishes between two primary model paradigms: **Representation Models** (Encoder-based) and **Generative Models** (Decoder-based).

### LLM Pipeline Architecture Diagram

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Raw["Raw Text Data"]
        AppResults["Summaries/Answers"]
    end

    subgraph "Code Entity Space"
        Tokenization["Tokenizer (BPE/WordPiece)"]
        Embedding["SentenceTransformer / Embeddings"]
        
        subgraph "Representation Paradigm"
            Encoder["BERT / RoBERTa (Encoder)"]
            Classification["LogisticRegression / SoftmaxLoss"]
        end
        
        subgraph "Generative Paradigm"
            Decoder["Phi-3 / Llama-3 (Decoder)"]
            GenLogic["GenerationConfig / Greedy Search"]
        end
    end
    
    Raw --> Tokenization
    Tokenization --> Embedding
    Embedding --> Encoder
    Embedding --> Decoder
    
    Encoder --> Classification
    Decoder --> GenLogic
    
    Classification --> AppResults
    GenLogic --> AppResults
```

Sources: [README.md:32-43](), [README.md:83-95]()

## Additional Resources

In addition to the main book content, the repository includes bonus materials and visual guides to advanced architectures:

- **Quantization**: Techniques like INT8 and BitNet for model compression [README.md:86-86]().
- **Mamba/SSM**: State Space Models as alternatives to Transformers [README.md:85-85]().
- **Mixture of Experts (MoE)**: Gating mechanisms for sparse models [README.md:87-87]().
- **Reasoning Models**: Architectures like DeepSeek-R1 [README.md:90-90]().

For more information on these supplementary resources, see [Supplementary Resources]().

Sources: [README.md:83-95]()

---

