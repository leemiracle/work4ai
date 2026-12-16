<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 6 Advanced Applications · fetched 2026-11-19 -->

# Advanced Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter08/Chapter 8 - Semantic Search.ipynb](chapter08/Chapter 8 - Semantic Search.ipynb)
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb](chapter09/Chapter 9 - Multimodal Large Language Models.ipynb)

</details>



## Purpose and Scope

This document covers advanced applications of Large Language Models (LLMs) beyond basic text processing. The focus is on sophisticated techniques that leverage LLMs for complex tasks such as semantic search, retrieval-augmented generation (RAG), and multimodal processing. These represent state-of-the-art applications that address real-world challenges in information retrieval, knowledge grounding, and cross-modal understanding.

For information about basic applications like text classification and clustering, see [Basic Applications](#4).

For information about text generation techniques, see [Generation Techniques](#5).

## Overview of Advanced Applications

```mermaid
flowchart TD
    LLM["Large Language Models"]
    SS["Semantic Search"]
    RAG["Retrieval-Augmented Generation"]
    MLLM["Multimodal LLMs"]
    
    LLM --> SS
    LLM --> RAG
    LLM --> MLLM
    
    SS --> Dense["Dense Retrieval"]
    SS --> Lexical["Lexical Search"]
    SS --> Rerank["Reranking"]
    
    RAG --> RetComp["Retrieval Component"]
    RAG --> GenComp["Generation Component"]
    
    RetComp --> SS
    
    MLLM --> Vision["Image Understanding"]
    MLLM --> Audio["Audio Processing"]
    MLLM --> MultiGen["Multimodal Generation"]
```

Sources:
- [chapter08/Chapter 8 - Semantic Search.ipynb:9-24]()
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:9-24]()

## Semantic Search and RAG

Semantic search goes beyond traditional keyword matching by understanding the meaning behind queries. This enables finding relevant documents even when they don't contain the exact search terms. Retrieval-Augmented Generation (RAG) extends this by feeding the retrieved information into an LLM to generate grounded, factually accurate responses.

For a deep dive into these techniques, including hybrid search and local pipeline implementation, see **[Semantic Search and RAG](#6.1)**.

### Semantic Search Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Indexing Phase"
        Docs["Text Chunks"] --> EmbedModel["co.embed / SentenceTransformer"]
        EmbedModel --> Vectors["Embeddings"]
        Vectors --> Index["faiss.IndexFlatL2"]
    end
    
    subgraph "Retrieval Phase"
        Query["User Query"] --> QueryEmbed["Query Embedding"]
        QueryEmbed --> Search["index.search"]
        Index --> Search
        Search --> TopK["Top-K Results"]
    end
    
    subgraph "RAG Phase"
        TopK --> Context["Context Window"]
        Query --> Context
        Context --> LocalLLM["LlamaCpp / Phi-3"]
        LocalLLM --> Answer["Grounded Answer"]
    end
```

Sources:
- [chapter08/Chapter 8 - Semantic Search.ipynb:163-171]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:214-225]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:1435-1445]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:1795-1815]()

## Multimodal LLMs

Multimodal LLMs extend language models to process and generate content across different modalities, primarily text and images. These models use specialized encoders to project visual information into a space the language model can understand, enabling tasks like image captioning and visual question answering.

For detailed implementation examples using CLIP and LLaVA, see **[Multimodal LLMs](#6.2)**.

### Multimodal Inference Architecture

```mermaid
flowchart TD
    subgraph "Input Processing"
        Img["PIL.Image"] --> VisEnc["Vision Tower / CLIP"]
        Txt["User Prompt"] --> TxtEnc["Text Tokenizer"]
    end
    
    subgraph "Multimodal Model Space"
        VisEnc --> Projection["Multimodal Projector"]
        TxtEnc --> Embeddings["Input Embeddings"]
        Projection --> Combined["Combined Hidden States"]
        Embeddings --> Combined
    end
    
    subgraph "Generation"
        Combined --> LLM["Language Model Decoder"]
        LLM --> Response["Text Response"]
    end
```

Sources:
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:70-76]()
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:112-125]()
- [chapter09/Chapter 9 - Multimodal Large Language Models.ipynb:1320-1340]()

## Comparing Search and Retrieval Approaches

The codebase demonstrates several retrieval strategies that serve as the foundation for advanced applications:

| Approach | Implementation Entity | Key Characteristic |
|----------|-----------|------------|
| **Dense Retrieval** | `faiss.IndexFlatL2` | Semantic similarity via vector embeddings. [chapter08/Chapter 8 - Semantic Search.ipynb:214-215]() |
| **Lexical Search** | `rank_bm25.BM25Okapi` | Keyword matching using BM25 scoring. [chapter08/Chapter 8 - Semantic Search.ipynb:639-640]() |
| **Reranking** | `co.rerank` | Re-evaluating top candidates for higher precision. [chapter08/Chapter 8 - Semantic Search.ipynb:1120-1121]() |
| **Local RAG** | `langchain.chains.RetrievalQA` | Fully local generation grounded in private data. [chapter08/Chapter 8 - Semantic Search.ipynb:1812-1815]() |

Sources:
- [chapter08/Chapter 8 - Semantic Search.ipynb:214-215]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:639-640]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:1120-1121]()
- [chapter08/Chapter 8 - Semantic Search.ipynb:1812-1815]()

## Conclusion

Advanced applications represent the integration of LLMs into broader system architectures. By combining retrieval mechanisms with generative capabilities (RAG) or expanding the input horizon to include vision (Multimodal), these techniques address the primary limitations of standalone text-based LLMs: lack of specific knowledge and lack of sensory context.

For details on implementation, proceed to:
- [Semantic Search and RAG](#6.1)
- [Multimodal LLMs](#6.2)

---

