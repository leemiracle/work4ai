<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Embedding · page 2 Qwen3 Models · fetched 2026-11-18 -->

# Qwen3 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Qwen3 model family, including both embedding and reranking models. It covers the model architecture, capabilities, specifications, and integration patterns. For detailed usage examples and API documentation, see [Model Usage and API Examples](#2.3). For specific implementation details of embedding models, see [Text Embedding Models](#2.1). For reranking model implementations, see [Text Reranking Models](#2.2).

## Model Family Overview

The Qwen3 model family consists of six models across two categories, each available in three sizes to balance performance and computational requirements.

| Model Type | Model Name | Parameters | Layers | Sequence Length | Embedding Dimension | MRL Support | Instruction Aware |
|------------|------------|------------|--------|-----------------|-------------------|-------------|-------------------|
| Text Embedding | `Qwen3-Embedding-0.6B` | 0.6B | 28 | 32K | 1024 | Yes | Yes |
| Text Embedding | `Qwen3-Embedding-4B` | 4B | 36 | 32K | 2560 | Yes | Yes |
| Text Embedding | `Qwen3-Embedding-8B` | 8B | 36 | 32K | 4096 | Yes | Yes |
| Text Reranking | `Qwen3-Reranker-0.6B` | 0.6B | 28 | 32K | - | - | Yes |
| Text Reranking | `Qwen3-Reranker-4B` | 4B | 36 | 32K | - | - | Yes |
| Text Reranking | `Qwen3-Reranker-8B` | 8B | 36 | 32K | - | - | Yes |

Sources: [README.md:24-38]()

## Model Family Architecture

```mermaid
graph TB
    subgraph QwenFamily["Qwen3 Model Family"]
        subgraph EmbeddingModels["Text Embedding Models"]
            Emb06B["Qwen3-Embedding-0.6B<br/>28 layers, 1024 dim"]
            Emb4B["Qwen3-Embedding-4B<br/>36 layers, 2560 dim"]  
            Emb8B["Qwen3-Embedding-8B<br/>36 layers, 4096 dim"]
        end
        
        subgraph RerankingModels["Text Reranking Models"]
            Rerank06B["Qwen3-Reranker-0.6B<br/>28 layers"]
            Rerank4B["Qwen3-Reranker-4B<br/>36 layers"]
            Rerank8B["Qwen3-Reranker-8B<br/>36 layers"]
        end
    end
    
    subgraph SharedCapabilities["Shared Capabilities"]
        SeqLength["32K Sequence Length"]
        MultiLang["100+ Languages"]
        InstructAware["Instruction Awareness"]
        MRLSupport["MRL Support (Embeddings Only)"]
    end
    
    subgraph UseCases["Primary Use Cases"]
        TextRetrieval["Text Retrieval"]
        CodeRetrieval["Code Retrieval"]
        TextClassification["Text Classification"]
        TextClustering["Text Clustering"]
        BitextMining["Bitext Mining"]
    end
    
    EmbeddingModels --> SeqLength
    EmbeddingModels --> MultiLang
    EmbeddingModels --> InstructAware
    EmbeddingModels --> MRLSupport
    EmbeddingModels --> TextRetrieval
    EmbeddingModels --> CodeRetrieval
    EmbeddingModels --> TextClassification
    EmbeddingModels --> TextClustering
    EmbeddingModels --> BitextMining
    
    RerankingModels --> SeqLength
    RerankingModels --> MultiLang
    RerankingModels --> InstructAware
    RerankingModels --> TextRetrieval
```

Sources: [README.md:15-22](), [README.md:26-37]()

## Code Integration Architecture

```mermaid
graph TB
    subgraph ModelLoading["Model Loading Layer"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        AutoModel["AutoModel.from_pretrained()"]
        AutoModelForCausalLM["AutoModelForCausalLM.from_pretrained()"]
        LLM["LLM() (vLLM)"]
    end
    
    subgraph ProcessingFunctions["Processing Functions"]
        last_token_pool["last_token_pool()"]
        get_detailed_instruct["get_detailed_instruct()"]
        tokenize["tokenize()"]
        format_instruction["format_instruction()"]
        process_inputs["process_inputs()"]
        compute_logits["compute_logits()"]
    end
    
    subgraph TokenHandling["Token Handling"]
        eod_id["eod_id = tokenizer.convert_tokens_to_ids()"]
        token_true_id["token_true_id"]
        token_false_id["token_false_id"] 
        prefix_tokens["prefix_tokens"]
        suffix_tokens["suffix_tokens"]
    end
    
    subgraph ModelTypes["Qwen3 Models"]
        EmbeddingModel["Qwen3-Embedding-*"]
        RerankingModel["Qwen3-Reranker-*"]
    end
    
    AutoTokenizer --> tokenize
    AutoModel --> EmbeddingModel
    AutoModelForCausalLM --> RerankingModel
    LLM --> RerankingModel
    
    EmbeddingModel --> last_token_pool
    get_detailed_instruct --> tokenize
    format_instruction --> process_inputs
    RerankingModel --> compute_logits
    
    tokenize --> eod_id
    process_inputs --> prefix_tokens
    process_inputs --> suffix_tokens
    compute_logits --> token_true_id
    compute_logits --> token_false_id
```

Sources: [README.md:51-116](), [README.md:122-188](), [README.md:192-277]()

## Key Architectural Features

### Multi-Resolution Learning (MRL) Support
The embedding models support MRL, allowing flexible vector dimensions across all embedding dimensions. This enables efficient storage and computation by using lower-dimensional embeddings when full resolution is not required.

### Instruction Awareness
All models support user-defined instructions to enhance performance for specific tasks, languages, or scenarios. The instruction format varies between embedding and reranking models:

- **Embedding models**: Use `get_detailed_instruct(task_description, query)` pattern
- **Reranking models**: Use `format_instruction(instruction, query, doc)` pattern

### Sequence Length Capabilities
All models support up to 32K tokens in sequence length, enabling processing of long documents and complex retrieval scenarios.

### Multilingual Architecture
Built on the Qwen3 foundation models, all variants inherit support for 100+ languages including various programming languages, providing robust multilingual and cross-lingual capabilities.

Sources: [README.md:35-38](), [README.md:72-73](), [README.md:127-131]()

## Model Specifications

### Embedding Model Dimensions
| Model Size | Hidden Dimensions | Output Embedding Dimensions |
|------------|------------------|----------------------------|
| 0.6B | - | 1024 |
| 4B | - | 2560 |
| 8B | - | 4096 |

### Layer Architecture
| Model Size | Number of Layers | Model Type |
|------------|-----------------|------------|
| 0.6B | 28 | Embedding + Reranking |
| 4B | 36 | Embedding + Reranking |
| 8B | 36 | Embedding + Reranking |

### Processing Pipeline Components
The models integrate with standard transformers components and require specific token handling:

- **End-of-text token**: `<|endoftext|>` for embedding models
- **Response tokens**: `yes`/`no` tokens for reranking models  
- **Chat template**: Applied for reranking model inputs
- **Padding strategy**: Left padding recommended for batch processing

Sources: [README.md:26-33](), [README.md:103](), [README.md:161-162](), [README.md:97]()

---

