<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-VL-Embedding · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This document provides an architectural overview of the Qwen3-VL-Embedding repository, a multimodal embedding and reranking system designed for information retrieval tasks involving text, images, videos, and visual documents. The system consists of three model types (embedding, reranking, and generation), two inference backends (Transformers and vLLM), and a comprehensive distributed evaluation framework supporting 78+ datasets.

For detailed usage instructions with code examples, see [Getting Started](#2). For technical details about model architectures and training, see [Model Architecture](#3). For evaluation procedures and benchmark reproduction, see [Evaluation and Benchmarks](#5).

**Sources:** [README.md:1-421](), [examples/embedding.ipynb:1-100]()

## System Architecture

The following diagram illustrates the complete system architecture, showing how natural language concepts map to concrete code entities:

```mermaid
graph TB
    subgraph "Model Classes [src/models/]"
        EMB["Qwen3VLEmbedder<br/>qwen3_vl_embedding.py"]
        RRK["Qwen3VLReranker<br/>qwen3_vl_reranker.py"]
        VLM["Qwen3VLForConditionalGeneration<br/>(Transformers library)"]
    end
    
    subgraph "Inference Interfaces"
        TRANS["process() method<br/>Standard PyTorch forward"]
        VLLM["LLM.embed() / LLM.classify()<br/>vLLM backend"]
    end
    
    subgraph "Evaluation Framework [src/evaluation/mmeb_v2/]"
        EVAL_PY["eval_embedding.py<br/>eval_reranker.py"]
        MMEB_MODEL["MMEBEmbeddingModel<br/>models.py"]
        REGISTRY["AutoEvalPairDataset<br/>data/datasets/base_eval_dataset.py"]
        COLLATOR["MultimodalEvalDataCollator<br/>data/collator.py"]
        METRICS["RankingMetrics<br/>utils/eval_utils/metrics.py"]
    end
    
    subgraph "Dataset Loaders [data/datasets/]"
        IMG["image_cls_dataset.py<br/>image_qa_dataset.py<br/>image_i2i_dataset.py"]
        VID["activitynetqa_dataset.py<br/>didemo_dataset.py<br/>moment_retrieval_datasets.py"]
        DOC["visdoc datasets<br/>(24 loaders)"]
    end
    
    subgraph "Configuration & Scripts"
        ARGS["ModelArguments<br/>DataArguments<br/>EvalArguments"]
        SHELL["eval_embedding.sh<br/>eval_reranker.sh"]
        DATA_DL["download_data.sh"]
    end
    
    EMB --> TRANS
    EMB --> VLLM
    RRK --> TRANS
    RRK --> VLLM
    
    EVAL_PY --> MMEB_MODEL
    EVAL_PY --> REGISTRY
    EVAL_PY --> COLLATOR
    EVAL_PY --> METRICS
    
    MMEB_MODEL --> EMB
    
    REGISTRY --> IMG
    REGISTRY --> VID
    REGISTRY --> DOC
    
    SHELL --> EVAL_PY
    DATA_DL --> IMG
    DATA_DL --> VID
    
    ARGS --> EVAL_PY
```

**Sources:** [src/models/qwen3_vl_embedding.py:1-400](), [src/models/qwen3_vl_reranker.py:1-350](), [src/evaluation/mmeb_v2/eval_embedding.py:1-391](), [src/evaluation/mmeb_v2/models.py:1-150]()

## Core Model Types

The system provides three distinct model types, each serving a specific role in the multimodal retrieval pipeline:

| Model Type | Class Name | Architecture | Input | Output | Key Methods |
|------------|-----------|--------------|-------|--------|-------------|
| **Embedding** | `Qwen3VLEmbedder` | Dual-tower | Single or mixed modalities | Semantic vector (2048/4096-dim) | `process()`, `encode()` |
| **Reranker** | `Qwen3VLReranker` | Single-tower | Query-document pairs | Relevance score (0-1) | `process()`, `predict_prob()` |
| **Generator** | `Qwen3VLForConditionalGeneration` | Transformer decoder | Multimodal context | Natural language text | `generate()` |

### Model Variants

Both embedding and reranker models are available in two sizes:

| Variant | Parameters | Layers | Embedding Dimension | Context Length | LoRA Config |
|---------|-----------|--------|-------------------|----------------|-------------|
| 2B | 2 billion | 28 | 2048 | 32K tokens | rank=32, alpha=32 |
| 8B | 8 billion | 36 | 4096 | 32K tokens | rank=32, alpha=32 |

**LoRA Target Modules:** `q_proj`, `v_proj`, `k_proj`, `up_proj`, `down_proj`, `gate_proj`

**Sources:** [README.md:59-98](), [src/models/qwen3_vl_embedding.py:30-100](), [src/models/qwen3_vl_reranker.py:30-100]()

## Inference Architecture

The system supports two distinct inference backends, each optimized for different deployment scenarios:

```mermaid
graph LR
    subgraph "Transformers Path"
        T_INIT["Qwen3VLEmbedder() or<br/>Qwen3VLReranker()"]
        T_PROC["process(inputs)<br/>Custom preprocessing"]
        T_MODEL["model.forward()<br/>Hugging Face interface"]
        T_POST["Pooling layer / Classification head<br/>Custom postprocessing"]
        
        T_INIT --> T_PROC
        T_PROC --> T_MODEL
        T_MODEL --> T_POST
    end
    
    subgraph "vLLM Path"
        V_INIT["LLM(model_name,<br/>runner='pooling' or<br/>hf_overrides for reranker)"]
        V_PREP["prepare_vllm_inputs()<br/>format_vllm_input()"]
        V_METHOD["llm.embed() or<br/>llm.classify()"]
        V_OUT["EmbeddingOutput or<br/>ClassificationOutput"]
        
        V_INIT --> V_PREP
        V_PREP --> V_METHOD
        V_METHOD --> V_OUT
    end
    
    CONFIG["Common Config:<br/>torch_dtype=bfloat16<br/>attn_implementation=flash_attention_2<br/>max_length=8192"]
    
    CONFIG --> T_INIT
    CONFIG --> V_INIT
```

### Backend Comparison

| Feature | Transformers Backend | vLLM Backend |
|---------|---------------------|--------------|
| **Entry Point** | `Qwen3VLEmbedder.process()` | `LLM.embed()` / `LLM.classify()` |
| **Use Case** | Development, custom logic | Production, high throughput |
| **Optimization** | Standard PyTorch | PagedAttention, batch optimization |
| **Flexibility** | Full model control | Optimized inference only |
| **Memory** | Standard | Memory efficient |

**Sources:** [examples/embedding.ipynb:86-100](), [examples/embedding_vllm.ipynb:1-100](), [README.md:152-230]()

## Evaluation Framework (MMEB_v2)

The evaluation system is a sophisticated distributed framework capable of evaluating models across 78 datasets spanning image, video, and visual document tasks. The following diagram shows the execution flow with specific code entities:

```mermaid
graph TB
    subgraph "Orchestration [scripts/evaluation/mmeb_v2/]"
        SHELL_EMB["eval_embedding.sh<br/>Multi-node DDP launcher"]
        SHELL_RRK["eval_reranker.sh<br/>Multi-node DDP launcher"]
    end
    
    subgraph "Execution [src/evaluation/mmeb_v2/]"
        TORCHRUN["torchrun<br/>DDP initialization"]
        EVAL_EMB["eval_embedding.py<br/>main() function"]
        ENCODE["encode_embeddings()<br/>line 40-106"]
    end
    
    subgraph "Model Wrapper"
        MMEB["MMEBEmbeddingModel<br/>DDP-aware wrapper"]
        ENCODE_INPUT["encode_input()<br/>Returns [Batch, Dim]"]
        COMPUTE_SIM["compute_similarity()<br/>Matmul + normalization"]
    end
    
    subgraph "Data Pipeline"
        PARSER["HfArgumentParser<br/>ModelArguments, DataArguments, EvalArguments"]
        YAML["dataset_config.yaml<br/>image.yaml, video.yaml, visdoc.yaml"]
        AUTO_DATASET["AutoEvalPairDataset.instantiate()<br/>Factory pattern"]
        COLLATOR_CLASS["MultimodalEvalDataCollator<br/>encode_side='qry' or 'cand'"]
        DATALOADER["torch.utils.data.DataLoader<br/>DDP sharding"]
    end
    
    subgraph "Output [encode_output_path/]"
        QRY_EMB["{dataset_name}_qry<br/>Pickle: numpy array"]
        CAND_EMB["{dataset_name}_tgt<br/>Pickle: dict{id: embedding}"]
        INFO["{dataset_name}_info.jsonl<br/>Ground truth metadata"]
        SCORES["{dataset_name}_score.json<br/>RankingMetrics output"]
        PRED["{dataset_name}_pred.jsonl<br/>Complete rankings"]
    end
    
    SHELL_EMB --> TORCHRUN
    SHELL_RRK --> TORCHRUN
    TORCHRUN --> EVAL_EMB
    
    EVAL_EMB --> PARSER
    PARSER --> YAML
    YAML --> AUTO_DATASET
    AUTO_DATASET --> COLLATOR_CLASS
    COLLATOR_CLASS --> DATALOADER
    
    EVAL_EMB --> MMEB
    MMEB --> ENCODE_INPUT
    MMEB --> COMPUTE_SIM
    
    DATALOADER --> ENCODE
    MMEB --> ENCODE
    
    ENCODE --> QRY_EMB
    ENCODE --> CAND_EMB
    ENCODE --> INFO
    
    COMPUTE_SIM --> SCORES
    COMPUTE_SIM --> PRED
```

### Key Components

**1. Distributed Encoding** ([eval_embedding.py:40-106]())
- Function: `encode_embeddings(model, loader, encode_side, full_dataset_len)`
- Uses `torch.distributed.all_gather()` for DDP synchronization
- Returns embeddings only on rank 0 after gathering from all processes
- Handles padding removal to match original dataset size

**2. Dataset Registry** ([data/datasets/base_eval_dataset.py:1-200]())
- `AutoEvalPairDataset.instantiate()` factory method
- Automatic dataset type detection based on task configuration
- 78+ dataset loaders registered via decorator pattern
- Returns tuple: `(query_dataset, candidate_corpus)`

**3. Evaluation Metrics** ([utils/eval_utils/metrics.py:1-150]())
- `RankingMetrics` class supports: hit@k, ndcg@k, precision@k, recall@k, f1@k, map@k, mrr@k
- Configurable via `metrics` field in dataset YAML
- Outputs JSON format with all computed metrics

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:1-391](), [src/evaluation/mmeb_v2/models.py:1-150](), [src/evaluation/mmeb_v2/data/datasets/base_eval_dataset.py:1-200]()

## Key Capabilities

The system provides the following technical capabilities:

### Multimodal Input Processing

The models handle diverse input types through a unified dictionary-based interface:

| Input Type | Dictionary Key | Supported Formats | Example |
|------------|---------------|-------------------|---------|
| Text | `"text"` | String or List[str] | `{"text": "query string"}` |
| Image | `"image"` | Path, URL, PIL.Image, List[any] | `{"image": "/path/to/img.jpg"}` |
| Video | `"video"` | Path, URL, frame sequence, List[any] | `{"video": "/path/to/vid.mp4"}` |
| Mixed | Multiple keys | Any combination | `{"text": "...", "image": "..."}` |
| Instruction | `"instruction"` | String (optional) | `{"instruction": "Classify..."}` |

**Video Sampling Parameters:**
- `fps`: Frame sampling rate (default: 1.0)
- `max_frames`: Maximum frames to extract (default: 64)
- `total_pixels`: Maximum total pixels for videos (7,864,320 default)

**Sources:** [README.md:231-290](), [examples/embedding.ipynb:172-184]()

### Matryoshka Representation Learning (MRL)

The embedding models support flexible output dimensions through MRL:

- **2B Model:** 256, 512, 768, 1024, 1536, 2048 dimensions
- **8B Model:** 256, 512, 768, 1024, 1536, 2048, 3072, 4096 dimensions
- Truncate embedding vectors to desired size without retraining
- Enables memory-efficiency tradeoffs at deployment time

**Sources:** [README.md:50-56]()

### Two-Stage Retrieval Pipeline

The canonical usage pattern combines both model types for optimal retrieval:

```mermaid
graph LR
    QUERY["User Query<br/>(multimodal)"]
    CORPUS["Document Corpus<br/>(millions of items)"]
    
    subgraph "Stage 1: Dense Retrieval"
        EMBED_QRY["Qwen3VLEmbedder.process(query)<br/>Returns: [1, D]"]
        EMBED_CORPUS["Qwen3VLEmbedder.process(corpus)<br/>Returns: [N, D]"]
        SIMILARITY["Cosine similarity<br/>embeddings @ embeddings.T"]
        TOPK["Top-K candidates<br/>(K=100 typical)"]
    end
    
    subgraph "Stage 2: Precise Reranking"
        RERANK_INPUT["Build query-doc pairs<br/>for each candidate"]
        RERANK["Qwen3VLReranker.process()<br/>Cross-attention scoring"]
        FINAL["Final ranked results<br/>Sorted by relevance score"]
    end
    
    subgraph "Stage 3: Generation (Optional)"
        GEN["Qwen3VL-2B-Instruct.generate()<br/>Top documents as context"]
        ANSWER["Natural language answer"]
    end
    
    QUERY --> EMBED_QRY
    CORPUS --> EMBED_CORPUS
    EMBED_QRY --> SIMILARITY
    EMBED_CORPUS --> SIMILARITY
    SIMILARITY --> TOPK
    
    TOPK --> RERANK_INPUT
    QUERY --> RERANK_INPUT
    RERANK_INPUT --> RERANK
    RERANK --> FINAL
    
    FINAL --> GEN
    QUERY --> GEN
    GEN --> ANSWER
```

**Implementation Example:** [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582]() demonstrates the complete pipeline with PDF document processing, embedding generation, retrieval, reranking, and answer generation.

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582](), [README.md:36-48]()

## Data Infrastructure

The system includes comprehensive data management tools for evaluation:

### Dataset Download Script

**Location:** [data/evaluation/mmeb_v2/download_data.sh:1-100]()

Downloads MMEB_v2 datasets from Hugging Face Hub:
- **Image tasks:** MMEB content (`TIGER-Lab/MMEB-V2`)
- **Video tasks:** Frame-extracted clips in subdirectories
- **Visual document tasks:** Document images

### Dataset Organization

Evaluation data follows this directory structure:

```
data/evaluation/mmeb_v2/
├── image-tasks/           # Image classification, QA, retrieval
├── video-tasks/
│   ├── frames/           # Extracted video frames
│   │   ├── video_cls/
│   │   ├── video_ret/
│   │   ├── video_mret/
│   │   └── video_qa/
└── visdoc-tasks/         # Visual document images
```

### Configuration Files

YAML configuration files define task-specific parameters:

```yaml
# Example: image.yaml
dataset_name:
  dataset_type: "image_cls"           # Dataset loader type
  data_path: "image-tasks/..."        # Relative to data_basedir
  image_root: "image-tasks/images/"
  eval_type: "global"                 # "global" or "local" ranking
  metrics: ["hit", "ndcg", "precision", "recall"]
```

**Sources:** [data/evaluation/mmeb_v2/download_data.sh:1-100](), [src/evaluation/mmeb_v2/eval_embedding.py:159-203]()

## Benchmark Performance

The models achieve state-of-the-art results across multiple benchmarks:

### MMEB-V2 Results (Embedding Model)

| Model | Size | Image Overall | Video Overall | VisDoc Overall | All Tasks (78) |
|-------|------|---------------|---------------|----------------|----------------|
| Qwen3-VL-Embedding-2B | 2B | 75.0 | 61.9 | 79.2 | 73.2 |
| Qwen3-VL-Embedding-8B | 8B | **80.1** | **67.1** | **82.4** | **77.8** |

### Reranker Performance (MMEB-V2 Retrieval)

| Model | Size | Image | Video | VisDoc | Average |
|-------|------|-------|-------|--------|---------|
| Qwen3-VL-Embedding-2B (baseline) | 2B | 74.8 | 53.6 | 79.2 | 73.4 |
| Qwen3-VL-Reranker-2B | 2B | 74.0 | 53.2 | 83.2 | 75.2 |
| Qwen3-VL-Reranker-8B | 8B | **78.2** | **61.0** | **85.8** | **79.2** |

**Reproducing Results:** See [Evaluation and Benchmarks](#5) for step-by-step instructions using [scripts/evaluation/mmeb_v2/eval_embedding.sh:1-50]() and [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-50]().

**Sources:** [README.md:324-377]()

## Example Use Cases

### Basic Embedding Generation

Demonstrated in [examples/embedding.ipynb:1-900](), covering:
- Text classification (AG News dataset)
- Text QA (SQuAD dataset)  
- Text retrieval (MS MARCO dataset)
- Image classification (CIFAR-10 dataset)
- Image QA (VQAv2 dataset)
- Image retrieval (MS COCO dataset)

### Multimodal RAG Pipeline

Complete end-to-end pipeline in [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582]():
1. **PDF Processing** ([line 174-183]()): Convert PDF to images using `pdf2image.convert_from_path()`
2. **Embedding** ([line 244-262]()): Encode documents and queries with `Qwen3VLEmbedder`
3. **Retrieval** ([line 293-318]()): Compute similarity scores and rank candidates
4. **Reranking** ([line 382-412]()): Apply `Qwen3VLReranker` for precision
5. **Generation** ([line 490-545]()): Use `Qwen3VLForConditionalGeneration` for answer synthesis

### vLLM High-Throughput Inference

Optimized batch processing examples:
- [examples/embedding_vllm.ipynb:1-300](): Embedding generation with `LLM.embed()`
- [examples/reranker_vllm.ipynb:1-300](): Classification with `LLM.classify()`

**Sources:** [examples/embedding.ipynb:1-900](), [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582](), [examples/embedding_vllm.ipynb:1-300]()

---

