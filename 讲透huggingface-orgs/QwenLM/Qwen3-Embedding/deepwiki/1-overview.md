<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Embedding · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Qwen3-Embedding repository, which contains the implementation and evaluation infrastructure for the Qwen3 family of text embedding and reranking models. The repository includes models in three sizes (0.6B, 4B, 8B parameters), comprehensive multilingual evaluation datasets, and production-ready usage examples.

For detailed model architecture and usage patterns, see [Qwen3 Models](#2). For evaluation methodology and benchmarking details, see [Evaluation Framework](#3). For data management and dataset organization, see [Data Infrastructure](#4).

## Repository Purpose and Scope

The Qwen3-Embedding repository serves as the official implementation and evaluation platform for the Qwen3 embedding model series. It provides state-of-the-art text embedding and reranking capabilities supporting over 100 languages with up to 32K sequence length processing.

**Primary Components:**
- Text embedding models: `Qwen3-Embedding-0.6B`, `Qwen3-Embedding-4B`, `Qwen3-Embedding-8B`
- Text reranking models: `Qwen3-Reranker-0.6B`, `Qwen3-Reranker-4B`, `Qwen3-Reranker-8B`
- MTEB evaluation framework integration
- Multilingual evaluation datasets via Git LFS
- Production usage examples for Transformers and vLLM

Sources: [README.md:11-41]()

## Model Architecture and Capabilities

```mermaid
graph TB
    subgraph "Qwen3EmbeddingModels" ["Qwen3 Embedding Models"]
        Qwen3Embedding06B["Qwen3-Embedding-0.6B<br/>28 layers, 1024 dim<br/>MRL Support: Yes"]
        Qwen3Embedding4B["Qwen3-Embedding-4B<br/>36 layers, 2560 dim<br/>MRL Support: Yes"]
        Qwen3Embedding8B["Qwen3-Embedding-8B<br/>36 layers, 4096 dim<br/>MRL Support: Yes"]
    end
    
    subgraph "Qwen3RerankingModels" ["Qwen3 Reranking Models"]
        Qwen3Reranker06B["Qwen3-Reranker-0.6B<br/>28 layers<br/>Instruction Aware: Yes"]
        Qwen3Reranker4B["Qwen3-Reranker-4B<br/>36 layers<br/>Instruction Aware: Yes"]
        Qwen3Reranker8B["Qwen3-Reranker-8B<br/>36 layers<br/>Instruction Aware: Yes"]
    end
    
    subgraph "CoreFunctions" ["Core Processing Functions"]
        last_token_pool["last_token_pool()<br/>Extract final embeddings"]
        get_detailed_instruct["get_detailed_instruct()<br/>Format task instructions"]
        format_instruction["format_instruction()<br/>Reranker input formatting"]
        compute_logits["compute_logits()<br/>Score computation"]
    end
    
    subgraph "TransformersAPI" ["Transformers Integration"]
        AutoModel["AutoModel.from_pretrained()"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        AutoModelForCausalLM["AutoModelForCausalLM.from_pretrained()"]
    end
    
    Qwen3Embedding06B --> AutoModel
    Qwen3Embedding4B --> AutoModel
    Qwen3Embedding8B --> AutoModel
    Qwen3Reranker06B --> AutoModelForCausalLM
    Qwen3Reranker4B --> AutoModelForCausalLM
    Qwen3Reranker8B --> AutoModelForCausalLM
    
    AutoModel --> last_token_pool
    AutoModel --> get_detailed_instruct
    AutoModelForCausalLM --> format_instruction
    AutoModelForCausalLM --> compute_logits
    
    AutoModel --> AutoTokenizer
    AutoModelForCausalLM --> AutoTokenizer
```

**Model Capabilities:**
- **Sequence Length**: 32K tokens across all model sizes
- **Multilingual Support**: 100+ languages including programming languages
- **Instruction Awareness**: All models support task-specific instruction prompts
- **MRL Support**: Embedding models support custom output dimensions
- **Flash Attention**: Optional `flash_attention_2` implementation for acceleration

Sources: [README.md:24-38](), [README.md:97-116](), [README.md:155-188]()

## Repository Structure and Evaluation Pipeline

```mermaid
graph TB
    subgraph "RepositoryRoot" ["Repository Root"]
        README_md["README.md<br/>Main documentation"]
        gitattributes[".gitattributes<br/>Git LFS configuration"]
    end
    
    subgraph "EvaluationDirectory" ["evaluation/"]
        run_mteb_sh["run_mteb.sh<br/>Embedding evaluation script"]
        run_mteb_reranking_sh["run_mteb_reranking.sh<br/>Reranking evaluation script"]
        summary_py["summary.py<br/>Results aggregation"]
        
        subgraph "MTEBData" ["mtebdata/"]
            BelebeleRetrieval["BelebeleRetrieval/<br/>Multilingual retrieval datasets"]
            
            subgraph "LanguagePairs" ["Language Pair Datasets"]
                afr_Latn_afr_Latn["afr_Latn-afr_Latn/<br/>Afrikaans monolingual"]
                acm_Arab_eng_Latn["acm_Arab-eng_Latn/<br/>Arabic to English"]
                test_corpus_json["test_corpus.json<br/>Document collection"]
                test_queries_json["test_queries.json<br/>Query collection"]
                test_relevant_docs_json["test_relevant_docs.json<br/>Relevance judgments"]
            end
        end
    end
    
    subgraph "GitLFSManagement" ["Git LFS Management"]
        LFSTracking["*.json, *.jsonl files<br/>Automatically tracked"]
        LFSStorage["Remote LFS storage<br/>Large dataset files"]
    end
    
    subgraph "EvaluationFlow" ["Evaluation Workflow"]
        MTEBFramework["MTEB Framework Integration"]
        ResultsGeneration["Performance metrics generation"]
    end
    
    README_md --> run_mteb_sh
    gitattributes --> LFSTracking
    LFSTracking --> LFSStorage
    LFSStorage --> BelebeleRetrieval
    
    run_mteb_sh --> MTEBFramework
    run_mteb_reranking_sh --> MTEBFramework
    MTEBFramework --> BelebeleRetrieval
    BelebeleRetrieval --> afr_Latn_afr_Latn
    BelebeleRetrieval --> acm_Arab_eng_Latn
    
    afr_Latn_afr_Latn --> test_corpus_json
    afr_Latn_afr_Latn --> test_queries_json
    afr_Latn_afr_Latn --> test_relevant_docs_json
    
    MTEBFramework --> ResultsGeneration
    ResultsGeneration --> summary_py
```

**Key Infrastructure Components:**
- **Git LFS Configuration**: Automatic tracking of `*.json` and `*.jsonl` files in `.gitattributes`
- **Evaluation Scripts**: Modular execution via `run_mteb.sh` and `run_mteb_reranking.sh`
- **Dataset Organization**: Structured multilingual datasets under `evaluation/mtebdata/BelebeleRetrieval/`
- **Results Processing**: Automated aggregation through `summary.py`

Sources: [README.md:284-287](), File structure analysis

## Key Features and Capabilities

| Feature | Embedding Models | Reranking Models | Implementation |
|---------|------------------|------------------|----------------|
| **Instruction Awareness** | Yes | Yes | `get_detailed_instruct()`, `format_instruction()` |
| **MRL Support** | Yes | No | Custom embedding dimensions |
| **Sequence Length** | 32K | 32K | Unified across all models |
| **Multilingual** | 100+ languages | 100+ languages | Built-in language support |
| **Flash Attention** | Optional | Optional | `attn_implementation="flash_attention_2"` |
| **Framework Support** | Transformers, vLLM | Transformers, vLLM | Multiple inference backends |

**Primary Use Cases:**
- Text retrieval and semantic search
- Code retrieval and documentation matching  
- Text classification and clustering
- Cross-lingual information retrieval
- Bitext mining and parallel text identification

Sources: [README.md:15-21](), [README.md:100-101](), [README.md:158-159]()

## Performance and Evaluation Results

The repository includes comprehensive benchmarking results across multiple evaluation frameworks:

**MTEB Multilingual Performance:**
- `Qwen3-Embedding-8B`: **70.58** mean score (Rank #1 on leaderboard)
- `Qwen3-Embedding-4B`: **69.45** mean score  
- `Qwen3-Embedding-0.6B`: **64.33** mean score

**Reranking Performance:**
- `Qwen3-Reranker-4B`: **69.76** MTEB-R score
- `Qwen3-Reranker-8B`: **69.02** MTEB-R score
- `Qwen3-Reranker-0.6B`: **65.80** MTEB-R score

The evaluation methodology leverages the MTEB (Massive Text Embedding Benchmark) framework with custom multilingual datasets provided through the `BelebeleRetrieval` task implementation.

Sources: [README.md:288-349]()

## Integration and Usage Patterns

The repository provides production-ready integration examples for both Transformers and vLLM frameworks:

**Core Processing Functions:**
- `last_token_pool()`: Extracts final token embeddings with attention mask handling
- `get_detailed_instruct()`: Formats task-specific instructions for embedding queries  
- `format_instruction()`: Structures input for reranking model processing
- `compute_logits()`: Computes relevance scores from model outputs

**Key Implementation Details:**
- Embedding models use `<|endoftext|>` token for sequence termination
- Reranking models employ binary classification with `"yes"`/`"no"` token scoring
- Both model types support custom instruction prompts for task adaptation
- vLLM integration includes prefix caching and memory optimization settings

Sources: [README.md:47-282]()

---

