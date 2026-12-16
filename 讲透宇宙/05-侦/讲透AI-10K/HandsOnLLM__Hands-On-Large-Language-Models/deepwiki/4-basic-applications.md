<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 4 Basic Applications · fetched 2026-11-19 -->

# Basic Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter04/Chapter 4 - Text Classification.ipynb](chapter04/Chapter 4 - Text Classification.ipynb)
- [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb](chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb)

</details>



## Purpose and Scope

This page provides an overview of fundamental applications of Large Language Models (LLMs) covered in the "Hands-On Large Language Models" book. These applications represent the foundation for implementing practical NLP solutions with LLMs. This section focuses on text classification (Chapter 4) and text clustering/topic modeling (Chapter 5). For more advanced applications like semantic search and multimodal LLMs, see [Advanced Applications](#6).

## Overview of Basic LLM Applications

```mermaid
flowchart TD
    subgraph "Basic Applications"
        TC["Text Classification (Chapter 4)"]
        TCTM["Text Clustering & Topic Modeling (Chapter 5)"]
    end
    
    subgraph "Text Classification Approaches"
        TC --> RM["Representation Models"]
        TC --> GM["Generative Models"]
    end
    
    subgraph "Representation Models"
        RM --> TSM["Task-specific Models"]
        RM --> EBC["Embedding-based Classification"]
    end
    
    subgraph "Embedding Methods"
        EBC --> SC["Supervised Classification"]
        EBC --> ZSC["Zero-shot Classification"]
    end
    
    subgraph "Generative Models"
        GM --> EDM["Encoder-decoder Models (T5)"]
        GM --> LLM["Large Language Models (ChatGPT)"]
    end
    
    subgraph "Text Clustering & Topic Modeling"
        TCTM --> CL["Clustering Methods"]
        TCTM --> TM["Topic Modeling Techniques"]
    end
```

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:9-10](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:9-10]()

## Text Classification

Text classification involves assigning predefined categories to text documents. The implementations in the codebase demonstrate various approaches using both representation and generative models on the `rotten_tomatoes` dataset for sentiment analysis [chapter04/Chapter 4 - Text Classification.ipynb:125-126]().

For detailed implementation details, see [Text Classification](#4.1).

### Classification Pipeline Overview

```mermaid
flowchart LR
    Input["Input Text"] --> Processed["Processed Text"]
    Processed --> RepPath["Representation Path"]
    Processed --> GenPath["Generation Path"]
    
    RepPath --> Embeddings["Text Embeddings"]
    Embeddings --> ClassifierA["LogisticRegression"]
    Embeddings --> Similarity["Cosine Similarity"]
    
    GenPath --> Prompt["Prompting"]
    Prompt --> LLMGen["Text Generation"]
    
    ClassifierA --> Labels["Class Labels"]
    Similarity --> Labels
    LLMGen --> Labels
```

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:121-126](), [chapter04/Chapter 4 - Text Classification.ipynb:559-562](), [chapter04/Chapter 4 - Text Classification.ipynb:659-664]()

### Classification with Representation Models

Representation models encode text into numerical vectors (embeddings) that capture semantic meaning. The codebase demonstrates several approaches:

#### Task-specific Models
The implementation uses a pre-trained RoBERTa model (`cardiffnlp/twitter-roberta-base-sentiment-latest`) specifically fine-tuned for sentiment analysis [chapter04/Chapter 4 - Text Classification.ipynb:220-224](). It leverages the `transformers.pipeline` API for inference [chapter04/Chapter 4 - Text Classification.ipynb:263-268]().

#### Embedding-based Classification
The codebase demonstrates two approaches using text embeddings:

1.  **Supervised Classification**: Convert text to embeddings using a `SentenceTransformer` (e.g., `all-mpnet-base-v2`) and train a `LogisticRegression` classifier on these vectors [chapter04/Chapter 4 - Text Classification.ipynb:431-435](), [chapter04/Chapter 4 - Text Classification.ipynb:559-562]().
2.  **Zero-shot Classification**: Create embeddings for both documents and label descriptions (e.g., "A negative review") and classify based on the highest cosine similarity [chapter04/Chapter 4 - Text Classification.ipynb:647-652](), [chapter04/Chapter 4 - Text Classification.ipynb:703-705]().

### Classification with Generative Models

Generative models treat classification as a text generation task:

*   **Encoder-decoder Models (T5)**: The `google/flan-t5-small` model generates classification labels directly from a prompt [chapter04/Chapter 4 - Text Classification.ipynb:744-752]().
*   **Large Language Models (ChatGPT)**: The `gpt-3.5-turbo-0125` model is used for classification through prompt engineering and the OpenAI API [chapter04/Chapter 4 - Text Classification.ipynb:902-906](), [chapter04/Chapter 4 - Text Classification.ipynb:916-933]().

## Text Clustering and Topic Modeling

Text clustering and topic modeling involve organizing documents into meaningful groups and identifying underlying themes in document collections. Chapter 5 demonstrates these techniques using ArXiv abstracts [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:97-103]().

For detailed implementation details, see [Text Clustering and Topic Modeling](#4.2).

### Clustering and Topic Modeling Pipeline

```mermaid
flowchart LR
    Docs["Abstracts/Titles"] --> EmbGen["SentenceTransformer\nthenlper/gte-small"]
    EmbGen --> DimRed["UMAP"]
    
    subgraph "Clustering & Modeling"
        DimRed --> KMeans["KMeans"]
        DimRed --> BERTopic["BERTopic"]
    end
    
    KMeans --> Clusters["Document Clusters"]
    BERTopic --> Topics["Topic Representations"]
```

Sources: [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:175-179](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:235-238](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:843-847]()

### Key Techniques Covered
*   **Clustering**: Using `KMeans` to group document embeddings and evaluating the optimal number of clusters via the Elbow method and Silhouette scores [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:235-238](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:295-305]().
*   **Topic Modeling**: Implementing traditional methods like Latent Dirichlet Allocation (LDA) and Non-Negative Matrix Factorization (NMF), as well as modern LLM-based approaches like `BERTopic` [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:620-625](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:843-847]().

## Implementation Considerations

When implementing basic LLM applications, consider these factors:

1.  **Model Selection**: Representation models (e.g., RoBERTa, MPNet) are efficient for classification, while generative models (e.g., T5, GPT) offer flexibility through prompting.
2.  **Resource Requirements**: Local models like `all-mpnet-base-v2` or `flan-t5-small` provide high performance with lower compute costs compared to large-scale APIs.
3.  **Dimensionality**: Clustering high-dimensional embeddings often requires dimensionality reduction techniques like UMAP for better performance [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:491-496]().

Sources: [chapter04/Chapter 4 - Text Classification.ipynb:431-435](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:175-179](), [chapter05/Chapter 5 - Text Clustering and Topic Modeling.ipynb:491-496]()

---

