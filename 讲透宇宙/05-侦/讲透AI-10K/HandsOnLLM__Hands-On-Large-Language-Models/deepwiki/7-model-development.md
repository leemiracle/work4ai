<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 7 Model Development · fetched 2026-11-19 -->

# Model Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb](chapter10/Chapter 10 - Creating Text Embedding Models.ipynb)
- [chapter10/README.md](chapter10/README.md)
- [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb](chapter11/Chapter 11 - Fine-Tuning BERT.ipynb)
- [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb](chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb)

</details>



This document provides an overview of model development techniques for large language models. It covers the fundamental concepts, methodologies, and approaches used to create and fine-tune LLMs for various tasks. For specific techniques related to creating embedding models, see [Creating Text Embedding Models](#7.1); for fine-tuning representation models, see [Fine-tuning Representation Models](#7.2); and for fine-tuning generative models, see [Fine-tuning Generative Models](#7.3).

## Introduction to Model Development

Model development encompasses the processes of creating new models or adapting existing ones to perform specific tasks more effectively. It includes techniques such as:

- Training new models from scratch.
- Fine-tuning pre-trained models.
- Creating specialized embedding models using `SentenceTransformer` [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:194-197]().
- Adapting models using techniques like PEFT (Parameter-Efficient Fine-Tuning) and QLoRA [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:49-50]().

Model development is crucial for tailoring general-purpose LLMs to specific domains, improving performance on particular tasks, and creating more efficient, specialized language models.

Sources: [README.md:39-43](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:194-197](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:49-50]()

## Model Development Pipeline

The model development lifecycle follows a structured process, from data preparation to deployment and evaluation.

### Model Development Workflow

```mermaid
flowchart TD
    subgraph "1. Data Preparation"
        A["load_dataset"] --> B["Data Cleaning"]
        B --> C["Data Processing"]
        C --> D["Train/Val/Test Split"]
    end

    subgraph "2. Model Selection"
        E["Architecture Choice"] --> F["SentenceTransformer / AutoModel"]
        F --> G["Parameter Configuration"]
    end

    subgraph "3. Training Strategy"
        H["Loss Function Selection"] --> I["SentenceTransformerTrainingArguments"]
        I --> J["Training Regime"]
        J --> K["Hyperparameter Tuning"]
    end

    subgraph "4. Training & Evaluation"
        L["SentenceTransformerTrainer.train"] --> M["Validation"]
        M --> N["Performance Analysis"]
        N -->|"Iterate"| L
        N -->|"Sufficient"| O["Final Evaluation"]
    end

    D --> E
    G --> H
    O --> P["Deployment"]
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:107-112](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:194-197](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:276-285]()

## Types of Model Development

The repository covers three primary types of model development, each with distinct objectives and techniques:

```mermaid
graph TD
    subgraph "Model Development Types"
        A["LLM Development"] --> B["Embedding Model Development"]
        A --> C["Representation Model Fine-tuning"]
        A --> D["Generative Model Fine-tuning"]
    
        B -->|"Chapter 10"| B1["Creating text embeddings"]
        B -->|"Techniques"| B2["MultipleNegativesRankingLoss"]
        B -->|"Techniques"| B3["Contrastive learning"]
        B -->|"Techniques"| B4["TSDAE Unsupervised"]
        
        C -->|"Chapter 11"| C1["Fine-tuning BERT-like models"]
        C -->|"Techniques"| C2["Sequence Classification"]
        C -->|"Techniques"| C3["Token Classification/NER"]
        
        D -->|"Chapter 12"| D1["Fine-tuning generative models"]
        D -->|"Techniques"| D2["SFTTrainer"]
        D -->|"Techniques"| D3["DPOTrainer"]
        D -->|"Techniques"| D4["QLoRA / BitsAndBytes"]
    end
```

Sources: [README.md:41-43](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2641-2644](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:49-50]()

## Creating Embedding Models

Creating embedding models involves training neural networks to transform text into dense vector representations. This often starts with a base model like `bert-base-uncased` [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:197-197](). For details, see [Creating Text Embedding Models](#7.1).

### Common Loss Functions for Embedding Models

| Loss Function | Description | Use Case |
|---------------|-------------|----------|
| `SoftmaxLoss` | Transforms embedding comparison into classification | Entailment/Contradiction data |
| `CosineSimilarityLoss` | Trains model based on similarity scores | Semantic similarity tasks |
| `MultipleNegativesRankingLoss` | Uses in-batch negatives for contrastive learning | Information retrieval |
| `DenoisingAutoEncoderLoss` | Unsupervised learning via text reconstruction | Domain adaptation (TSDAE) |

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:217-225](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:998-999](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:1309-1310](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:2641-2644]()

## Fine-tuning Representation Models

Fine-tuning representation models like BERT involves adapting pre-trained encoder models for specific classification or sequence labeling tasks. This typically uses the `Trainer` API from the `transformers` library [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:50-50](). For details, see [Fine-tuning Representation Models](#7.2).

## Fine-tuning Generative Models

Fine-tuning generative models involves adapting decoder-only models (e.g., TinyLlama) to follow instructions or align with human preferences. This process often utilizes `SFTTrainer` for Supervised Fine-Tuning and `DPOTrainer` for Direct Preference Optimization [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:50-50](). For details, see [Fine-tuning Generative Models](#7.3).

## Model Development Tools and Libraries

The repository utilizes several key libraries for model development:

| Library | Purpose | Used In |
|---------|---------|---------|
| `transformers` | Access to pre-trained models and the `Trainer` API | All chapters |
| `sentence-transformers` | Creating and fine-tuning embedding models | Chapter 10 |
| `peft` | Parameter-efficient fine-tuning (LoRA/QLoRA) | Chapters 10, 11, 12 |
| `trl` | Transformer Reinforcement Learning (SFT/DPO) | Chapter 12 |
| `bitsandbytes` | 4-bit and 8-bit quantization for training | Chapter 12 |

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:49-51](), [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:50-50](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:50-50]()

## Code Structure and Entity Mapping

This diagram bridges the conceptual development types to the specific classes and files used in the codebase.

```mermaid
graph LR
    subgraph "Code Entity Space"
        ST["SentenceTransformer"]
        TR["transformers.Trainer"]
        SFT["trl.SFTTrainer"]
        DPO["trl.DPOTrainer"]
        PEFT["peft.get_peft_model"]
    end
    
    subgraph "Natural Language Space"
        A["Embedding Models"] -- "uses" --> ST
        B["BERT Fine-tuning"] -- "uses" --> TR
        C["Generative Tuning"] -- "uses" --> SFT & DPO
        D["Memory Efficiency"] -- "uses" --> PEFT
    end
```

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:194-197](), [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:50-50](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:50-50]()

## Best Practices for Model Development

1. **Hardware Considerations**: Use GPU acceleration (e.g., T4 on Colab) for training efficiency [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:37-39]().
2. **Memory Management**: Use `bitsandbytes` for quantization to fit larger models on limited VRAM [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:50-50]().
3. **Efficient Training**: Use `SentenceTransformerTrainingArguments` to configure `fp16` mixed precision and evaluation steps [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:276-285]().
4. **Data Handling**: Use the `datasets` library for efficient loading and mapping of training data [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:107-112]().

Sources: [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:276-285](), [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:37-50]()

---

