# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Qwen3-VL-Embedding system, including the three model types (embedding, reranking, and generative VLM), the two inference backends (Transformers and vLLM), and the evaluation framework. This page focuses on how the major components interact and the technical design decisions that enable multimodal retrieval and ranking.

For specific model architecture details, see [Model Architecture](#3). For usage instructions and examples, see [Usage Guide](#4). For evaluation procedures, see [Evaluation and Benchmarks](#5).

## Core Model Components

The system provides three distinct model types, each serving a specific role in the multimodal retrieval pipeline. All models are built on the Qwen3-VL foundation but differ in their architectural patterns and training objectives.

```mermaid
graph TB
    subgraph "Embedding Model (Dual-Tower)"
        EMB_CLASS["Qwen3VLEmbedder<br/>src/models/qwen3_vl_embedding.py"]
        EMB_BASE["Qwen3VLForConditionalGeneration<br/>(from transformers)"]
        EMB_PROC["Qwen2VLProcessor"]
        EMB_METHOD["process(inputs) → embeddings"]
        EMB_POOL["Pooling: EOS token<br/>last hidden state"]
        
        EMB_CLASS --> EMB_BASE
        EMB_CLASS --> EMB_PROC
        EMB_CLASS --> EMB_METHOD
        EMB_METHOD --> EMB_POOL
    end
    
    subgraph "Reranker Model (Single-Tower)"
        RRK_CLASS["Qwen3VLReranker<br/>src/models/qwen3_vl_reranker.py"]
        RRK_BASE["Qwen3VLForConditionalGeneration<br/>(from transformers)"]
        RRK_PROC["Qwen2VLProcessor"]
        RRK_METHOD["process(inputs) → scores"]
        RRK_SCORE["Score: P(yes) vs P(no)<br/>token probabilities"]
        
        RRK_CLASS --> RRK_BASE
        RRK_CLASS --> RRK_PROC
        RRK_CLASS --> RRK_METHOD
        RRK_METHOD --> RRK_SCORE
    end
    
    subgraph "Generative VLM"
        VLM_CLASS["Qwen3VLForConditionalGeneration<br/>(standard transformers)"]
        VLM_PROC["AutoProcessor"]
        VLM_METHOD["generate() → text"]
        
        VLM_CLASS --> VLM_PROC
        VLM_CLASS --> VLM_METHOD
    end
    
    subgraph "Model Variants"
        VARIANTS["2B: 28 layers, 2048 dim<br/>8B: 36 layers, 4096 dim<br/>LoRA: rank=32, alpha=32"]
    end
    
    EMB_CLASS -.-> VARIANTS
    RRK_CLASS -.-> VARIANTS
```

**Qwen3VLEmbedder**: The dual-tower embedding model independently encodes queries and documents into a unified semantic space. The architecture extracts the EOS token's hidden state from the final layer as the semantic representation. This design enables efficient large-scale retrieval through pre-computed document embeddings.

**Qwen3VLReranker**: The single-tower reranker processes query-document pairs jointly, enabling cross-attention between modalities. Relevance is determined by comparing the generation probabilities of special tokens `yes` and `no`, providing fine-grained relevance scores.

**Qwen3VLForConditionalGeneration**: The standard generative VLM from the transformers library, used for answer generation in RAG pipelines. It processes multimodal inputs and generates natural language responses.

**Sources:** [README.md:59-99](), [README.md:129-151]()

## Inference Backend Architecture

The system supports two inference backends with different performance characteristics and API patterns. The choice of backend affects throughput, memory usage, and code structure.

```mermaid
graph LR
    subgraph "Transformers Backend"
        T_IMPORT["from src.models.qwen3_vl_embedding<br/>import Qwen3VLEmbedder"]
        T_INIT["Qwen3VLEmbedder(model_name_or_path,<br/>normalize, instruction,<br/>attn_implementation)"]
        T_PROCESS["embedder.process(inputs)<br/>→ torch.Tensor[N, D]"]
        T_INPUT["Input: List[Dict]<br/>{'text': str, 'image': str/PIL,<br/>'video': str/List[PIL]}"]
        
        T_IMPORT --> T_INIT
        T_INIT --> T_PROCESS
        T_INPUT --> T_PROCESS
    end
    
    subgraph "vLLM Backend"
        V_IMPORT["from vllm import LLM"]
        V_INIT["LLM(model, runner='pooling',<br/>hf_overrides={'runner': ...})"]
        V_PREP["prepare_vllm_inputs()<br/>format_vllm_input()"]
        V_METHOD["llm.embed() or llm.classify()"]
        V_OUTPUT["EmbeddingOutput or<br/>ClassificationOutput"]
        
        V_IMPORT --> V_INIT
        V_INIT --> V_PREP
        V_PREP --> V_METHOD
        V_METHOD --> V_OUTPUT
    end
    
    subgraph "Common Configuration"
        CONFIG["torch_dtype=bfloat16<br/>attn_implementation='flash_attention_2'<br/>max_length=8192<br/>normalize=True"]
    end
    
    CONFIG --> T_INIT
    CONFIG --> V_INIT
```

**Transformers Path**: Uses custom wrapper classes ([src/models/qwen3_vl_embedding.py]()) that extend the base Qwen3VL model. The `process` method handles multimodal input preprocessing, model inference, and pooling/scoring operations. This path offers full control and is suitable for development and custom extensions.

**vLLM Path**: Leverages the vLLM inference engine for high-throughput production deployments. Requires vLLM >= 0.14.0 and uses specialized input preparation functions ([examples/embedding_vllm.ipynb]()). The vLLM backend provides PagedAttention and batch optimization for efficient serving.

**Key Differences**:
- Transformers: `model.process(inputs)` → direct tensor output
- vLLM: `prepare_vllm_inputs()` → `llm.embed()` → structured output objects
- Transformers: Standard PyTorch forward pass
- vLLM: Optimized kernel operations with memory management

**Sources:** [README.md:152-230](), [examples/embedding.ipynb:86-100]()

## Evaluation Framework Architecture

The MMEB_v2 evaluation framework implements a distributed pipeline for assessing model performance across 78 datasets. The architecture uses PyTorch DDP for distributed encoding and supports both global and local retrieval evaluation.

```mermaid
graph TB
    subgraph "Orchestration Layer"
        SHELL["scripts/evaluation/mmeb_v2/<br/>eval_embedding.sh"]
        TORCHRUN["torchrun --nproc_per_node=N"]
    end
    
    subgraph "Main Evaluation Script"
        EVAL_PY["src/evaluation/mmeb_v2/<br/>eval_embedding.py::main()"]
        ARGS_PARSER["HfArgumentParser<br/>ModelArguments<br/>DataArguments<br/>EvalArguments"]
        MODEL_LOAD["MMEBEmbeddingModel.load()"]
        
        EVAL_PY --> ARGS_PARSER
        EVAL_PY --> MODEL_LOAD
    end
    
    subgraph "Dataset Loading"
        YAML_CONFIG["dataset_config.yaml<br/>(image.yaml, video.yaml, visdoc.yaml)"]
        AUTO_DATASET["AutoEvalPairDataset.instantiate()"]
        SPLIT_DDP["split_dataset_by_node()<br/>pad_dataset_to_divisible()"]
        COLLATOR["MultimodalEvalDataCollator"]
        DATALOADER["DataLoader<br/>(shuffle=False, DDP-aware)"]
        
        YAML_CONFIG --> AUTO_DATASET
        AUTO_DATASET --> SPLIT_DDP
        SPLIT_DDP --> COLLATOR
        COLLATOR --> DATALOADER
    end
    
    subgraph "Encoding Pipeline"
        ENCODE_FN["encode_embeddings()<br/>eval_embedding.py:40-106"]
        QRY_ENCODE["Query Encoding<br/>encode_side='qry'"]
        CAND_ENCODE["Candidate Encoding<br/>encode_side='cand'"]
        GATHER["dist.all_gather()<br/>dist.all_gather_object()"]
        SAVE_PKL["pickle.dump()<br/>{dataset}_qry, {dataset}_tgt"]
        
        ENCODE_FN --> QRY_ENCODE
        ENCODE_FN --> CAND_ENCODE
        QRY_ENCODE --> GATHER
        CAND_ENCODE --> GATHER
        GATHER --> SAVE_PKL
    end
    
    subgraph "Scoring Pipeline (Rank 0)"
        LOAD_EMB["Load pickled embeddings"]
        SIMILARITY["compute_similarity()<br/>qry_tensor @ cand_tensor.T"]
        RANK["torch.sort(scores, descending=True)"]
        METRICS["RankingMetrics.evaluate()<br/>hit, ndcg, precision, recall, mrr"]
        SAVE_RESULTS["score.json, pred.jsonl"]
        
        LOAD_EMB --> SIMILARITY
        SIMILARITY --> RANK
        RANK --> METRICS
        METRICS --> SAVE_RESULTS
    end
    
    SHELL --> TORCHRUN
    TORCHRUN --> EVAL_PY
    DATALOADER --> ENCODE_FN
    SAVE_PKL --> LOAD_EMB
```

**Distributed Encoding**: The `encode_embeddings` function ([src/evaluation/mmeb_v2/eval_embedding.py:40-106]()) handles DDP synchronization. Each rank processes a shard of the data, then uses `dist.all_gather()` to collect embeddings across all processes. The master rank (rank 0) truncates padding and persists results.

**Dataset Registry**: The `AutoEvalPairDataset` class ([src/evaluation/mmeb_v2/data/datasets/base_eval_dataset.py]()) implements a registry pattern for instantiating task-specific dataset loaders. Each loader returns `(query_input, cand_input, dataset_infos)` tuples.

**Evaluation Modes**:
- **Global Retrieval** (`eval_type="global"`): Ranks queries against all candidates in the corpus using a single similarity matrix computation
- **Local Ranking** (`eval_type="local"`): Ranks queries against task-specific candidate sets, processing each query independently

**Output Artifacts**:
- `{dataset}_qry`: Query embeddings (numpy array, pickled)
- `{dataset}_tgt`: Candidate embeddings (dict mapping IDs to vectors, pickled)
- `{dataset}_info.jsonl`: Ground truth metadata (JSONL format)
- `{dataset}_score.json`: Computed metrics
- `{dataset}_pred.jsonl`: Complete ranking predictions

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:1-391](), [README.md:378-408]()

## Dataset Processing Pipeline

The data pipeline transforms raw multimodal content into model-ready inputs through a series of preprocessing and collation steps. The system handles images, videos, and text with modality-specific processing.

```mermaid
graph TB
    subgraph "Raw Data Sources"
        HF_DATA["Hugging Face Hub<br/>TIGER-Lab/MMEB-V2"]
        LOCAL_JSON["Local JSON files"]
        DOWNLOAD["data/evaluation/mmeb_v2/<br/>download_data.sh"]
    end
    
    subgraph "Task-Specific Loaders"
        IMAGE_CLS["image_cls_dataset"]
        IMAGE_QA["image_qa_dataset"]
        VIDEO_QA["activitynetqa_dataset"]
        VIDEO_RET["didemo_dataset"]
        LOADER_DECORATOR["@add_metainfo_hook<br/>data_prepare()"]
        
        LOADER_DECORATOR --> IMAGE_CLS
        LOADER_DECORATOR --> IMAGE_QA
        LOADER_DECORATOR --> VIDEO_QA
        LOADER_DECORATOR --> VIDEO_RET
    end
    
    subgraph "Preprocessing Utilities"
        FRAME_EXTRACT["save_frames()<br/>process_video_frames()"]
        PATH_RESOLVE["os.path.join(image_root, path)"]
        INST_CLEAN["Remove placeholders<br/>Format instructions"]
    end
    
    subgraph "Structured Output"
        QUERY_INPUT["query_input:<br/>{text, image, video, instruction}"]
        CAND_INPUT["cand_input:<br/>List of candidate dicts"]
        META_INFO["dataset_infos:<br/>{cand_names, label_name, rel_scores}"]
    end
    
    subgraph "Batch Preparation"
        COLLATOR_CLASS["MultimodalEvalDataCollator<br/>src/evaluation/mmeb_v2/data/collator.py"]
        ENCODE_SIDE["__init__(encode_side='qry'/'cand')"]
        CALL_METHOD["__call__(examples)<br/>→ batch tensors + metadata"]
        PROCESSOR["Qwen2VLProcessor<br/>tokenization, image processing"]
        
        COLLATOR_CLASS --> ENCODE_SIDE
        ENCODE_SIDE --> CALL_METHOD
        CALL_METHOD --> PROCESSOR
    end
    
    HF_DATA --> DOWNLOAD
    LOCAL_JSON --> DOWNLOAD
    DOWNLOAD --> IMAGE_CLS
    DOWNLOAD --> VIDEO_QA
    
    FRAME_EXTRACT --> VIDEO_QA
    PATH_RESOLVE --> IMAGE_CLS
    INST_CLEAN --> QUERY_INPUT
    
    IMAGE_CLS --> QUERY_INPUT
    IMAGE_QA --> QUERY_INPUT
    VIDEO_QA --> QUERY_INPUT
    
    QUERY_INPUT --> COLLATOR_CLASS
    CAND_INPUT --> COLLATOR_CLASS
    META_INFO --> COLLATOR_CLASS
    
    PROCESSOR --> DATALOADER_OUTPUT["DataLoader yields:<br/>(batch_inputs, dataset_info)"]
```

**Dataset Loaders**: Each task implements a `data_prepare` function decorated with `@add_metainfo_hook`. Loaders handle:
- Video frame extraction using `cv2.VideoCapture`
- Image path resolution relative to `image_root`/`video_root`
- Instruction text formatting and placeholder removal
- Ground truth label collection

**Collation Strategy**: The `MultimodalEvalDataCollator` ([src/evaluation/mmeb_v2/data/collator.py]()) differentiates between query and candidate encoding modes:
- **Query mode**: Includes instruction text, processes one multimodal input per example
- **Candidate mode**: Excludes instruction, may batch multiple candidates per example
- Both modes produce tokenized text, processed images, and vision-language grid information

**Data Flow**:
1. Download script fetches datasets from Hugging Face
2. Loader functions parse JSON and resolve file paths
3. Preprocessing extracts video frames and cleans text
4. Collator batches examples and applies tokenization
5. DataLoader yields `(batch_inputs, metadata)` tuples for encoding

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:183-202](), [examples/embedding.ipynb:118-156]()

## System Integration and Model Loading

The system integrates with external model hubs and manages distributed loading to avoid resource contention in multi-GPU environments.

```mermaid
graph TB
    subgraph "Model Acquisition"
        HF_HUB["Hugging Face Hub<br/>Qwen/Qwen3-VL-Embedding-2B/8B<br/>Qwen/Qwen3-VL-Reranker-2B/8B"]
        MS_HUB["ModelScope<br/>qwen/Qwen3-VL-Embedding-*"]
        HF_CLI["huggingface-cli download"]
        MS_CLI["modelscope download"]
        
        HF_HUB --> HF_CLI
        MS_HUB --> MS_CLI
    end
    
    subgraph "DDP-Safe Loading Pattern"
        RANK_CHECK["if rank == 0:<br/>  load model"]
        BARRIER["torch.distributed.barrier()"]
        RANK_OTHER["if rank != 0:<br/>  time.sleep(random)<br/>  load from cache"]
        
        RANK_CHECK --> BARRIER
        BARRIER --> RANK_OTHER
    end
    
    subgraph "Model Initialization"
        BASE_MODEL["Qwen3VLForConditionalGeneration<br/>.from_pretrained()"]
        WRAPPER["MMEBEmbeddingModel.load()<br/>or Qwen3VLEmbedder()"]
        DEVICE_MAP["model.to(device, dtype=bfloat16)"]
        EVAL_MODE["model.eval()"]
        
        BASE_MODEL --> WRAPPER
        WRAPPER --> DEVICE_MAP
        DEVICE_MAP --> EVAL_MODE
    end
    
    subgraph "Configuration"
        MODEL_ARGS["ModelArguments:<br/>model_name_or_path<br/>normalize, instruction"]
        DATA_ARGS["DataArguments:<br/>dataset_config, data_basedir<br/>encode_output_path"]
        EVAL_ARGS["EvalArguments:<br/>per_device_eval_batch_size<br/>dataloader_num_workers, device"]
    end
    
    HF_CLI --> RANK_CHECK
    MS_CLI --> RANK_CHECK
    RANK_OTHER --> BASE_MODEL
    
    MODEL_ARGS --> WRAPPER
    DATA_ARGS --> WRAPPER
    EVAL_ARGS --> DEVICE_MAP
```

**DDP-Safe Loading**: To prevent concurrent download conflicts, the evaluation script ([src/evaluation/mmeb_v2/eval_embedding.py:130-156]()) implements a two-phase loading pattern:
1. Rank 0 downloads and initializes the model
2. `torch.distributed.barrier()` ensures rank 0 completes
3. Other ranks load from the cached files with randomized delays

**Configuration Hierarchy**:
- `ModelArguments`: Model selection, normalization, default instruction
- `DataArguments`: Dataset paths, output directories, base directory prefix
- `EvalArguments`: Batch size, worker count, device placement

**Model Wrapper Responsibilities**:
- `MMEBEmbeddingModel.load()`: Wraps base model, adds contrastive learning utilities, DDP support
- `Qwen3VLEmbedder`: User-facing class, implements `process()` method with pooling
- `Qwen3VLReranker`: User-facing class, implements `process()` method with scoring

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:130-158](), [README.md:103-151](), [src/evaluation/mmeb_v2/arguments.py]()

## End-to-End RAG Pipeline

The multimodal RAG pipeline combines all three model types to implement a complete question-answering system over document images.

```mermaid
graph LR
    subgraph "Stage 1: Document Processing"
        PDF["PDF Document"]
        PDF2IMG["pdf2image.convert_from_path()"]
        IMG_SAVE["Save images:<br/>temp_page_*.png"]
        
        PDF --> PDF2IMG
        PDF2IMG --> IMG_SAVE
    end
    
    subgraph "Stage 2: Embedding & Retrieval"
        EMB_INIT["Qwen3VLEmbedder<br/>(2B/8B)"]
        DOC_ENCODE["embedder.process([<br/>  {'image': 'temp_page_0.png'},<br/>  ...<br/>])"]
        QRY_ENCODE["embedder.process([<br/>  {'text': query}<br/>])"]
        RETRIEVE["query_emb @ doc_embs.T<br/>np.argsort(scores)"]
        TOPK["Top-K candidates<br/>(k=3 typical)"]
        
        IMG_SAVE --> DOC_ENCODE
        EMB_INIT --> DOC_ENCODE
        EMB_INIT --> QRY_ENCODE
        DOC_ENCODE --> RETRIEVE
        QRY_ENCODE --> RETRIEVE
        RETRIEVE --> TOPK
    end
    
    subgraph "Stage 3: Reranking"
        RRK_INIT["Qwen3VLReranker<br/>(2B/8B)"]
        RRK_INPUT["{'query': {'text': ...},<br/> 'documents': [<br/>   {'image': page_i}<br/>]}"]
        RRK_PROC["reranker.process()<br/>→ relevance scores"]
        BEST["np.argmax(scores)<br/>→ best_page"]
        
        TOPK --> RRK_INPUT
        RRK_INIT --> RRK_PROC
        RRK_INPUT --> RRK_PROC
        RRK_PROC --> BEST
    end
    
    subgraph "Stage 4: Answer Generation"
        VLM_INIT["Qwen3VLForConditionalGeneration<br/>(2B-Instruct)"]
        VLM_MSG["messages = [{'role': 'user',<br/>'content': [image, text_prompt]}]"]
        VLM_PROC["processor.apply_chat_template()"]
        VLM_GEN["model.generate(max_new_tokens=256)"]
        VLM_DEC["processor.batch_decode()"]
        
        BEST --> VLM_MSG
        VLM_INIT --> VLM_PROC
        VLM_MSG --> VLM_PROC
        VLM_PROC --> VLM_GEN
        VLM_GEN --> VLM_DEC
    end
```

**Implementation**: The complete pipeline is demonstrated in [examples/Qwen3VL_Multimodal_RAG.ipynb]():

1. **PDF to Images** (lines 170-183): Convert PDF pages using `pdf2image.convert_from_path()`, save as PNG files
2. **Embedding** (lines 244-280): Load `Qwen3VLEmbedder`, encode documents and queries, compute cosine similarity
3. **Retrieval** (lines 293-318): Compute `query_emb @ doc_embs.T`, select top-k candidates
4. **Reranking** (lines 382-412): Load `Qwen3VLReranker`, score query-document pairs, select best page
5. **Generation** (lines 490-545): Load `Qwen3VLForConditionalGeneration`, format chat messages, generate answer

**Key Code Patterns**:
- Embedder: `embedder.process([{'text': ..., 'image': ...}])` → `torch.Tensor[N, D]`
- Reranker: `reranker.process({'query': {...}, 'documents': [...]})` → `List[float]`
- VLM: `processor.apply_chat_template()` → `model.generate()` → `processor.batch_decode()`

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582]()

---

# Page: Key Capabilities

# Key Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document summarizes the key capabilities of the Qwen3-VL-Embedding and Qwen3-VL-Reranker system. It provides an overview of the multimodal understanding features, two-stage retrieval architecture, multilingual support, Matryoshka Representation Learning (MRL), and comprehensive evaluation framework covering 78 datasets.

For detailed architectural information, see [System Architecture](#1.1). For model specifications and training details, see [Model Architecture](#3). For usage instructions, see [Usage Guide](#4). For evaluation procedures, see [Evaluation and Benchmarks](#5).

---

## Capability Overview

The system provides seven core capabilities that enable state-of-the-art multimodal information retrieval:

| Capability | Description | Key Components |
|------------|-------------|----------------|
| **Multimodal Understanding** | Process text, images, video, and mixed-modal inputs in a unified framework | `Qwen3VLEmbedder`, `Qwen3VLReranker` |
| **Two-Stage Retrieval** | Efficient recall (dual-tower) + precise reranking (single-tower) | Embedding model, Reranker model |
| **Multilingual Support** | Handle 30+ languages across all modalities | Qwen3-VL base model |
| **Matryoshka Representation Learning** | Flexible embedding dimensions (2048 for 2B, 4096 for 8B) | MRL training, configurable output |
| **Quantization Support** | Efficient deployment with quantized embeddings | `torch_dtype` configuration |
| **Instruction-Aware Processing** | Task-specific optimization via natural language instructions | `instruction` parameter in inputs |
| **Comprehensive Evaluation** | Reproducible benchmarking on 78 datasets | `MMEBEmbeddingModel`, `AutoEvalPairDataset` |

**Sources**: [README.md:42-56](), [README.md:59-99]()

---

## Capability-to-Code Mapping

```mermaid
graph TB
    subgraph "User-Facing Capabilities"
        MM["Multimodal Understanding<br/>text/image/video/mixed"]
        TSR["Two-Stage Retrieval<br/>recall + reranking"]
        MRL["Matryoshka Representation<br/>flexible dimensions"]
        INST["Instruction-Aware<br/>task optimization"]
        EVAL["Comprehensive Evaluation<br/>78 datasets"]
    end
    
    subgraph "Core Model Classes"
        EMB_CLASS["Qwen3VLEmbedder<br/>src/models/qwen3_vl_embedding.py"]
        RRK_CLASS["Qwen3VLReranker<br/>src/models/qwen3_vl_reranker.py"]
        
        EMB_PROCESS["process(inputs)<br/>returns embeddings"]
        RRK_PROCESS["process(inputs)<br/>returns scores"]
        
        EMB_CLASS --> EMB_PROCESS
        RRK_CLASS --> RRK_PROCESS
    end
    
    subgraph "Input Processing"
        MULTIMODAL_OBJ["Multimodal Object<br/>dict with text/image/video keys"]
        INST_PARAM["instruction parameter<br/>string"]
        VIDEO_PARAMS["fps, max_frames<br/>video sampling"]
    end
    
    subgraph "Model Configuration"
        INIT_PARAMS["model_name_or_path<br/>max_length<br/>min_pixels, max_pixels<br/>total_pixels<br/>torch_dtype<br/>attn_implementation"]
        MRL_CONFIG["Embedding dimension<br/>2048 for 2B<br/>4096 for 8B"]
    end
    
    subgraph "Evaluation Framework"
        MMEB_MODEL["MMEBEmbeddingModel<br/>src/evaluation/mmeb_v2/model.py"]
        REGISTRY["AutoEvalPairDataset<br/>registry pattern"]
        DATASETS["78 dataset loaders<br/>src/evaluation/mmeb_v2/data/"]
        EVAL_SCRIPTS["eval_embedding.sh<br/>eval_reranker.sh"]
        
        EVAL_SCRIPTS --> MMEB_MODEL
        MMEB_MODEL --> REGISTRY
        REGISTRY --> DATASETS
    end
    
    MM --> MULTIMODAL_OBJ
    MM --> EMB_CLASS
    MM --> RRK_CLASS
    
    TSR --> EMB_CLASS
    TSR --> RRK_CLASS
    
    MRL --> MRL_CONFIG
    MRL_CONFIG --> EMB_CLASS
    
    INST --> INST_PARAM
    INST_PARAM --> EMB_PROCESS
    INST_PARAM --> RRK_PROCESS
    
    MULTIMODAL_OBJ --> EMB_PROCESS
    MULTIMODAL_OBJ --> RRK_PROCESS
    
    VIDEO_PARAMS --> EMB_PROCESS
    VIDEO_PARAMS --> RRK_PROCESS
    
    INIT_PARAMS --> EMB_CLASS
    INIT_PARAMS --> RRK_CLASS
    
    EVAL --> EVAL_SCRIPTS
    EMB_CLASS --> MMEB_MODEL
    RRK_CLASS --> EVAL_SCRIPTS
```

**Sources**: [README.md:160-289](), [README.md:380-408]()

---

## Multimodal Input Processing

The system processes diverse input modalities through a unified interface. All inputs are represented as dictionaries (multimodal objects) containing modality-specific keys.

### Supported Input Modalities

```mermaid
graph LR
    subgraph "Input Types"
        TEXT["text<br/>string or list[string]"]
        IMAGE["image<br/>path/URL/PIL.Image<br/>or list"]
        VIDEO["video<br/>path/URL/frames<br/>or list"]
    end
    
    subgraph "Multimodal Object Format"
        DICT["dict with keys:<br/>text, image, video"]
    end
    
    subgraph "Processing Parameters"
        INST["instruction<br/>task description"]
        FPS["fps<br/>frame sampling rate"]
        MAX_FRAMES["max_frames<br/>frame limit"]
    end
    
    subgraph "Model Methods"
        EMB_PROC["Qwen3VLEmbedder.process()"]
        RRK_PROC["Qwen3VLReranker.process()"]
    end
    
    TEXT --> DICT
    IMAGE --> DICT
    VIDEO --> DICT
    
    DICT --> EMB_PROC
    DICT --> RRK_PROC
    
    INST --> EMB_PROC
    INST --> RRK_PROC
    
    FPS --> EMB_PROC
    FPS --> RRK_PROC
    
    MAX_FRAMES --> EMB_PROC
    MAX_FRAMES --> RRK_PROC
```

### Input Format Specifications

| Component | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `text` | `str` or `list[str]` | Text input(s) | `"A woman playing with her dog"` |
| `image` | `str`, `PIL.Image`, or `list` | Image path, URL, or PIL object(s) | `"path/to/img.jpg"`, `"https://..."` |
| `video` | `str`, `list[PIL.Image]`, or `list` | Video path, URL, or frame sequence(s) | `"video.mp4"`, `[frame1, frame2, ...]` |
| `instruction` | `str` (optional) | Task description | `"Retrieve images or text relevant to the user's query."` |
| `fps` | `float` (optional) | Video frame sampling rate | `1.0` (default) |
| `max_frames` | `int` (optional) | Maximum video frames | `64` (default) |

**Embedding Model Input**: List of multimodal objects
```python
inputs = [
    {"text": "query text", "instruction": "..."},
    {"image": "path/to/image.jpg"},
    {"text": "doc text", "image": "path/to/image.jpg", "video": "video.mp4"}
]
embeddings = model.process(inputs)
```

**Reranking Model Input**: Dictionary with query and documents
```python
inputs = {
    "query": {"text": "query text"},
    "documents": [
        {"text": "doc1"},
        {"image": "image.jpg"},
        {"text": "doc2", "image": "image2.jpg"}
    ],
    "instruction": "...",
    "fps": 1.0,
    "max_frames": 64
}
scores = model.process(inputs)
```

**Sources**: [README.md:231-270](), [README.md:160-185](), [README.md:197-223]()

---

## Two-Stage Retrieval Architecture

The system implements a two-stage retrieval pipeline that balances efficiency and accuracy through distinct architectural designs.

### Stage 1: Dense Retrieval (Dual-Tower)

The `Qwen3VLEmbedder` class implements a dual-tower architecture for efficient large-scale retrieval:

| Aspect | Implementation |
|--------|----------------|
| **Architecture** | Dual-tower (independent encoding) |
| **Input** | Single or mixed-modal content |
| **Processing** | Independent encoding of queries and documents |
| **Output** | Semantic vectors (2048-D for 2B, 4096-D for 8B) |
| **Extraction** | Hidden state of `[EOS]` token from last layer |
| **Similarity** | Cosine similarity or dot product |
| **Use Case** | First-stage recall from large corpora (millions of items) |

### Stage 2: Precise Reranking (Single-Tower)

The `Qwen3VLReranker` class implements a single-tower architecture for accurate relevance scoring:

| Aspect | Implementation |
|--------|----------------|
| **Architecture** | Single-tower (joint processing) |
| **Input** | Query-document pairs |
| **Processing** | Cross-attention between query and document |
| **Output** | Relevance scores (yes/no probabilities) |
| **Scoring Mechanism** | Generation probability of special tokens (`yes`, `no`) |
| **Use Case** | Second-stage reranking of top-k candidates (typically k=100) |

### Two-Stage Pipeline Flow

```mermaid
graph TB
    subgraph "Input"
        QUERY["Query<br/>multimodal object"]
        CORPUS["Document Corpus<br/>millions of items"]
    end
    
    subgraph "Stage 1: Dense Retrieval - Qwen3VLEmbedder"
        DT["Dual-Tower Architecture"]
        Q_TOWER["Query Tower<br/>independent encoding"]
        D_TOWER["Document Tower<br/>independent encoding"]
        EMB_SPACE["Unified Semantic Space<br/>2048-D or 4096-D"]
        EOS_POOL["EOS token pooling<br/>last layer hidden state"]
        SIM["Similarity Search<br/>cosine/dot product"]
        TOPK["Top-K Candidates<br/>k=100 typical"]
        
        DT --> Q_TOWER
        DT --> D_TOWER
        QUERY --> Q_TOWER
        CORPUS --> D_TOWER
        Q_TOWER --> EOS_POOL
        D_TOWER --> EOS_POOL
        EOS_POOL --> EMB_SPACE
        EMB_SPACE --> SIM
        SIM --> TOPK
    end
    
    subgraph "Stage 2: Precise Reranking - Qwen3VLReranker"
        ST["Single-Tower Architecture"]
        PAIR_PROC["Query-Document Pair<br/>joint processing"]
        CROSS_ATT["Cross-Attention<br/>inter-modal interaction"]
        TOKEN_PROB["Token Probability<br/>yes/no tokens"]
        SCORES["Relevance Scores"]
        FINAL["Final Ranked Results"]
        
        ST --> PAIR_PROC
        TOPK --> PAIR_PROC
        QUERY --> PAIR_PROC
        PAIR_PROC --> CROSS_ATT
        CROSS_ATT --> TOKEN_PROB
        TOKEN_PROB --> SCORES
        SCORES --> FINAL
    end
```

**LoRA Configuration** (shared by both models):

| Parameter | Value |
|-----------|-------|
| `rank` | 32 |
| `alpha` | 32 |
| `target_modules` | `q_proj`, `v_proj`, `k_proj`, `up_proj`, `down_proj`, `gate_proj` |

**Sources**: [README.md:77-99](), [README.md:70-76]()

---

## Advanced Features

### Matryoshka Representation Learning (MRL)

The embedding models support flexible embedding dimensions through MRL training:

| Model Variant | Full Dimension | MRL Support | Configurable |
|---------------|----------------|-------------|--------------|
| Qwen3-VL-Embedding-2B | 2048 | ✅ | Yes |
| Qwen3-VL-Embedding-8B | 4096 | ✅ | Yes |

**Benefits**:
- Trade-off between accuracy and storage/compute efficiency
- Use smaller dimensions (e.g., 512, 1024) for deployment with minimal performance loss
- No retraining required for different dimensions

### Quantization Support

Both models support quantized inference for efficient deployment:

| Feature | Configuration | Impact |
|---------|---------------|--------|
| Data Type | `torch_dtype=torch.bfloat16` | Reduces memory by 50% |
| Quantization | ✅ Supported | Maintains strong performance with quantized embeddings |
| Flash Attention 2 | `attn_implementation="flash_attention_2"` | Accelerates attention computation |

### Instruction-Aware Processing

Models accept natural language instructions for task-specific optimization:

**Default instruction**: `"Represent the user's input"`

**Task-specific examples**:
- Retrieval: `"Retrieve images or text relevant to the user's query."`
- Classification: `"Classify the input into predefined categories."`
- Clustering: `"Group similar inputs together."`

The `instruction` parameter is passed to both `Qwen3VLEmbedder.process()` and `Qwen3VLReranker.process()` methods.

### Multilingual Capability

Built on the Qwen3-VL base model, both embedding and reranking models support 30+ languages across all modalities without requiring language-specific configurations.

**Sources**: [README.md:50-55](), [README.md:63-68](), [README.md:274-289]()

---

## Model Initialization Parameters

The following table details the initialization parameters for controlling input processing:

| Parameter | Default | Description | Impact |
|-----------|---------|-------------|--------|
| `model_name_or_path` | Required | Path to model weights | Specifies which model variant to load |
| `max_length` | 8192 | Maximum sequence length | Controls context window size |
| `min_pixels` | 4096 | Minimum pixels for images | Lower bound for image resolution |
| `max_pixels` | 1843200 | Maximum pixels for images | Equivalent to 1280×1440 resolution |
| `total_pixels` | 7864320 | Maximum total video pixels | Multiplied by 2 in model; for 16-frame video: 983040 per frame (1280×768) |
| `fps` | 1.0 | Frame sampling rate | Frames extracted per second from video files |
| `max_frames` | 64 | Maximum video frames | Upper limit on extracted frames |
| `torch_dtype` | - | Data type for inference | `torch.bfloat16` recommended for efficiency |
| `attn_implementation` | - | Attention mechanism | `"flash_attention_2"` for acceleration |

**Example initialization**:
```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,
    min_pixels=4096,
    max_pixels=1843200,
    total_pixels=7864320,
    fps=1.0,
    max_frames=64,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

**Sources**: [README.md:274-289]()

---

## Comprehensive Evaluation Framework

The system includes a sophisticated evaluation framework supporting 78 datasets across multiple benchmarks.

### Evaluation Dataset Taxonomy

```mermaid
graph TB
    subgraph "Evaluation Framework"
        FRAMEWORK["MMEB-V2 Evaluation<br/>78 total datasets"]
    end
    
    subgraph "Image Tasks - 36 datasets"
        IMG_CLS["Image Classification<br/>10 datasets"]
        IMG_QA["Image QA<br/>10 datasets"]
        IMG_RET["Image Retrieval<br/>12 datasets"]
        IMG_GD["Image Grounding<br/>4 datasets"]
    end
    
    subgraph "Video Tasks - 18 datasets"
        VID_CLS["Video Classification<br/>5 datasets"]
        VID_QA["Video QA<br/>5 datasets"]
        VID_RET["Video Retrieval<br/>5 datasets"]
        VID_MRET["Moment Retrieval<br/>3 datasets"]
    end
    
    subgraph "Visual Document Tasks - 24 datasets"
        VDR_V1["ViDoRe v1<br/>10 datasets"]
        VDR_V2["ViDoRe v2<br/>4 datasets"]
        VIS_RAG["VisRAG<br/>6 datasets"]
        VDR_OOD["OOD Split<br/>4 datasets"]
    end
    
    subgraph "Code Components"
        REGISTRY["AutoEvalPairDataset<br/>registry pattern"]
        LOADERS["Dataset Loaders<br/>src/evaluation/mmeb_v2/data/"]
        EVAL_SCRIPT["eval_embedding.sh<br/>eval_reranker.sh"]
    end
    
    FRAMEWORK --> IMG_CLS
    FRAMEWORK --> IMG_QA
    FRAMEWORK --> IMG_RET
    FRAMEWORK --> IMG_GD
    FRAMEWORK --> VID_CLS
    FRAMEWORK --> VID_QA
    FRAMEWORK --> VID_RET
    FRAMEWORK --> VID_MRET
    FRAMEWORK --> VDR_V1
    FRAMEWORK --> VDR_V2
    FRAMEWORK --> VIS_RAG
    FRAMEWORK --> VDR_OOD
    
    REGISTRY --> LOADERS
    LOADERS --> IMG_CLS
    LOADERS --> VID_CLS
    LOADERS --> VDR_V1
    
    EVAL_SCRIPT --> REGISTRY
```

### Benchmark Coverage

| Benchmark | Focus Area | Dataset Count | Key Metrics |
|-----------|-----------|---------------|-------------|
| **MMEB-V2** | Multimodal embedding evaluation | 78 | hit@k, ndcg@k, precision@k, recall@k |
| **MMTEB** | Multilingual text embedding | 9 task types | Mean (Task), Mean (Type) |
| **JinaVDR** | Visual document retrieval | Multiple | Retrieval accuracy |
| **ViDoRe v3** | Document image retrieval | Multiple | Retrieval accuracy |

### State-of-the-Art Performance

**Embedding Model (MMEB-V2)**:

| Model | Size | Image Overall | Video Overall | VisDoc Overall | All (78 datasets) |
|-------|------|---------------|---------------|----------------|-------------------|
| Qwen3-VL-Embedding-2B | 2B | 75.0 | 61.9 | 79.2 | 73.2 |
| Qwen3-VL-Embedding-8B | 8B | **80.1** | 67.1 | **82.4** | **77.8** |

**Reranker Model**:

| Model | Size | MMEB-v2 (Retrieval) | MMTEB (Retrieval) | JinaVDR | ViDoRe (v3) |
|-------|------|---------------------|-------------------|---------|-------------|
| Qwen3-VL-Reranker-2B | 2B | 75.2 | 70.0 | 80.9 | 60.8 |
| Qwen3-VL-Reranker-8B | 8B | **79.2** | **74.9** | **83.6** | **66.7** |

### Reproducible Evaluation

The evaluation framework is implemented with the following key components:

| Component | File/Script | Purpose |
|-----------|------------|---------|
| Evaluation script (embedding) | `scripts/evaluation/mmeb_v2/eval_embedding.sh` | Orchestrates distributed embedding evaluation |
| Evaluation script (reranker) | `scripts/evaluation/mmeb_v2/eval_reranker.sh` | Orchestrates distributed reranker evaluation |
| Model wrapper | `MMEBEmbeddingModel` | Wraps model with DDP support |
| Dataset registry | `AutoEvalPairDataset` | Manages 78+ dataset loaders |
| Data download | `data/evaluation/mmeb_v2/download_data.sh` | Downloads MMEB-V2 benchmark data |

**Sources**: [README.md:324-377](), [README.md:380-408](), [README.md:328-344](), [README.md:369-376]()

---

## Inference Backend Capabilities

The system supports two inference backends with different performance characteristics:

### Transformers Backend

| Aspect | Details |
|--------|---------|
| **Interface** | `Qwen3VLEmbedder` and `Qwen3VLReranker` classes |
| **Primary Method** | `process(inputs)` |
| **Advantages** | Full control, custom logic, standard HuggingFace interface |
| **Use Case** | Development, prototyping, custom workflows |
| **Dependencies** | `transformers`, `torch` |

### vLLM Backend

| Aspect | Details |
|--------|---------|
| **Interface** | `LLM` class with `runner='pooling'` or `hf_overrides` |
| **Primary Methods** | `llm.embed()`, `llm.classify()` |
| **Advantages** | High throughput, memory efficient, PagedAttention, batch optimization |
| **Use Case** | Production deployment, high-volume inference |
| **Dependencies** | `vllm >= 0.14.0` |
| **Configuration** | Requires specific initialization parameters |

**vLLM Example (Embedding)**:
```python
from vllm import LLM

llm = LLM(
    model="./models/Qwen3-VL-Embedding-2B",
    runner="pooling",
    dtype="bfloat16",
    max_model_len=8192
)

# Prepare inputs using prepare_vllm_inputs()
outputs = llm.embed(inputs)
```

**vLLM Example (Reranker)**:
```python
from vllm import LLM

llm = LLM(
    model="./models/Qwen3-VL-Reranker-2B",
    dtype="bfloat16",
    max_model_len=8192,
    hf_overrides={"architectures": ["Qwen3VLForSequenceClassification"]}
)

# Prepare inputs using format_vllm_input()
outputs = llm.classify(inputs)
```

**Sources**: [README.md:156-230](), [README.md:187-192](), [README.md:225-229]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page guides you through the initial setup process for the Qwen3-VL-Embedding repository, from installing dependencies to running your first embedding or reranking task. By the end of this guide, you will have a working environment with model checkpoints downloaded and ready to use.

For detailed information about the model architectures and design principles, see [Model Architecture](#3). For comprehensive usage patterns and advanced configuration options, see [Usage Guide](#4).

---

## Setup Overview

The getting started process follows three main stages: environment setup, model acquisition, and verification through a minimal example. The diagram below shows the setup workflow with actual files and commands from the repository.

```mermaid
graph TD
    Start["Start: Fresh System"]
    Clone["Clone Repository<br/>git clone github.com/QwenLM/Qwen3-VL-Embedding"]
    Setup["Run Setup Script<br/>bash scripts/setup_environment.sh"]
    Activate["Activate Environment<br/>source .venv/bin/activate"]
    DownloadDeps["Install Download Tools<br/>huggingface-hub OR modelscope"]
    Download["Download Model Checkpoints<br/>huggingface-cli download OR<br/>modelscope download"]
    Verify["Verify Installation<br/>Import and run model"]
    
    Start --> Clone
    Clone --> Setup
    Setup --> Activate
    Activate --> DownloadDeps
    DownloadDeps --> Download
    Download --> Verify
    
    Setup -.->|"Creates .venv/<br/>Installs uv"| VenvDir[".venv/ directory"]
    Download -.->|"Saves to ./models/"| ModelsDir["models/ directory"]
```

**Setup Workflow with Repository Files**

Sources: [README.md:96-143]()

---

## Installation and Environment Setup

### Cloning the Repository

Clone the repository to your local machine:

```bash
git clone https://github.com/QwenLM/Qwen3-VL-Embedding.git
cd Qwen3-VL-Embedding
```

### Running the Setup Script

The repository includes an automated setup script that installs all required dependencies:

```bash
bash scripts/setup_environment.sh
```

The script performs the following operations:
- Installs `uv` package manager if not already present
- Creates a virtual environment in `.venv/`
- Installs all project dependencies specified in the project configuration

Sources: [README.md:96-112]()

### Activating the Environment

After the setup completes successfully, activate the virtual environment:

```bash
source .venv/bin/activate
```

The activated environment contains all necessary packages to run the embedding and reranking models, including PyTorch, transformers, and the custom model classes.

Sources: [README.md:113-116]()

---

## Downloading Models

Models are available from two sources: Hugging Face Hub and ModelScope. Both sources provide identical model checkpoints. The table below lists all available models with their download links.

### Available Models

| Model Name | Size | Type | Hugging Face | ModelScope |
|------------|------|------|--------------|------------|
| Qwen3-VL-Embedding-2B | 2B | Embedding | [Link](https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-2B) |
| Qwen3-VL-Embedding-8B | 8B | Embedding | [Link](https://huggingface.co/Qwen/Qwen3-VL-Embedding-8B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-8B) |
| Qwen3-VL-Reranker-2B | 2B | Reranker | [Link](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Reranker-2B) |
| Qwen3-VL-Reranker-8B | 8B | Reranker | [Link](https://huggingface.co/Qwen/Qwen3-VL-Reranker-8B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Reranker-8B) |

Sources: [README.md:118-127]()

### Download from Hugging Face

Install the Hugging Face Hub client:

```bash
uv pip install huggingface-hub
```

Download a model (example using the 2B embedding model):

```bash
huggingface-cli download Qwen/Qwen3-VL-Embedding-2B --local-dir ./models/Qwen3-VL-Embedding-2B
```

The model files will be saved to `./models/Qwen3-VL-Embedding-2B/` directory, including:
- Model weights (`model.safetensors` or sharded files)
- Configuration files (`config.json`)
- Tokenizer files (`tokenizer.json`, `tokenizer_config.json`)
- Processor configuration (`preprocessor_config.json`)

Sources: [README.md:129-136]()

### Download from ModelScope

Install the ModelScope client:

```bash
uv pip install modelscope
```

Download a model (example using the 2B embedding model):

```bash
modelscope download --model qwen/Qwen3-VL-Embedding-2B --local_dir ./models/Qwen3-VL-Embedding-2B
```

The directory structure and contents are identical to the Hugging Face download.

Sources: [README.md:138-143]()

---

## Quick Start Example

This section provides minimal working examples for both the embedding and reranking models using the Transformers interface. The examples demonstrate the core functionality with simple inputs.

### Model Class Loading and Execution Flow

```mermaid
graph LR
    subgraph "Embedding Workflow"
        EmbedImport["Import<br/>from src.models.qwen3_vl_embedding<br/>import Qwen3VLEmbedder"]
        EmbedInit["Initialize<br/>Qwen3VLEmbedder()"]
        EmbedInput["Prepare inputs list<br/>Dict with text/image/video keys"]
        EmbedProcess["Call model.process(inputs)"]
        EmbedOutput["Returns: torch.Tensor<br/>Shape: [N, embedding_dim]"]
        
        EmbedImport --> EmbedInit
        EmbedInit --> EmbedInput
        EmbedInput --> EmbedProcess
        EmbedProcess --> EmbedOutput
    end
    
    subgraph "Reranking Workflow"
        RerankImport["Import<br/>from src.models.qwen3_vl_reranker<br/>import Qwen3VLReranker"]
        RerankInit["Initialize<br/>Qwen3VLReranker()"]
        RerankInput["Prepare input dict<br/>query, documents, instruction"]
        RerankProcess["Call model.process(inputs)"]
        RerankOutput["Returns: List[float]<br/>Relevance scores"]
        
        RerankImport --> RerankInit
        RerankInit --> RerankInput
        RerankInput --> RerankProcess
        RerankProcess --> RerankOutput
    end
```

**Model Initialization and Processing Pipeline with Actual Classes and Methods**

Sources: [README.md:149-299]()

### Embedding Model Example

The embedding model uses the `Qwen3VLEmbedder` class from `src.models.qwen3_vl_embedding` module. The `.process()` method accepts a list of multimodal input dictionaries and returns embedding vectors.

**Initialization:**

```python
import torch
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    # Optional: enable flash_attention_2 for acceleration
    # torch_dtype=torch.bfloat16, 
    # attn_implementation="flash_attention_2"
)
```

**Processing Multimodal Inputs:**

```python
inputs = [{
    "text": "A woman playing with her dog on a beach at sunset.",
    "instruction": "Retrieve images or text relevant to the user's query.",
}, {
    "text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust."
}, {
    "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"
}, {
    "text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust.", 
    "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"
}]

embeddings = model.process(inputs)
print(embeddings @ embeddings.T)
```

The `inputs` list contains four examples:
1. Text query with instruction (queries typically include instructions)
2. Text-only document
3. Image-only document
4. Mixed-modal document (text + image)

The output is a tensor with shape `[4, 2048]` for the 2B model or `[4, 4096]` for the 8B model. The matrix multiplication `embeddings @ embeddings.T` computes pairwise cosine similarities between all inputs.

Sources: [README.md:149-178]()

### Reranking Model Example

The reranking model uses the `Qwen3VLReranker` class from `src.models.qwen3_vl_reranker` module. The `.process()` method accepts a dictionary containing a query and a list of documents, returning relevance scores.

**Initialization:**

```python
import torch
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    # Optional: enable flash_attention_2 for acceleration
    # torch_dtype=torch.bfloat16, 
    # attn_implementation="flash_attention_2"
)
```

**Processing Query-Document Pairs:**

```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "A woman playing with her dog on a beach at sunset."},
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust."},
        {"image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"},
        {"text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust.", 
         "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"}
    ],
    "fps": 1.0, 
    "max_frames": 64
}

scores = model.process(inputs)
print(scores)
```

The `inputs` dictionary structure:
- `query`: A multimodal object (the reference input to score against)
- `documents`: A list of multimodal objects to be scored
- `instruction`: Task description (optional but recommended)
- `fps`, `max_frames`: Video sampling parameters (only effective for video inputs)

The output is a list of float scores, one per document, representing the relevance of each document to the query. Higher scores indicate greater relevance.

Sources: [README.md:226-256]()

### Multimodal Input Format

Both models accept multimodal objects as input, which are dictionaries that can contain the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `text` | `str` | Text input as a string |
| `image` | `str` or `PIL.Image.Image` | Image input as local path, URL, or PIL image object |
| `video` | `str` or `List` | Video input as local path, URL, or sequence of frames |
| `instruction` | `str` | Task description (embedding model only, at input level) |
| `fps` | `float` | Frame sampling rate for video files (default: 1.0) |
| `max_frames` | `int` | Maximum number of frames to sample from video (default: 64) |

**Key Differences Between Models:**

- **Embedding Model**: Accepts a `list` of multimodal objects. Each object can optionally include an `instruction` field.
- **Reranking Model**: Accepts a `dict` with `query`, `documents` (list), and optional `instruction` at the top level.

Sources: [README.md:301-336]()

---

## Verification

To verify your installation is working correctly:

1. **Check imports:**
   ```python
   from src.models.qwen3_vl_embedding import Qwen3VLEmbedder
   from src.models.qwen3_vl_reranker import Qwen3VLReranker
   print("Imports successful")
   ```

2. **Load a model:**
   ```python
   model = Qwen3VLEmbedder(model_name_or_path="./models/Qwen3-VL-Embedding-2B")
   print("Model loaded successfully")
   ```

3. **Run a simple inference:**
   ```python
   embeddings = model.process([{"text": "Hello world"}])
   print(f"Embedding shape: {embeddings.shape}")
   # Expected output: torch.Size([1, 2048])
   ```

If all three steps complete without errors, your installation is ready for use.

---

## Next Steps

After completing this getting started guide, you can:

- Explore detailed model architecture information in [Model Architecture](#3)
- Learn about advanced configuration options in [Usage Guide](#4)
- Review comprehensive examples in [Examples and Recipes](#6)
- Understand evaluation procedures in [Evaluation and Benchmarks](#5)

For production deployments using vLLM for high-throughput serving, see [vLLM Interface](#4.2).

Sources: [README.md:145-299]()

---

# Page: Installation and Environment Setup

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides instructions for installing the Qwen3-VL-Embedding repository and setting up the required environment. It covers dependency installation using the automated setup script, virtual environment activation, and model weight downloads from Hugging Face Hub or ModelScope. For instructions on running evaluations with the downloaded data, see [Evaluation Data Setup](#5.4.1). For model usage examples, see [Quick Start Example](#2.3).

---

## Installation Workflow

The installation process consists of three main stages: cloning the repository, setting up the Python environment with dependencies, and downloading model weights. The setup is automated through shell scripts that handle environment creation and dependency resolution.

### Complete Installation Pipeline

```mermaid
graph TB
    subgraph "Stage 1: Repository Setup"
        CLONE["git clone<br/>QwenLM/Qwen3-VL-Embedding"]
        CD["cd Qwen3-VL-Embedding"]
    end
    
    subgraph "Stage 2: Environment Setup"
        SETUP["bash scripts/setup_environment.sh"]
        UV_CHECK["Check for uv installation"]
        UV_INSTALL["Install uv package manager"]
        DEPS["uv pip install<br/>from pyproject.toml"]
        VENV_CREATE[".venv/ virtual environment created"]
    end
    
    subgraph "Stage 3: Environment Activation"
        ACTIVATE["source .venv/bin/activate"]
        VERIFY["Python environment ready"]
    end
    
    subgraph "Stage 4: Model Download (Optional)"
        CHOOSE{"Choose source"}
        HF["Hugging Face Hub"]
        MS["ModelScope"]
        HF_CLI["huggingface-cli download"]
        MS_CLI["modelscope download"]
        MODEL_DIR["./models/Qwen3-VL-Embedding-*"]
    end
    
    CLONE --> CD
    CD --> SETUP
    SETUP --> UV_CHECK
    UV_CHECK --> UV_INSTALL
    UV_INSTALL --> DEPS
    DEPS --> VENV_CREATE
    VENV_CREATE --> ACTIVATE
    ACTIVATE --> VERIFY
    
    VERIFY --> CHOOSE
    CHOOSE -->|Option A| HF
    CHOOSE -->|Option B| MS
    HF --> HF_CLI
    MS --> MS_CLI
    HF_CLI --> MODEL_DIR
    MS_CLI --> MODEL_DIR
```

**Sources:** [README.md:103-150]()

---

## Prerequisites

Before installation, ensure your system meets the following requirements:

| Requirement | Specification | Purpose |
|------------|---------------|---------|
| **Operating System** | Linux (recommended) or macOS | Shell script compatibility |
| **Python** | 3.8 or higher | Runtime environment |
| **Git** | Any recent version | Repository cloning |
| **CUDA** | 11.8+ (for GPU acceleration) | Model inference |
| **Disk Space** | ~50GB | Model weights and datasets |

The setup script will automatically install the `uv` package manager if not present on your system.

**Sources:** [README.md:103-123]()

---

## Environment Setup Process

### Step 1: Clone Repository

Clone the repository from GitHub:

```bash
git clone https://github.com/QwenLM/Qwen3-VL-Embedding.git
cd Qwen3-VL-Embedding
```

This creates a local copy of the repository with the following structure:
- `scripts/setup_environment.sh` - Automated setup script
- `pyproject.toml` - Python dependency specifications
- `src/` - Source code for models and evaluation
- `examples/` - Usage examples and notebooks
- `data/` - Directory for evaluation datasets

**Sources:** [README.md:108-110]()

### Step 2: Run Automated Setup

Execute the setup script to install all dependencies:

```bash
bash scripts/setup_environment.sh
```

### Setup Script Operations

The `setup_environment.sh` script performs the following operations:

```mermaid
graph TD
    START["scripts/setup_environment.sh"]
    CHECK_UV{"uv installed?"}
    INSTALL_UV["curl -LsSf https://astral.sh/uv/install.sh | sh"]
    SYNC["uv sync"]
    INSTALL_DEPS["Install dependencies from pyproject.toml"]
    CREATE_VENV["Create .venv/ directory"]
    INSTALL_PACKAGES["Install PyTorch, Transformers, vLLM, etc."]
    COMPLETE["Setup complete"]
    
    START --> CHECK_UV
    CHECK_UV -->|No| INSTALL_UV
    CHECK_UV -->|Yes| SYNC
    INSTALL_UV --> SYNC
    SYNC --> INSTALL_DEPS
    INSTALL_DEPS --> CREATE_VENV
    CREATE_VENV --> INSTALL_PACKAGES
    INSTALL_PACKAGES --> COMPLETE
```

The script automatically:
1. Installs the `uv` package manager (a fast Python package installer)
2. Reads dependency specifications from `pyproject.toml`
3. Creates a virtual environment at `.venv/`
4. Installs all required Python packages

**Sources:** [README.md:112-119]()

### Step 3: Activate Virtual Environment

After setup completes, activate the virtual environment:

```bash
source .venv/bin/activate
```

When activated:
- Your shell prompt will typically show `(.venv)` prefix
- Python commands will use the isolated environment
- All installed packages are available for import

To deactivate the environment later, run:
```bash
deactivate
```

**Sources:** [README.md:120-123]()

---

## Dependency Management

### Core Dependencies

The setup script installs dependencies specified in the project configuration. The primary dependencies include:

| Dependency | Purpose | Usage Location |
|-----------|---------|----------------|
| **torch** | Deep learning framework | [src/models/qwen3_vl_embedding.py]() |
| **transformers** | Hugging Face model infrastructure | [src/models/qwen3_vl_embedding.py](), [src/models/qwen3_vl_reranker.py]() |
| **vllm** | High-performance inference engine | [examples/embedding_vllm.ipynb](), [examples/reranker_vllm.ipynb]() |
| **qwen-vl-utils** | Qwen-specific utilities | [src/models/qwen3_vl_embedding.py:1-10]() |
| **pillow** | Image processing | Multimodal input handling |
| **opencv-python** | Video frame extraction | [src/evaluation/mmeb_v2/data/utils.py]() |

### Optional Dependencies

Additional packages for specific use cases:

| Package | Installation Command | Purpose |
|---------|---------------------|---------|
| `huggingface-hub` | `uv pip install huggingface-hub` | Download models from Hugging Face |
| `modelscope` | `uv pip install modelscope` | Download models from ModelScope |
| `flash-attn` | `uv pip install flash-attn` | Flash Attention 2 acceleration |

**Sources:** [README.md:103-123](), [README.md:136-150]()

---

## Model Download

After environment setup, download model weights from either Hugging Face Hub or ModelScope. Models are not included in the repository due to their size (several GB each).

### Available Models

```mermaid
graph TB
    subgraph "Embedding Models"
        EMB_2B["Qwen3-VL-Embedding-2B<br/>Size: 2B parameters<br/>Embedding Dim: 2048"]
        EMB_8B["Qwen3-VL-Embedding-8B<br/>Size: 8B parameters<br/>Embedding Dim: 4096"]
    end
    
    subgraph "Reranker Models"
        RRK_2B["Qwen3-VL-Reranker-2B<br/>Size: 2B parameters<br/>Output: Relevance scores"]
        RRK_8B["Qwen3-VL-Reranker-8B<br/>Size: 8B parameters<br/>Output: Relevance scores"]
    end
    
    subgraph "Download Sources"
        HF_HUB["Hugging Face Hub<br/>huggingface.co/Qwen"]
        MS_HUB["ModelScope<br/>modelscope.cn/qwen"]
    end
    
    subgraph "Local Storage"
        MODEL_DIR["./models/<br/>├── Qwen3-VL-Embedding-2B/<br/>├── Qwen3-VL-Embedding-8B/<br/>├── Qwen3-VL-Reranker-2B/<br/>└── Qwen3-VL-Reranker-8B/"]
    end
    
    HF_HUB --> EMB_2B
    HF_HUB --> EMB_8B
    HF_HUB --> RRK_2B
    HF_HUB --> RRK_8B
    
    MS_HUB --> EMB_2B
    MS_HUB --> EMB_8B
    MS_HUB --> RRK_2B
    MS_HUB --> RRK_8B
    
    EMB_2B --> MODEL_DIR
    EMB_8B --> MODEL_DIR
    RRK_2B --> MODEL_DIR
    RRK_8B --> MODEL_DIR
```

**Sources:** [README.md:125-150]()

### Option A: Download from Hugging Face Hub

1. **Install Hugging Face CLI:**
   ```bash
   uv pip install huggingface-hub
   ```

2. **Download a model:**
   ```bash
   # Download 2B embedding model
   huggingface-cli download Qwen/Qwen3-VL-Embedding-2B --local-dir ./models/Qwen3-VL-Embedding-2B
   
   # Download 8B embedding model
   huggingface-cli download Qwen/Qwen3-VL-Embedding-8B --local-dir ./models/Qwen3-VL-Embedding-8B
   
   # Download 2B reranker model
   huggingface-cli download Qwen/Qwen3-VL-Reranker-2B --local-dir ./models/Qwen3-VL-Reranker-2B
   
   # Download 8B reranker model
   huggingface-cli download Qwen/Qwen3-VL-Reranker-8B --local-dir ./models/Qwen3-VL-Reranker-8B
   ```

The `--local-dir` flag specifies where to save the model weights. The recommended location is `./models/` within the repository directory.

**Sources:** [README.md:136-143]()

### Option B: Download from ModelScope

1. **Install ModelScope:**
   ```bash
   uv pip install modelscope
   ```

2. **Download a model:**
   ```bash
   # Download 2B embedding model
   modelscope download --model qwen/Qwen3-VL-Embedding-2B --local_dir ./models/Qwen3-VL-Embedding-2B
   
   # Download 8B embedding model
   modelscope download --model qwen/Qwen3-VL-Embedding-8B --local_dir ./models/Qwen3-VL-Embedding-8B
   
   # Download 2B reranker model
   modelscope download --model qwen/Qwen3-VL-Reranker-2B --local_dir ./models/Qwen3-VL-Reranker-2B
   
   # Download 8B reranker model
   modelscope download --model qwen/Qwen3-VL-Reranker-8B --local_dir ./models/Qwen3-VL-Reranker-8B
   ```

**Sources:** [README.md:145-150]()

### Model Directory Structure

After download, each model directory contains:

```
./models/Qwen3-VL-Embedding-2B/
├── config.json                  # Model configuration
├── generation_config.json       # Generation parameters
├── merges.txt                   # Tokenizer merge rules
├── model.safetensors.index.json # Weight file index
├── model-00001-of-00002.safetensors # Model weights (shard 1)
├── model-00002-of-00002.safetensors # Model weights (shard 2)
├── preprocessor_config.json     # Processor configuration
├── tokenizer.json              # Tokenizer vocabulary
├── tokenizer_config.json       # Tokenizer configuration
└── vocab.json                  # Vocabulary file
```

These files are loaded by the Hugging Face `transformers` library when initializing models using the `model_name_or_path` parameter.

**Sources:** [README.md:125-150]()

---

## Model Reference Table

| Model Name | Hugging Face URL | ModelScope URL | Recommended Use |
|-----------|------------------|----------------|-----------------|
| Qwen3-VL-Embedding-2B | [Link](https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-2B) | Fast embedding generation |
| Qwen3-VL-Embedding-8B | [Link](https://huggingface.co/Qwen/Qwen3-VL-Embedding-8B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-8B) | High-quality embeddings |
| Qwen3-VL-Reranker-2B | [Link](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Reranker-2B) | Fast reranking |
| Qwen3-VL-Reranker-8B | [Link](https://huggingface.co/Qwen/Qwen3-VL-Reranker-8B) | [Link](https://modelscope.cn/models/qwen/Qwen3-VL-Reranker-8B) | High-precision reranking |

**Sources:** [README.md:129-135]()

---

## Verification

After completing installation and model download, verify your setup:

### 1. Check Virtual Environment

```bash
# Ensure virtual environment is activated
which python
# Should output: /path/to/Qwen3-VL-Embedding/.venv/bin/python

# Verify Python version
python --version
# Should output: Python 3.8.x or higher
```

### 2. Check Installed Packages

```bash
# List installed packages
uv pip list

# Check specific packages
python -c "import torch; print(torch.__version__)"
python -c "import transformers; print(transformers.__version__)"
python -c "from qwen_vl_utils import process_vision_info"
```

### 3. Verify Model Files

```bash
# Check model directory exists and contains files
ls -lh ./models/Qwen3-VL-Embedding-2B/

# Should see:
# - config.json
# - model*.safetensors files
# - tokenizer files
```

### 4. Test Model Loading

```python
# Create a simple test script: test_setup.py
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B"
)
print("Model loaded successfully!")
```

Run the test:
```bash
python test_setup.py
```

If this completes without errors, your installation is complete and you can proceed to [Quick Start Example](#2.3).

**Sources:** [README.md:160-185]()

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `uv: command not found` | Manually install uv: `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| `ImportError: No module named 'torch'` | Ensure virtual environment is activated: `source .venv/bin/activate` |
| `OutOfMemoryError` during model load | Use smaller model variant (2B instead of 8B) or enable quantization |
| Model files not found | Verify download completed successfully and path is correct |
| `flash_attn` installation fails | This is optional; omit `attn_implementation="flash_attention_2"` parameter |

### GPU Setup

For GPU acceleration (recommended):

1. **Verify CUDA installation:**
   ```bash
   nvidia-smi
   ```

2. **Check PyTorch CUDA support:**
   ```python
   import torch
   print(torch.cuda.is_available())  # Should print: True
   print(torch.cuda.device_count())  # Number of available GPUs
   ```

3. **If CUDA is unavailable:**
   - Install CUDA toolkit matching your GPU driver
   - Reinstall PyTorch with CUDA support: `uv pip install torch --index-url https://download.pytorch.org/whl/cu118`

**Sources:** [README.md:103-123]()

---

## Next Steps

After successful installation:

1. **Test basic functionality**: See [Quick Start Example](#2.3) for a minimal working example
2. **Download evaluation data**: See [Evaluation Data Setup](#5.4.1) if you plan to run benchmarks
3. **Explore examples**: Review notebooks in `examples/` directory for common use cases
4. **Read model documentation**: See [Qwen3-VL-Embedding Model](#3.1) and [Qwen3-VL-Reranker Model](#3.2) for architecture details

**Sources:** [README.md:1-421]()

---

# Page: Downloading Models

# Downloading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes how to download the Qwen3-VL-Embedding and Qwen3-VL-Reranker model weights from their distribution platforms. After completing the environment setup described in [Installation and Environment Setup](#2.1), you can download the model weights to use them locally. For information on how to use these models after downloading, see [Quick Start Example](#2.3).

## Overview

The Qwen3-VL-Embedding and Qwen3-VL-Reranker models are distributed through two platforms: Hugging Face Hub and ModelScope. Both platforms host the same model weights and configuration files. The models are available in four variants, with different sizes and capabilities as detailed in [Model Variants and Specifications](#3.1.2).

## Model Variants and Distribution

### Available Models

The following table lists all available model variants with their distribution links:

| Model | Size | Hugging Face | ModelScope |
|-------|------|--------------|------------|
| Qwen3-VL-Embedding-2B | 2B | `Qwen/Qwen3-VL-Embedding-2B` | `qwen/Qwen3-VL-Embedding-2B` |
| Qwen3-VL-Embedding-8B | 8B | `Qwen/Qwen3-VL-Embedding-8B` | `qwen/Qwen3-VL-Embedding-8B` |
| Qwen3-VL-Reranker-2B | 2B | `Qwen/Qwen3-VL-Reranker-2B` | `qwen/Qwen3-VL-Reranker-2B` |
| Qwen3-VL-Reranker-8B | 8B | `Qwen/Qwen3-VL-Reranker-8B` | `qwen/Qwen3-VL-Reranker-8B` |

Sources: [README.md:129-134]()

### Model Distribution Architecture

```mermaid
graph TB
    subgraph "Remote Repositories"
        HF_ORG["Hugging Face<br/>Organization: Qwen"]
        MS_ORG["ModelScope<br/>Organization: qwen"]
    end
    
    subgraph "Model Variants"
        EMB_2B["Qwen3-VL-Embedding-2B<br/>2B parameters"]
        EMB_8B["Qwen3-VL-Embedding-8B<br/>8B parameters"]
        RRK_2B["Qwen3-VL-Reranker-2B<br/>2B parameters"]
        RRK_8B["Qwen3-VL-Reranker-8B<br/>8B parameters"]
    end
    
    subgraph "Model Components"
        WEIGHTS["Model Weights<br/>pytorch_model.bin / model.safetensors"]
        CONFIG["Configuration Files<br/>config.json<br/>preprocessor_config.json"]
        LORA["LoRA Adapters<br/>adapter_config.json<br/>adapter_model.safetensors"]
        TOKENIZER["Tokenizer Files<br/>tokenizer.json<br/>vocab.json"]
    end
    
    HF_ORG --> EMB_2B
    HF_ORG --> EMB_8B
    HF_ORG --> RRK_2B
    HF_ORG --> RRK_8B
    
    MS_ORG --> EMB_2B
    MS_ORG --> EMB_8B
    MS_ORG --> RRK_2B
    MS_ORG --> RRK_8B
    
    EMB_2B --> WEIGHTS
    EMB_2B --> CONFIG
    EMB_2B --> LORA
    EMB_2B --> TOKENIZER
    
    EMB_8B --> WEIGHTS
    EMB_8B --> CONFIG
    EMB_8B --> LORA
    EMB_8B --> TOKENIZER
    
    RRK_2B --> WEIGHTS
    RRK_2B --> CONFIG
    RRK_2B --> LORA
    RRK_2B --> TOKENIZER
    
    RRK_8B --> WEIGHTS
    RRK_8B --> CONFIG
    RRK_8B --> LORA
    RRK_8B --> TOKENIZER
```

Sources: [README.md:125-150]()

## Download Methods

### Method 1: Download from Hugging Face Hub

#### Installing Dependencies

The `huggingface-hub` package provides the `huggingface-cli` command-line tool for downloading models.

```bash
uv pip install huggingface-hub
```

Sources: [README.md:136-140]()

#### Download Command

Use the `huggingface-cli download` command to download a model to a local directory:

```bash
huggingface-cli download Qwen/Qwen3-VL-Embedding-2B --local-dir ./models/Qwen3-VL-Embedding-2B
```

**Command Parameters:**
- First argument: Model repository identifier in format `{organization}/{model_name}`
- `--local-dir`: Destination directory path for the downloaded model

Sources: [README.md:139-142]()

#### Download Examples for All Variants

```bash
# Embedding models
huggingface-cli download Qwen/Qwen3-VL-Embedding-2B --local-dir ./models/Qwen3-VL-Embedding-2B
huggingface-cli download Qwen/Qwen3-VL-Embedding-8B --local-dir ./models/Qwen3-VL-Embedding-8B

# Reranker models
huggingface-cli download Qwen/Qwen3-VL-Reranker-2B --local-dir ./models/Qwen3-VL-Reranker-2B
huggingface-cli download Qwen/Qwen3-VL-Reranker-8B --local-dir ./models/Qwen3-VL-Reranker-8B
```

Sources: [README.md:139-142]()

### Method 2: Download from ModelScope

#### Installing Dependencies

The `modelscope` package provides the `modelscope` command-line tool for downloading models.

```bash
uv pip install modelscope
```

Sources: [README.md:145-149]()

#### Download Command

Use the `modelscope download` command to download a model:

```bash
modelscope download --model qwen/Qwen3-VL-Embedding-2B --local_dir ./models/Qwen3-VL-Embedding-2B
```

**Command Parameters:**
- `--model`: Model repository identifier in format `{organization}/{model_name}`
- `--local_dir`: Destination directory path for the downloaded model (note the underscore in `local_dir`)

Sources: [README.md:145-149]()

#### Download Examples for All Variants

```bash
# Embedding models
modelscope download --model qwen/Qwen3-VL-Embedding-2B --local_dir ./models/Qwen3-VL-Embedding-2B
modelscope download --model qwen/Qwen3-VL-Embedding-8B --local_dir ./models/Qwen3-VL-Embedding-8B

# Reranker models
modelscope download --model qwen/Qwen3-VL-Reranker-2B --local_dir ./models/Qwen3-VL-Reranker-2B
modelscope download --model qwen/Qwen3-VL-Reranker-8B --local_dir ./models/Qwen3-VL-Reranker-8B
```

Sources: [README.md:145-149]()

## Download Process Flow

```mermaid
graph TB
    START["User initiates download"]
    
    subgraph "Platform Selection"
        PLATFORM_CHOICE{"Choose Platform"}
        HF_PATH["Hugging Face Hub"]
        MS_PATH["ModelScope"]
    end
    
    subgraph "Hugging Face Flow"
        HF_INSTALL["uv pip install huggingface-hub"]
        HF_CMD["huggingface-cli download<br/>Qwen/MODEL_NAME<br/>--local-dir ./models/MODEL_NAME"]
        HF_AUTH{"Authentication<br/>Required?"}
        HF_LOGIN["huggingface-cli login"]
    end
    
    subgraph "ModelScope Flow"
        MS_INSTALL["uv pip install modelscope"]
        MS_CMD["modelscope download<br/>--model qwen/MODEL_NAME<br/>--local_dir ./models/MODEL_NAME"]
        MS_AUTH{"Authentication<br/>Required?"}
        MS_LOGIN["Configure ModelScope token"]
    end
    
    subgraph "Download Execution"
        DOWNLOAD["Download model files<br/>- Weights<br/>- Config files<br/>- Tokenizer<br/>- LoRA adapters"]
        VERIFY["Verify downloaded files"]
    end
    
    subgraph "Local Storage"
        LOCAL_DIR["./models/MODEL_NAME/<br/>- config.json<br/>- model weights<br/>- preprocessor_config.json<br/>- tokenizer files<br/>- adapter files"]
    end
    
    COMPLETE["Model ready for use"]
    
    START --> PLATFORM_CHOICE
    PLATFORM_CHOICE -->|"Hugging Face"| HF_PATH
    PLATFORM_CHOICE -->|"ModelScope"| MS_PATH
    
    HF_PATH --> HF_INSTALL
    HF_INSTALL --> HF_CMD
    HF_CMD --> HF_AUTH
    HF_AUTH -->|"Yes"| HF_LOGIN
    HF_AUTH -->|"No"| DOWNLOAD
    HF_LOGIN --> DOWNLOAD
    
    MS_PATH --> MS_INSTALL
    MS_INSTALL --> MS_CMD
    MS_CMD --> MS_AUTH
    MS_AUTH -->|"Yes"| MS_LOGIN
    MS_AUTH -->|"No"| DOWNLOAD
    MS_LOGIN --> DOWNLOAD
    
    DOWNLOAD --> VERIFY
    VERIFY --> LOCAL_DIR
    LOCAL_DIR --> COMPLETE
```

Sources: [README.md:125-150]()

## Local Directory Structure

After downloading, the model directory will contain the following structure:

```
./models/Qwen3-VL-Embedding-2B/
├── config.json                    # Model configuration
├── preprocessor_config.json       # Image/video processor configuration
├── tokenizer.json                 # Tokenizer vocabulary and merges
├── tokenizer_config.json          # Tokenizer configuration
├── vocab.json                     # Vocabulary file
├── merges.txt                     # BPE merges
├── model.safetensors             # Model weights (or pytorch_model.bin)
├── adapter_config.json            # LoRA adapter configuration
└── adapter_model.safetensors     # LoRA adapter weights
```

**Key Files:**
- **config.json**: Contains model architecture parameters (layers, hidden size, etc.)
- **preprocessor_config.json**: Defines image/video preprocessing parameters like `min_pixels`, `max_pixels`
- **model.safetensors**: Primary model weights in safetensors format
- **adapter_*.json/safetensors**: LoRA adapter files as described in [Model Variants and Specifications](#3.1.2)

Sources: [README.md:125-150]()

## Loading Models After Download

Once downloaded, models can be loaded using their local paths. The model classes accept either a Hugging Face Hub identifier or a local directory path.

### Example: Loading Downloaded Embedding Model

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B"
)
```

### Example: Loading Downloaded Reranker Model

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B"
)
```

Sources: [README.md:156-223]()

## Model Loading Architecture

```mermaid
graph LR
    subgraph "Local Filesystem"
        MODEL_DIR["./models/MODEL_NAME/"]
        CONFIG["config.json"]
        WEIGHTS["model.safetensors"]
        PROC_CONFIG["preprocessor_config.json"]
        ADAPTER["adapter_model.safetensors"]
    end
    
    subgraph "Model Class Initialization"
        EMB_CLASS["Qwen3VLEmbedder<br/>model_name_or_path"]
        RRK_CLASS["Qwen3VLReranker<br/>model_name_or_path"]
    end
    
    subgraph "Transformers AutoModel"
        AUTO_MODEL["AutoModel.from_pretrained"]
        AUTO_PROC["AutoProcessor.from_pretrained"]
    end
    
    subgraph "Loaded Components"
        BASE_MODEL["Qwen3VLForConditionalGeneration<br/>Base model"]
        PROCESSOR["Qwen3VLProcessor<br/>Text + Image processor"]
        LORA_LOADED["LoRA adapters merged<br/>or loaded"]
    end
    
    MODEL_DIR --> CONFIG
    MODEL_DIR --> WEIGHTS
    MODEL_DIR --> PROC_CONFIG
    MODEL_DIR --> ADAPTER
    
    EMB_CLASS --> AUTO_MODEL
    EMB_CLASS --> AUTO_PROC
    RRK_CLASS --> AUTO_MODEL
    RRK_CLASS --> AUTO_PROC
    
    CONFIG --> AUTO_MODEL
    WEIGHTS --> AUTO_MODEL
    PROC_CONFIG --> AUTO_PROC
    ADAPTER --> AUTO_MODEL
    
    AUTO_MODEL --> BASE_MODEL
    AUTO_PROC --> PROCESSOR
    AUTO_MODEL --> LORA_LOADED
    
    BASE_MODEL --> EMB_CLASS
    BASE_MODEL --> RRK_CLASS
    PROCESSOR --> EMB_CLASS
    PROCESSOR --> RRK_CLASS
    LORA_LOADED --> EMB_CLASS
    LORA_LOADED --> RRK_CLASS
```

Sources: [README.md:156-169](), [README.md:197-207]()

## Storage Considerations

### Model Size Requirements

| Model Variant | Approximate Disk Space |
|---------------|------------------------|
| Qwen3-VL-Embedding-2B | ~8-10 GB |
| Qwen3-VL-Embedding-8B | ~30-35 GB |
| Qwen3-VL-Reranker-2B | ~8-10 GB |
| Qwen3-VL-Reranker-8B | ~30-35 GB |

**Note**: Actual disk space may vary depending on the storage format (safetensors vs. PyTorch bin files) and whether checkpoints include optimizer states.

### Download Optimization

Both `huggingface-cli` and `modelscope` download tools support:
- **Resumable downloads**: Interrupted downloads can be resumed from where they stopped
- **Concurrent downloads**: Multiple files are downloaded in parallel for faster completion
- **Cache management**: Downloaded files are cached to avoid re-downloading

Sources: [README.md:129-134]()

## Troubleshooting

### Authentication Issues

Some models may require authentication to download:

**Hugging Face:**
```bash
huggingface-cli login
```
Then enter your access token from https://huggingface.co/settings/tokens

**ModelScope:**
Configure your ModelScope token according to ModelScope documentation.

### Network Issues

If downloads fail due to network issues:
1. The download tools automatically retry failed downloads
2. Use a VPN if the platform is restricted in your region
3. Consider switching between Hugging Face and ModelScope platforms

### Disk Space

Ensure sufficient disk space before downloading:
```bash
df -h ./models/
```

Sources: [README.md:136-149]()

## Next Steps

After downloading the models:
1. Verify the download completed successfully by checking that all expected files exist
2. Follow [Quick Start Example](#2.3) to test the downloaded models
3. Review [Transformers Interface](#4.1) or [vLLM Interface](#4.2) for detailed usage instructions
4. Configure advanced options as described in [Advanced Configuration](#4.3)

Sources: [README.md:152-223]()

---

# Page: Quick Start Example

# Quick Start Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page provides minimal working examples to help users generate their first embeddings or rerank documents immediately after completing installation and model download. These examples demonstrate the core functionality of both the embedding and reranking models using the two primary interfaces: Transformers and vLLM.

For detailed installation instructions, see [Installation and Environment Setup](#2.1). For model download procedures, see [Downloading Models](#2.2). For comprehensive usage documentation including advanced parameters, see [Usage Guide](#4).

---

## Prerequisites

Before running these examples, ensure you have:
1. Completed environment setup and activated the virtual environment
2. Downloaded at least one model variant (2B or 8B) for embedding or reranking
3. The model stored in a local directory path (e.g., `./models/Qwen3-VL-Embedding-2B`)

---

## Embedding Model Quick Start

The embedding model accepts single-modal or mixed-modal inputs and produces high-dimensional semantic vectors that can be used for similarity comparison, retrieval, and clustering tasks.

### Transformers Interface

The simplest way to generate embeddings is through the `Qwen3VLEmbedder` class, which provides a unified `process()` method for all input types.

**Minimal Example:**

The following example demonstrates text-only, image-only, and mixed-modal embedding generation:

[README.md:153-178]()

**Key Components:**
- **Model class**: `Qwen3VLEmbedder` from `src.models.qwen3_vl_embedding`
- **Initialization**: Accepts `model_name_or_path` pointing to the downloaded model directory
- **Input format**: List of dictionaries, where each dictionary can contain:
  - `text`: String content
  - `image`: URL, file path, or PIL.Image.Image object
  - `instruction`: Optional task-specific instruction
- **Output**: PyTorch tensor of shape `[num_inputs, embedding_dim]`
- **Similarity calculation**: Cosine similarity via matrix multiplication (`embeddings @ embeddings.T`)

**Code Flow Diagram:**

```mermaid
graph TD
    InputList["Input List of Dicts<br/>{text, image, instruction}"]
    Embedder["Qwen3VLEmbedder<br/>(src.models.qwen3_vl_embedding)"]
    Process["process() method"]
    Processor["Qwen3-VL Processor<br/>(tokenization + image processing)"]
    Model["Base Model Forward Pass<br/>(28 or 36 layers)"]
    EOSExtract["Extract [EOS] token<br/>from last layer"]
    Output["Embeddings Tensor<br/>[batch_size, embed_dim]"]
    Similarity["Cosine Similarity<br/>embeddings @ embeddings.T"]
    
    InputList --> Embedder
    Embedder --> Process
    Process --> Processor
    Processor --> Model
    Model --> EOSExtract
    EOSExtract --> Output
    Output --> Similarity
    
    style Embedder fill:#e8f5e9
    style Process fill:#fff9c4
    style EOSExtract fill:#ffe0b2
```

Sources: [README.md:153-178]()

### vLLM Interface

For high-throughput production deployments, vLLM provides optimized inference with the `LLM` class using `runner="pooling"` mode.

**Minimal Example:**

[README.md:180-224]()

**Key Differences from Transformers:**
- **Model class**: `LLM` from the `vllm` package
- **Initialization**: Requires `runner="pooling"` parameter
- **Input format**: List of dictionaries with:
  - `prompt`: Text string or image placeholder tokens
  - `multi_modal_data`: Dictionary containing image/video data
- **Image placeholders**: Must use special tokens `<|vision_start|><|image_pad|><|vision_end|>`
- **Output**: List of output objects with `.outputs.embedding` attribute
- **Helper function**: `get_image_from_url()` converts URLs to PIL.Image.Image objects

**vLLM Processing Pipeline:**

```mermaid
graph LR
    ImageURL["Image URL"]
    Helper["get_image_from_url()<br/>PIL.Image.Image"]
    Placeholder["Image Placeholder<br/>&lt;|vision_start|&gt;&lt;|image_pad|&gt;&lt;|vision_end|&gt;"]
    InputDict["Input Dict<br/>{prompt, multi_modal_data}"]
    LLM["LLM(model=..., runner='pooling')"]
    Embed["embed() method"]
    Outputs["Output objects<br/>[o.outputs.embedding]"]
    Tensor["torch.tensor()<br/>concatenate embeddings"]
    
    ImageURL --> Helper
    Helper --> InputDict
    Placeholder --> InputDict
    InputDict --> LLM
    LLM --> Embed
    Embed --> Outputs
    Outputs --> Tensor
    
    style LLM fill:#e3f2fd
    style Embed fill:#fff9c4
    style Helper fill:#f3e5f5
```

Sources: [README.md:180-224]()

---

## Reranking Model Quick Start

The reranking model accepts query-document pairs and produces relevance scores by predicting the probability of special `yes`/`no` tokens, enabling precise relevance judgments for retrieved candidates.

### Transformers Interface

The `Qwen3VLReranker` class provides a straightforward interface for query-document pair scoring.

**Minimal Example:**

[README.md:228-256]()

**Key Components:**
- **Model class**: `Qwen3VLReranker` from `src.models.qwen3_vl_reranker`
- **Initialization**: Similar to embedding model, accepts `model_name_or_path`
- **Input format**: Single dictionary containing:
  - `query`: A multimodal object (text and/or image/video)
  - `documents`: List of multimodal objects to score against the query
  - `instruction`: Optional task description
  - `fps`: Frame sampling rate for video files
  - `max_frames`: Maximum number of frames to sample from videos
- **Output**: List of relevance scores (one per document)

**Input Structure Table:**

| Key | Type | Description | Required |
|-----|------|-------------|----------|
| `instruction` | str | Task description for relevance evaluation | No |
| `query` | dict | Multimodal object with text/image/video keys | Yes |
| `documents` | list[dict] | List of multimodal objects to rank | Yes |
| `fps` | float | Video frame sampling rate (frames per second) | No |
| `max_frames` | int | Maximum video frames to process | No |

**Reranker Processing Flow:**

```mermaid
graph TD
    Query["Query Object<br/>{text: 'A woman playing...'}"]
    Docs["Documents List<br/>[{text}, {image}, {text+image}]"]
    Input["Input Dict<br/>{query, documents, instruction, fps, max_frames}"]
    Reranker["Qwen3VLReranker<br/>(src.models.qwen3_vl_reranker)"]
    Process["process() method"]
    Pairs["Form Query-Doc Pairs<br/>(Query, Doc_1), (Query, Doc_2), ..."]
    CrossAttn["Cross-Attention Processing<br/>(single-tower joint encoding)"]
    YesNoProb["Predict yes/no Token Probabilities<br/>score = P(yes) / (P(yes) + P(no))"]
    Scores["Relevance Scores<br/>[score_1, score_2, score_3]"]
    
    Query --> Input
    Docs --> Input
    Input --> Reranker
    Reranker --> Process
    Process --> Pairs
    Pairs --> CrossAttn
    CrossAttn --> YesNoProb
    YesNoProb --> Scores
    
    style Reranker fill:#ffebee
    style Process fill:#fff9c4
    style CrossAttn fill:#e1f5fe
    style YesNoProb fill:#ffe0b2
```

Sources: [README.md:228-256]()

### vLLM Interface

The vLLM interface for reranking requires additional configuration through `hf_overrides` to enable sequence classification mode.

**Minimal Example:**

[README.md:258-299]()

**Key Components:**
- **Model initialization**: Requires `hf_overrides` dictionary with:
  - `architectures`: `["Qwen3VLForSequenceClassification"]`
  - `classifier_from_token`: `["no", "yes"]`
  - `is_original_qwen3_reranker`: `True`
- **Input format**: Different from Transformers:
  - `query`: Plain text string
  - `documents`: Dictionary with `content` list containing typed objects
- **Document types**: Each document element has:
  - `type`: One of `"text"`, `"image_url"`, or `"video_url"`
  - Type-specific keys: `text`, `image_url.url`, or `video_url.url`
- **Scoring method**: `model.score(query, documents)` returns list of output objects
- **Output extraction**: Access scores via `[output.outputs.score for output in outputs]`

**vLLM Reranker Architecture:**

```mermaid
graph TB
    Query["Query String<br/>'A woman playing...'"]
    Docs["Documents Dict<br/>{content: [{type, text/url}]}"]
    Config["hf_overrides<br/>{architectures, classifier_from_token, is_original_qwen3_reranker}"]
    LLM["LLM(model=..., runner='pooling', hf_overrides=...)"]
    Score["score() method"]
    Classification["Qwen3VLForSequenceClassification<br/>(sequence classification head)"]
    YesNoTokens["classifier_from_token=['no', 'yes']<br/>extracts yes/no probabilities"]
    Outputs["Output objects<br/>[output.outputs.score]"]
    
    Config --> LLM
    Query --> Score
    Docs --> Score
    LLM --> Score
    Score --> Classification
    Classification --> YesNoTokens
    YesNoTokens --> Outputs
    
    style LLM fill:#e3f2fd
    style Score fill:#fff9c4
    style Classification fill:#ffebee
    style YesNoTokens fill:#ffe0b2
```

Sources: [README.md:258-299]()

---

## Comparison: Transformers vs vLLM

The following table summarizes the key differences between the two interfaces:

| Aspect | Transformers Interface | vLLM Interface |
|--------|----------------------|----------------|
| **Primary Use Case** | Development, prototyping, small-scale tasks | Production, high-throughput serving |
| **Embedding Class** | `Qwen3VLEmbedder` | `LLM(runner="pooling")` |
| **Reranker Class** | `Qwen3VLReranker` | `LLM(runner="pooling", hf_overrides=...)` |
| **Method Names** | `process()` for both | `embed()` for embedding, `score()` for reranking |
| **Input Format** | Flexible dict with text/image keys | Structured with prompt/multi_modal_data |
| **Image Handling** | Automatic (URL/path/PIL) | Requires placeholder tokens and explicit multi_modal_data |
| **Configuration** | Direct initialization parameters | Requires hf_overrides for reranking |
| **Output Format** | Direct tensors/lists | Output objects with nested attributes |

Sources: [README.md:149-299]()

---

## Next Steps

After running these quick start examples:

1. **Experiment with multimodal inputs**: Try combining text with images or videos in single objects
2. **Adjust video parameters**: Test different `fps` and `max_frames` values for video processing
3. **Enable optimizations**: Add `flash_attention_2` and `torch.bfloat16` for production use
4. **Explore advanced parameters**: See [Advanced Configuration](#4.3) for all available options
5. **Build retrieval pipelines**: See [Two-Stage Retrieval Implementation](#6.3) for end-to-end examples
6. **Review input specifications**: See [Input Format Specifications](#4.4) for comprehensive format details

Sources: [README.md:145-356]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive technical details about the model architectures in the Qwen3-VL-Embedding repository. It covers the design principles, architectural components, and implementation details of both the embedding and reranking models. For practical usage instructions and API details, see [Usage Guide](#4). For initial setup and quick examples, see [Getting Started](#2).

---

## Foundation and Training Paradigm

Both the Qwen3-VL-Embedding and Qwen3-VL-Reranker models are built upon the [Qwen3-VL](https://huggingface.co/collections/Qwen/qwen3-vl) foundation model, which provides powerful multimodal semantic understanding capabilities. These models are trained through a multi-stage training paradigm that leverages the pre-trained vision-language understanding of Qwen3-VL to specialize in retrieval and ranking tasks.

The foundation model provides:
- **Unified multimodal processing**: Text, images, and videos processed through a single transformer architecture
- **Strong semantic understanding**: Pre-trained on large-scale vision-language data
- **Extensible architecture**: Allows specialization for embedding generation and relevance scoring

**Architecture Hierarchy:**

```mermaid
graph TB
    Foundation["Qwen3-VL Foundation Model<br/>Vision-Language Transformer"]
    
    subgraph Specializations["Specialized Retrieval Models"]
        Embedding["Qwen3VLEmbedder<br/>src.models.qwen3_vl_embedding<br/>Dual-Tower Architecture"]
        Reranker["Qwen3VLReranker<br/>src.models.qwen3_vl_reranker<br/>Single-Tower Architecture"]
    end
    
    subgraph Variants["Model Variants"]
        Emb2B["Qwen3-VL-Embedding-2B<br/>28 layers, 2048-dim vectors"]
        Emb8B["Qwen3-VL-Embedding-8B<br/>36 layers, 4096-dim vectors"]
        Rank2B["Qwen3-VL-Reranker-2B<br/>28 layers, scalar scores"]
        Rank8B["Qwen3-VL-Reranker-8B<br/>36 layers, scalar scores"]
    end
    
    Foundation --> Embedding
    Foundation --> Reranker
    
    Embedding --> Emb2B
    Embedding --> Emb8B
    Reranker --> Rank2B
    Reranker --> Rank8B
```

**Sources:** [README.md:36-38](), [README.md:92]()

---

## Model Specifications

The following table summarizes the technical specifications of all model variants:

| Model | Size | Layers | Sequence Length | Embedding Dimension | Quantization Support | MRL Support | Instruction Aware |
|---|---|---|---|---|---|---|---|
| **Qwen3-VL-Embedding-2B** | 2B | 28 | 32K | 2048 | ✅ | ✅ | ✅ |
| **Qwen3-VL-Embedding-8B** | 8B | 36 | 32K | 4096 | ✅ | ✅ | ✅ |
| **Qwen3-VL-Reranker-2B** | 2B | 28 | 32K | - | - | - | ✅ |
| **Qwen3-VL-Reranker-8B** | 8B | 36 | 32K | - | - | - | ✅ |

**Key Observations:**
- **Layer scaling**: The 8B variants have 8 additional transformer layers (36 vs 28), providing deeper semantic processing
- **Embedding dimensions**: Scale proportionally with model size (2048 for 2B, 4096 for 8B)
- **Context length**: All models support up to 32K tokens, enabling long multimodal documents
- **Instruction awareness**: All models can accept task-specific instructions to guide representation

**Sources:** [README.md:63-68]()

---

## Qwen3-VL-Embedding: Dual-Tower Architecture

### Architecture Design

The embedding model implements a **dual-tower architecture** optimized for efficient large-scale retrieval. This design enables independent encoding of queries and documents, which is essential for scalable search systems.

**Core Design Principle:**

```mermaid
graph LR
    subgraph DualTower["Dual-Tower Architecture"]
        Input1["Query Input<br/>(text/image/video/mixed)"]
        Input2["Document Input<br/>(text/image/video/mixed)"]
        
        Tower1["Qwen3-VL Transformer<br/>Independent Encoding<br/>28 or 36 layers"]
        Tower2["Qwen3-VL Transformer<br/>Independent Encoding<br/>28 or 36 layers"]
        
        EOS1["[EOS] Token<br/>Last Layer Hidden State"]
        EOS2["[EOS] Token<br/>Last Layer Hidden State"]
        
        Vec1["Query Vector<br/>2048-d or 4096-d"]
        Vec2["Document Vector<br/>2048-d or 4096-d"]
        
        Similarity["Cosine Similarity<br/>dot product / norms"]
    end
    
    Input1 --> Tower1
    Input2 --> Tower2
    
    Tower1 --> EOS1
    Tower2 --> EOS2
    
    EOS1 --> Vec1
    EOS2 --> Vec2
    
    Vec1 --> Similarity
    Vec2 --> Similarity
```

**Key Architectural Properties:**

1. **Independent Encoding**: Each input is processed separately through the transformer, with no cross-attention between inputs. This allows:
   - **Offline document processing**: Documents can be encoded once and cached
   - **Sub-linear search complexity**: Using approximate nearest neighbor algorithms
   - **Batch processing efficiency**: Documents encoded in parallel

2. **EOS Token Extraction**: The final semantic representation is extracted from the hidden state of the `[EOS]` token at the last transformer layer. This token acts as a pooling mechanism, aggregating information from all preceding tokens (both text and vision tokens).

3. **Shared Weight Architecture**: Both "towers" use the same transformer weights—the term "dual-tower" refers to the processing flow, not weight duplication. This ensures consistent semantic space across queries and documents.

**Implementation Reference:**

The `Qwen3VLEmbedder` class in [src/models/qwen3_vl_embedding.py]() implements this architecture. Key initialization parameters include:

```python
Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,           # Default context length
    min_pixels=4096,           # Minimum pixels for input images
    max_pixels=1843200,        # Maximum pixels (1280×1440 resolution)
    total_pixels=7864320,      # Maximum total video pixels
    fps=1.0,                   # Video sampling frame rate
    num_frames=64,             # Default frames for video sequences
    max_frames=64,             # Maximum frames for video input
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

The `.process()` method accepts a list of multimodal objects and returns normalized embedding vectors [README.md:176-177]().

**Sources:** [README.md:72-75](), [README.md:155-177](), [README.md:342-355]()

---

### Unified Representation Space

The embedding model maps all input modalities into a **unified semantic vector space** where:
- **Same-modality similarity**: Text-to-text, image-to-image comparisons work naturally
- **Cross-modal similarity**: Text-to-image, video-to-text comparisons are semantically meaningful
- **Mixed-modal inputs**: Inputs combining multiple modalities (e.g., text + image) are supported

This unified space is achieved through the multimodal pre-training of Qwen3-VL, which learns joint representations across modalities.

**Representation Space Properties:**

```mermaid
graph TD
    subgraph UnifiedSpace["Unified Semantic Vector Space<br/>(2048-d or 4096-d)"]
        TextVec["Text Embeddings"]
        ImageVec["Image Embeddings"]
        VideoVec["Video Embeddings"]
        MixedVec["Mixed-Modal Embeddings"]
    end
    
    TextVec -.->|"cosine similarity"| ImageVec
    TextVec -.->|"cosine similarity"| VideoVec
    ImageVec -.->|"cosine similarity"| VideoVec
    MixedVec -.->|"cosine similarity"| TextVec
    MixedVec -.->|"cosine similarity"| ImageVec
    MixedVec -.->|"cosine similarity"| VideoVec
```

**Sources:** [README.md:46-47](), [README.md:164-177]()

---

### Model Variants Comparison

| Specification | 2B Variant | 8B Variant |
|---------------|------------|------------|
| **Model Path** | `Qwen/Qwen3-VL-Embedding-2B` | `Qwen/Qwen3-VL-Embedding-8B` |
| **Transformer Layers** | 28 | 36 |
| **Embedding Dimension** | 2048 | 4096 |
| **Parameters** | ~2 billion | ~8 billion |
| **MMEB-V2 Score** | 73.2 | 77.8 |
| **MMTEB Score** | 63.87 | 67.88 |
| **Use Case** | Fast inference, resource-constrained environments | Maximum accuracy, production systems |

The 8B variant consistently outperforms the 2B variant across all benchmarks (+4.6 points on MMEB-V2, +4.01 points on MMTEB), demonstrating effective scaling of multimodal understanding with model size.

**Sources:** [README.md:63-68](), [README.md:402-424]()

---

## Qwen3-VL-Reranker: Single-Tower Architecture

### Architecture Design

The reranker model implements a **single-tower architecture** optimized for precise relevance scoring. Unlike the embedding model's independent encoding, the reranker jointly processes query-document pairs, enabling deep cross-attention interactions.

**Core Design Principle:**

```mermaid
graph TB
    subgraph SingleTower["Single-Tower Architecture"]
        Query["Query<br/>(text/image/video/mixed)"]
        Doc["Document<br/>(text/image/video/mixed)"]
        
        Concat["Concatenated Token Sequence<br/>[query_tokens] [doc_tokens] [EOS]"]
        
        Transformer["Qwen3-VL Transformer<br/>Joint Processing<br/>Cross-Attention Between Query and Doc<br/>28 or 36 layers"]
        
        FinalState["Final Hidden States<br/>All Token Positions"]
        
        Classifier["Classification Head<br/>Predicts Token Probabilities"]
        
        YesNo["P(yes) and P(no)<br/>Special Token Logits"]
        
        Score["Relevance Score<br/>Normalized Probability"]
    end
    
    Query --> Concat
    Doc --> Concat
    
    Concat --> Transformer
    Transformer --> FinalState
    FinalState --> Classifier
    Classifier --> YesNo
    YesNo --> Score
```

**Key Architectural Properties:**

1. **Joint Processing**: The query and document are concatenated into a single token sequence and processed together. This enables:
   - **Cross-attention**: Query tokens attend to document tokens and vice versa
   - **Deep interaction**: Information flows bidirectionally across all transformer layers
   - **Semantic alignment**: Fine-grained matching between query and document elements

2. **Pointwise Scoring**: Each query-document pair receives an independent relevance score. This contrasts with listwise or pairwise ranking approaches.

3. **Yes/No Token Classification**: The model predicts the probability of generating `yes` and `no` tokens, which represent relevance and irrelevance. The score is derived from these probabilities.

**Implementation Reference:**

The `Qwen3VLReranker` class in [src/models/qwen3_vl_reranker.py]() implements this architecture. The `.process()` method accepts a dictionary with query and documents:

```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "A woman playing with her dog on a beach at sunset."},
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/..."},
        {"text": "...", "image": "..."}  # Mixed-modal document
    ],
    "fps": 1.0, 
    "max_frames": 64
}
scores = model.process(inputs)
```

**Sources:** [README.md:77-80](), [README.md:232-256]()

---

### Relevance Scoring Mechanism

The reranker's scoring mechanism differs fundamentally from the embedding model's cosine similarity:

**Scoring Process:**

```mermaid
graph LR
    Input["Query-Document Pair<br/>Concatenated Sequence"]
    
    Transformer["Joint Transformer Processing<br/>Full Cross-Attention"]
    
    Logits["Output Logits<br/>for All Vocabulary Tokens"]
    
    YesToken["P(yes token)<br/>Relevance Probability"]
    NoToken["P(no token)<br/>Irrelevance Probability"]
    
    Normalize["Normalization<br/>P(yes) / (P(yes) + P(no))"]
    
    Score["Final Relevance Score<br/>[0, 1] range"]
    
    Input --> Transformer
    Transformer --> Logits
    Logits --> YesToken
    Logits --> NoToken
    YesToken --> Normalize
    NoToken --> Normalize
    Normalize --> Score
```

**Scoring Formula:**

The relevance score is computed as:
```
score = P(yes) / (P(yes) + P(no))
```

Where `P(yes)` and `P(no)` are the softmax probabilities of the `yes` and `no` tokens in the model's vocabulary.

**vLLM Configuration:**

When using vLLM for reranking, the `hf_overrides` parameter specifies the classification tokens [README.md:267-271]():

```python
hf_overrides={
    "architectures": ["Qwen3VLForSequenceClassification"],
    "classifier_from_token": ["no", "yes"],
    "is_original_qwen3_reranker": True,
}
```

**Comparison: Reranker vs Embedding Scoring:**

| Aspect | Embedding Model (Cosine Similarity) | Reranker Model (Yes/No Probability) |
|--------|-------------------------------------|-------------------------------------|
| **Computation** | Independent encoding + dot product | Joint processing + classification |
| **Complexity** | O(1) per pair (vectors pre-computed) | O(n) for n documents (full forward pass) |
| **Interaction Depth** | No cross-attention | Full cross-attention across layers |
| **Score Range** | [-1, 1] (cosine similarity) | [0, 1] (probability) |
| **Use Case** | Initial recall from large corpus | Precision reranking of top-K candidates |

**Sources:** [README.md:77-80](), [README.md:267-271]()

---

### Model Variants Performance

| Specification | 2B Variant | 8B Variant |
|---------------|------------|------------|
| **Model Path** | `Qwen/Qwen3-VL-Reranker-2B` | `Qwen/Qwen3-VL-Reranker-8B` |
| **Transformer Layers** | 28 | 36 |
| **Parameters** | ~2 billion | ~8 billion |
| **MMEB-V2 (Retrieval Avg)** | 75.1 | 79.2 |
| **MMEB-V2 (Image Retrieval)** | 73.8 | 80.7 |
| **MMEB-V2 (VisDoc Retrieval)** | 83.4 | 86.3 |
| **JinaVDR** | 80.9 | 83.6 |
| **ViDoRe v3** | 60.8 | 66.7 |

**Key Observation:** Both reranker variants outperform their corresponding embedding models on retrieval tasks (e.g., 8B reranker: 79.2 vs 8B embedding: 77.8 on MMEB-V2 retrieval), validating the two-stage architecture design where the reranker provides precision refinement.

**Sources:** [README.md:63-68](), [README.md:430-435]()

---

## Multimodal Input Processing

### Token Sequence Construction

Both models process multimodal inputs by converting them into unified token sequences. This section details how text, images, videos, and mixed-modal inputs are transformed into tokens that the transformer can process.

**Processing Pipeline:**

```mermaid
graph TB
    subgraph Inputs["Multimodal Input Types"]
        TextIn["Text Input<br/>String"]
        ImageIn["Image Input<br/>Path/URL/PIL.Image"]
        VideoIn["Video Input<br/>Path/URL/Frame Sequence"]
        MixedIn["Mixed Input<br/>Text + Image + Video"]
    end
    
    subgraph Processor["Qwen3VLProcessor"]
        Tokenizer["Text Tokenizer<br/>Converts text to token IDs"]
        ImageProc["Image Processor<br/>min_pixels: 4096<br/>max_pixels: 1843200"]
        VideoProc["Video Processor<br/>fps: 1.0<br/>max_frames: 64<br/>total_pixels: 7864320"]
    end
    
    subgraph Tokens["Token Sequence"]
        TextTokens["Text Token IDs"]
        VisionStart["&lt;|vision_start|&gt;<br/>Special Token"]
        ImagePad["&lt;|image_pad|&gt; × N<br/>Vision Token Placeholders"]
        VisionEnd["&lt;|vision_end|&gt;<br/>Special Token"]
        EOSToken["[EOS] Token<br/>Sequence Terminator"]
    end
    
    subgraph Model["Model Processing"]
        Transformer["Transformer Layers<br/>Process all tokens"]
        EOSExtract["Extract [EOS] Hidden State<br/>(Embedding Model)"]
        FullSeq["Process Full Sequence<br/>(Reranker Model)"]
    end
    
    TextIn --> Tokenizer
    ImageIn --> ImageProc
    VideoIn --> VideoProc
    MixedIn --> Tokenizer
    MixedIn --> ImageProc
    MixedIn --> VideoProc
    
    Tokenizer --> TextTokens
    ImageProc --> VisionStart
    ImageProc --> ImagePad
    ImageProc --> VisionEnd
    VideoProc --> VisionStart
    VideoProc --> ImagePad
    VideoProc --> VisionEnd
    
    TextTokens --> Transformer
    VisionStart --> Transformer
    ImagePad --> Transformer
    VisionEnd --> Transformer
    
    Transformer --> EOSToken
    EOSToken --> EOSExtract
    EOSToken --> FullSeq
```

**Sources:** [README.md:304-335]()

---

### Vision Token Representation

Images and videos are represented using special vision tokens that delimit visual content within the token sequence:

**Vision Token Structure:**
- `<|vision_start|>`: Marks the beginning of visual content
- `<|image_pad|>`: Placeholder tokens representing visual patches (repeated N times based on image resolution)
- `<|vision_end|>`: Marks the end of visual content

**Example Token Sequence for Mixed-Modal Input:**

```
Text describing the query <|vision_start|> <|image_pad|> <|image_pad|> ... <|image_pad|> <|vision_end|> Additional text context [EOS]
```

The number of `<|image_pad|>` tokens depends on the image resolution, with constraints defined by `min_pixels` and `max_pixels`.

**vLLM Image Placeholder Usage:**

When using vLLM, the image placeholder must be explicitly included [README.md:202-217]():

```python
image_placeholder = "<|vision_start|><|image_pad|><|vision_end|>"
inputs = [{
    "prompt": image_placeholder,
    "multi_modal_data": {"image": image},
}]
```

**Sources:** [README.md:202](), [README.md:304-313]()

---

### Processing Parameters

The following parameters control how multimodal inputs are processed:

**Image Processing Parameters:**

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `min_pixels` | 4096 | Minimum pixels for input images (approx. 64×64) |
| `max_pixels` | 1843200 | Maximum pixels for images (equivalent to 1280×1440) |

**Video Processing Parameters:**

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `fps` | 1.0 | Frame sampling rate (frames per second) when input is video file |
| `num_frames` | 64 | Default number of frames when input is frame sequence |
| `max_frames` | 64 | Maximum number of frames for video input |
| `total_pixels` | 7864320 | Maximum total pixels for videos (multiplied by 2 internally) |

**Effective Video Resolution:**

For a 16-frame video with `total_pixels=7864320`:
- Per-frame budget: 7864320 / 16 = 491520 pixels
- Internally doubled: 491520 × 2 = 983040 pixels per frame
- Approximate resolution: 1280×768 per frame

**Context Length:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `max_length` | 8192 (default) | Maximum token sequence length |
| Supported | up to 32K | All models support 32K token sequences |

**Sources:** [README.md:342-355](), [README.md:318-335]()

---

### Multimodal Object Format

Both models accept inputs as **multimodal objects**—dictionaries that can contain any combination of modalities.

**Supported Keys:**

- **`text`**: String input
- **`image`**: Image input, supports:
  - Local file path (string)
  - URL (string)
  - `PIL.Image.Image` object
- **`video`**: Video input, supports:
  - Local file path (string)
  - URL (string)
  - Sequence of video frames (list)
- **`instruction`**: Optional task description (default: "Represent the user's input")

**Example Multimodal Objects:**

```python
# Text-only
{"text": "A woman playing with her dog on a beach at sunset."}

# Image-only
{"image": "https://example.com/image.jpg"}

# Text with instruction
{
    "text": "Find similar documents",
    "instruction": "Retrieve relevant passages for the query"
}

# Mixed-modal (text + image)
{
    "text": "A woman shares a joyful moment with her golden retriever...",
    "image": "path/to/local/image.jpg"
}

# Video with sampling parameters
{
    "video": "path/to/video.mp4",
    "fps": 2.0,
    "max_frames": 32
}
```

**Sources:** [README.md:304-335]()

---

## Architecture Comparison Summary

The following table summarizes the key differences between the embedding and reranking architectures:

| Feature | Qwen3-VL-Embedding | Qwen3-VL-Reranker |
|---------|-------------------|-------------------|
| **Architecture Type** | Dual-Tower | Single-Tower |
| **Input Format** | Single multimodal object | Query-document pair |
| **Processing** | Independent encoding | Joint processing with cross-attention |
| **Output** | Dense vector (2048-d or 4096-d) | Relevance score (0-1 range) |
| **Scoring Method** | Cosine similarity | Yes/no token probability |
| **Computational Cost** | O(1) per pair (after encoding) | O(n) for n documents |
| **Use Case** | Initial recall from large corpus | Precision reranking of top-K |
| **Scalability** | Enables billion-scale search | Limited to hundreds of candidates |
| **Cacheability** | Documents encoded offline | Requires online computation |
| **Code Class** | `Qwen3VLEmbedder` | `Qwen3VLReranker` |
| **vLLM Runner** | `runner="pooling"` | `runner="pooling"` with `hf_overrides` |
| **vLLM Method** | `.embed()` | `.score()` |

**Sources:** [README.md:84-90](), [README.md:145-299]()

---

## Two-Stage Retrieval Integration

The embedding and reranking models are designed to work together in a two-stage pipeline:

```mermaid
graph LR
    subgraph Stage1["Stage 1: Recall (Embedding)"]
        Corpus["Document Corpus<br/>(millions of documents)"]
        OfflineEncode["Offline Encoding<br/>Qwen3VLEmbedder.process()"]
        VectorDB["Vector Database<br/>Cached embeddings"]
        Query1["Query Encoding<br/>Qwen3VLEmbedder.process()"]
        Search["ANN Search<br/>cosine similarity"]
        TopK["Top-K Candidates<br/>(e.g., K=100)"]
    end
    
    subgraph Stage2["Stage 2: Rerank (Reranker)"]
        Pairs["Query-Document Pairs<br/>(K pairs)"]
        Rerank["Joint Processing<br/>Qwen3VLReranker.process()"]
        Scores["Relevance Scores<br/>(K scores)"]
        Final["Final Ranked Results<br/>(top N results)"]
    end
    
    Corpus --> OfflineEncode
    OfflineEncode --> VectorDB
    Query1 --> Search
    VectorDB --> Search
    Search --> TopK
    
    TopK --> Pairs
    Pairs --> Rerank
    Rerank --> Scores
    Scores --> Final
```

This architecture balances efficiency (Stage 1) with precision (Stage 2), enabling both scalable and accurate multimodal retrieval.

**Sources:** [README.md:36-38](), High-level diagrams provided in context

---

# Page: Qwen3-VL-Embedding Model

# Qwen3-VL-Embedding Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the Qwen3-VL-Embedding model architecture, its design principles, and how it generates semantic embeddings for multimodal inputs. The embedding model is designed for the initial recall stage in a two-stage retrieval pipeline, enabling efficient similarity search across text, images, videos, and mixed-modal content.

For detailed information about the dual-tower architecture design, see [Dual-Tower Architecture](#3.1.1). For specifications and performance comparisons between model variants, see [Model Variants and Specifications](#3.1.2). For the complementary reranking model used in the precision stage, see [Qwen3-VL-Reranker Model](#3.2).

---

## Model Purpose and Design Goals

The Qwen3-VL-Embedding model serves as the **first-stage retrieval component** in multimodal information retrieval systems. Its primary design goals are:

1. **Efficient Encoding**: Independent processing of queries and documents enables offline encoding and caching
2. **Unified Representation**: All modalities (text, images, videos) are mapped to a shared semantic vector space
3. **Scalability**: Fixed-size embeddings support sub-linear search complexity using vector databases
4. **Multimodal Versatility**: Single architecture handles diverse input types without modality-specific components

The model builds upon the Qwen3-VL foundation model, leveraging its pre-trained multimodal understanding capabilities and extending them for retrieval tasks through specialized training.

**Sources:** [README.md:34-48](), [README.md:59-93]()

---

## Model Variants

The Qwen3-VL-Embedding model is available in two sizes:

| Variant | Parameters | Layers | Embedding Dimension | Context Length |
|---------|-----------|--------|---------------------|----------------|
| **Qwen3-VL-Embedding-2B** | 2B | 28 | 2048 | 32K tokens |
| **Qwen3-VL-Embedding-8B** | 8B | 36 | 4096 | 32K tokens |

Both variants support:
- ✅ Quantization for efficient deployment
- ✅ Matryoshka Representation Learning (MRL) for flexible dimensions
- ✅ Instruction-aware encoding for task-specific optimization
- ✅ 30+ languages

**Sources:** [README.md:63-68]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph Input["Input Layer"]
        TextIn["Text Input<br/>(String)"]
        ImageIn["Image Input<br/>(Path/URL/PIL)"]
        VideoIn["Video Input<br/>(Path/URL/Frames)"]
        MixedIn["Mixed-Modal Input<br/>(Text + Image/Video)"]
        InstIn["Instruction<br/>(Optional)"]
    end
    
    subgraph Processor["Qwen3-VL Processor"]
        Tokenizer["Text Tokenization"]
        ImgProc["Image Processing<br/>min_pixels: 4096<br/>max_pixels: 1843200"]
        VidProc["Video Sampling<br/>fps, max_frames"]
        VisionTokens["Vision Token Insertion<br/>&lt;|vision_start|&gt;<br/>&lt;|image_pad|&gt;<br/>&lt;|vision_end|&gt;"]
    end
    
    subgraph Model["Qwen3VLEmbedder<br/>(Dual-Tower Architecture)"]
        Encoder["Transformer Encoder<br/>28 or 36 layers"]
        LastLayer["Last Layer<br/>Hidden States"]
        EOSExtract["[EOS] Token Extraction"]
    end
    
    subgraph Output["Output"]
        Embedding["Semantic Vector<br/>2048d (2B) or 4096d (8B)"]
    end
    
    TextIn --> Tokenizer
    ImageIn --> ImgProc
    VideoIn --> VidProc
    MixedIn --> Tokenizer
    MixedIn --> ImgProc
    MixedIn --> VidProc
    InstIn --> Tokenizer
    
    Tokenizer --> VisionTokens
    ImgProc --> VisionTokens
    VidProc --> VisionTokens
    
    VisionTokens --> Encoder
    Encoder --> LastLayer
    LastLayer --> EOSExtract
    EOSExtract --> Embedding
```

**Diagram: Qwen3-VL-Embedding Model Data Flow**

The embedding model follows a **single-tower encoding** pattern where each input is processed independently. The "dual-tower" terminology refers to the system-level architecture where queries and documents are encoded separately using the same model, not to internal model structure.

**Sources:** [README.md:72-75](), [README.md:149-178]()

---

## Embedding Extraction Process

The Qwen3-VL-Embedding model extracts semantic embeddings using the following process:

### 1. Input Processing

The `Qwen3VLEmbedder` class accepts multimodal objects containing text, images, videos, or combinations thereof. Each input is transformed into a unified token sequence by the Qwen3-VL processor:

```
Input: {"text": "A woman with her dog", "image": "path/to/image.jpg"}
       ↓
Tokens: [text_tokens] <|vision_start|> <|image_pad|>... <|vision_end|> [more_text] [EOS]
```

**Sources:** [README.md:164-174](), [README.md:304-336]()

### 2. Transformer Encoding

The unified token sequence passes through the Qwen3-VL transformer encoder (28 or 36 layers depending on variant). Each layer applies self-attention and feed-forward transformations, building contextualized representations that capture both textual and visual semantics.

### 3. [EOS] Token Extraction

The model extracts the **hidden state vector corresponding to the `[EOS]` token from the last layer** as the final semantic representation. This single vector serves as the embedding for the entire multimodal input.

```
Last Layer Hidden States: [hidden_1, hidden_2, ..., hidden_N, hidden_EOS]
                                                              ↓
                                               Embedding Vector (2048d or 4096d)
```

This design choice is critical for retrieval efficiency:
- **Fixed-size output**: Regardless of input length or modality mix, the output is always a single vector
- **Contextual representation**: The [EOS] token has attended to all input tokens via self-attention
- **Independent encoding**: Each input is encoded without requiring other inputs to be present

**Sources:** [README.md:74]()

---

## Code Integration

```mermaid
graph LR
    subgraph UserCode["User Code"]
        UserInput["Multimodal Input<br/>List[Dict]"]
        UserEmbed["embeddings"]
    end
    
    subgraph ModelClass["src/models/qwen3_vl_embedding.py"]
        Qwen3VLEmbedder["Qwen3VLEmbedder<br/>__init__()"]
        ProcessMethod["process()<br/>method"]
    end
    
    subgraph HFIntegration["Hugging Face Integration"]
        AutoModel["AutoModel.from_pretrained()"]
        AutoProcessor["AutoProcessor.from_pretrained()"]
        ForwardPass["model.forward()"]
    end
    
    subgraph Storage["Vector Database"]
        VectorDB["Cached Embeddings<br/>(FAISS, Milvus, etc.)"]
    end
    
    UserInput --> Qwen3VLEmbedder
    Qwen3VLEmbedder --> ProcessMethod
    ProcessMethod --> AutoModel
    ProcessMethod --> AutoProcessor
    AutoProcessor --> ForwardPass
    AutoModel --> ForwardPass
    ForwardPass --> UserEmbed
    UserEmbed --> VectorDB
```

**Diagram: Code Entity Integration Flow**

### Transformers Interface

The primary interface is the `Qwen3VLEmbedder` class:

```python
# Initialize the embedder
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)

# Process inputs
inputs = [
    {"text": "query text", "instruction": "Retrieve relevant documents"},
    {"image": "path/to/image.jpg"},
    {"text": "description", "video": "path/to/video.mp4", "fps": 1.0}
]

embeddings = model.process(inputs)  # Returns torch.Tensor of shape [3, embedding_dim]
```

**Sources:** [README.md:153-178]()

### vLLM Interface

For high-throughput production deployments, vLLM provides an optimized serving interface:

```python
from vllm import LLM

model = LLM(model="Qwen/Qwen3-VL-Embedding-2B", runner="pooling")

outputs = model.embed(inputs)
embeddings = torch.tensor([o.outputs.embedding for o in outputs])
```

The `runner="pooling"` parameter configures vLLM to extract pooled embeddings rather than generating tokens.

**Sources:** [README.md:180-224]()

---

## Unified Representation Space

The Qwen3-VL-Embedding model maps all input modalities into a **unified semantic vector space** where:

1. **Semantic similarity is preserved**: Inputs with similar meanings produce similar embeddings, regardless of modality
2. **Cross-modal alignment**: Text descriptions and corresponding images/videos are embedded near each other
3. **Cosine similarity is meaningful**: Distance metrics in embedding space correlate with semantic relevance

```mermaid
graph TB
    subgraph Inputs["Diverse Inputs"]
        T1["Text: 'A dog on beach'"]
        T2["Text: 'Woman with pet'"]
        I1["Image: Dog photo"]
        V1["Video: Beach scene"]
        M1["Mixed: Text + Image"]
    end
    
    subgraph EmbeddingSpace["Unified Embedding Space<br/>(2048d or 4096d)"]
        direction LR
        E1["[v1_1, v1_2, ..., v1_n]"]
        E2["[v2_1, v2_2, ..., v2_n]"]
        E3["[v3_1, v3_2, ..., v3_n]"]
        E4["[v4_1, v4_2, ..., v4_n]"]
        E5["[v5_1, v5_2, ..., v5_n]"]
    end
    
    subgraph Similarity["Similarity Computation"]
        Cosine["Cosine Similarity<br/>embeddings @ embeddings.T"]
        Scores["Relevance Scores<br/>[-1.0, 1.0]"]
    end
    
    T1 --> E1
    T2 --> E2
    I1 --> E3
    V1 --> E4
    M1 --> E5
    
    E1 --> Cosine
    E2 --> Cosine
    E3 --> Cosine
    E4 --> Cosine
    E5 --> Cosine
    
    Cosine --> Scores
```

**Diagram: Unified Representation Space Concept**

### Example: Cross-Modal Similarity

```python
inputs = [
    {"text": "A woman playing with her dog on a beach at sunset."},
    {"image": "https://example.com/dog_beach.jpeg"},
    {"text": "A cat sleeping indoors."}
]

embeddings = model.process(inputs)  # Shape: [3, embedding_dim]
similarity_matrix = embeddings @ embeddings.T

# High similarity between text[0] and image[1] (same concept)
# Low similarity between text[0] and text[2] (different concepts)
```

The unified space enables:
- **Text-to-image retrieval**: Query with text, retrieve similar images
- **Image-to-text retrieval**: Query with image, retrieve descriptive text
- **Video-text matching**: Find videos matching text descriptions
- **Cross-modal clustering**: Group similar content across modalities

**Sources:** [README.md:44-46](), [README.md:176-178]()

---

## Key Features and Capabilities

### Matryoshka Representation Learning (MRL)

The model supports **flexible embedding dimensions** through MRL training. This allows using truncated embeddings (e.g., first 512 dimensions of 2048) with minimal performance degradation, enabling storage/compute tradeoffs.

### Quantization Support

Both model variants support quantized embeddings, reducing memory footprint and accelerating similarity search while maintaining retrieval quality.

### Instruction-Aware Encoding

The model accepts optional `instruction` parameters to guide embedding generation for specific tasks:

```python
inputs = [{
    "text": "quantum computing basics",
    "instruction": "Represent this query for scientific article retrieval"
}]
```

This allows task-specific optimization without fine-tuning.

### Video Processing Parameters

For video inputs, the model provides fine-grained control:

```python
Qwen3VLEmbedder(
    fps=1.0,              # Sample 1 frame per second
    max_frames=64,        # Maximum 64 frames total
    total_pixels=7864320  # Total pixel budget across all frames
)
```

These parameters balance video comprehension quality with computational cost.

**Sources:** [README.md:50-55](), [README.md:318-336](), [README.md:342-355]()

---

## Initialization Parameters

The `Qwen3VLEmbedder` class constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | Required | Path to model checkpoint or HuggingFace model ID |
| `max_length` | int | 8192 | Maximum context length in tokens |
| `min_pixels` | int | 4096 | Minimum pixels for input images |
| `max_pixels` | int | 1843200 | Maximum pixels per image (≈1280×1440) |
| `total_pixels` | int | 7864320 | Maximum total pixels for videos |
| `fps` | float | 1.0 | Default frame sampling rate for video files |
| `num_frames` | int | 64 | Default frames when video input is a frame sequence |
| `max_frames` | int | 64 | Maximum frames for video input |
| `torch_dtype` | torch.dtype | None | Model weight precision (e.g., torch.bfloat16) |
| `attn_implementation` | str | None | Attention implementation (e.g., "flash_attention_2") |

**Sources:** [README.md:342-355]()

---

## Performance Characteristics

The embedding model achieves state-of-the-art performance on multimodal benchmarks:

### MMEB-V2 (78 datasets)

| Model | Size | Image Overall | Video Overall | VisDoc Overall | All |
|-------|------|---------------|---------------|----------------|-----|
| Qwen3-VL-Embedding-2B | 2B | 75.0 | 61.9 | 79.2 | **73.2** |
| Qwen3-VL-Embedding-8B | 8B | 80.1 | 67.1 | 82.4 | **77.8** |

### MMTEB (Text-focused tasks)

| Model | Size | Mean (Task) | Retrieval | STS |
|-------|------|-------------|-----------|-----|
| Qwen3-VL-Embedding-2B | 2B | 63.87 | 67.12 | 74.29 |
| Qwen3-VL-Embedding-8B | 8B | 67.88 | 69.41 | 75.41 |

The 8B variant consistently outperforms the 2B variant across all task categories, demonstrating effective scaling of multimodal understanding with model size.

**Sources:** [README.md:387-424]()

---

## Comparison with Reranker Model

The embedding model differs from the reranker model in fundamental ways:

| Aspect | Embedding Model | Reranker Model |
|--------|-----------------|----------------|
| **Architecture** | Dual-tower (independent encoding) | Single-tower (joint processing) |
| **Input** | Single multimodal object | Query-document pairs |
| **Output** | Fixed-size semantic vector | Relevance score (scalar) |
| **Use Case** | Initial recall, large-scale search | Precision re-ranking, top-K refinement |
| **Efficiency** | High (cacheable, sub-linear search) | Lower (O(n) evaluations for n candidates) |
| **Accuracy** | Good semantic similarity | Superior relevance scoring |

The two models work together in a two-stage pipeline: embeddings cast a wide net efficiently, then the reranker examines top candidates carefully. For implementation details of the reranker, see [Qwen3-VL-Reranker Model](#3.2).

**Sources:** [README.md:84-91]()

---

# Page: Dual-Tower Architecture

# Dual-Tower Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the dual-tower architecture used in the Qwen3-VL-Embedding model for multimodal information retrieval. It covers the architectural design principles, encoding process, pooling strategy, and efficiency benefits that make this approach suitable for large-scale retrieval tasks.

For information about the single-tower architecture used in the Reranker model, see [Single-Tower Architecture](#3.2.1). For details about the model variants and their specifications, see [Model Variants and Specifications](#3.1.2).

---

## Architectural Overview

The dual-tower architecture separates the encoding of queries and documents into independent forward passes through the same model. This design contrasts with cross-encoder (single-tower) architectures where query and document are processed jointly.

```mermaid
graph TB
    subgraph "Dual-Tower Embedding Architecture"
        Q["Query Input<br/>(text/image/video)"]
        D1["Document 1<br/>(text/image/video)"]
        D2["Document 2<br/>(text/image/video)"]
        Dn["Document N<br/>(text/image/video)"]
        
        ENCODER["Qwen3VLEmbedder<br/>Shared Encoder<br/>(28 or 36 layers)"]
        
        Q --> ENCODER
        D1 --> ENCODER
        D2 --> ENCODER
        Dn --> ENCODER
        
        ENCODER --> QE["Query Embedding<br/>(2048d or 4096d)"]
        ENCODER --> D1E["Doc 1 Embedding<br/>(2048d or 4096d)"]
        ENCODER --> D2E["Doc 2 Embedding<br/>(2048d or 4096d)"]
        ENCODER --> DnE["Doc N Embedding<br/>(2048d or 4096d)"]
        
        QE --> SIM["Similarity Computation<br/>(cosine/dot product)"]
        D1E --> SIM
        D2E --> SIM
        DnE --> SIM
        
        SIM --> SCORES["Similarity Scores"]
    end
```

**Dual-Tower Encoding Process**

The key characteristic is that each input (query or document) is independently encoded without knowledge of other inputs. The model produces fixed-size embedding vectors that can be compared using efficient vector operations.

Sources: [README.md:79-82]()

---

## Model Implementation

The dual-tower architecture is implemented in the `Qwen3VLEmbedder` class, which provides the primary interface for generating embeddings.

```mermaid
graph LR
    subgraph "Code Structure"
        EMBED["Qwen3VLEmbedder<br/>(src/models/qwen3_vl_embedding.py)"]
        
        INIT["__init__()<br/>- model_name_or_path<br/>- max_length<br/>- min_pixels/max_pixels<br/>- torch_dtype<br/>- attn_implementation"]
        
        PROCESS["process(inputs)<br/>- Accepts list of dicts<br/>- Returns tensor embeddings"]
        
        BASE["Qwen3VLForConditionalGeneration<br/>(base model)"]
        
        EMBED --> INIT
        EMBED --> PROCESS
        EMBED --> BASE
    end
    
    subgraph "Processing Flow"
        INPUT["Multimodal Input<br/>{text, image, video}"]
        TOKENIZE["Tokenization &<br/>Vision Processing"]
        FORWARD["Forward Pass<br/>Through Encoder"]
        POOL["EOS Token Pooling"]
        OUTPUT["Embedding Vector"]
        
        INPUT --> TOKENIZE
        TOKENIZE --> FORWARD
        FORWARD --> POOL
        POOL --> OUTPUT
    end
    
    EMBED --> INPUT
```

**Key Components**

The `Qwen3VLEmbedder` class wraps the base `Qwen3VLForConditionalGeneration` model and implements the dual-tower encoding logic. Each call to `process()` independently encodes the provided inputs without cross-attention between them.

Sources: [README.md:159-185](), [README.md:275-288]()

---

## Independent Encoding Process

Each input is processed through the full transformer encoder independently. The model handles multimodal inputs by combining text tokens with vision tokens from images or video frames.

```mermaid
graph TB
    subgraph "Single Input Encoding"
        MM["Multimodal Object<br/>{text, image, video}"]
        
        TOK["Text Tokenization<br/>(input_ids, attention_mask)"]
        VIS["Vision Processing<br/>(pixel_values, vision_attention_mask)"]
        
        MM --> TOK
        MM --> VIS
        
        CONCAT["Token Concatenation<br/>(text + vision tokens)"]
        
        TOK --> CONCAT
        VIS --> CONCAT
        
        L1["Transformer Layer 1"]
        L2["Transformer Layer 2"]
        LDOTS["..."]
        LN["Transformer Layer N<br/>(28 layers for 2B)<br/>(36 layers for 8B)"]
        
        CONCAT --> L1
        L1 --> L2
        L2 --> LDOTS
        LDOTS --> LN
        
        HIDDEN["Last Layer<br/>Hidden States<br/>(sequence_length × hidden_dim)"]
        
        LN --> HIDDEN
        
        EOS["Extract EOS Token<br/>Hidden State"]
        
        HIDDEN --> EOS
        
        EMBED["Final Embedding<br/>(2048d or 4096d)"]
        
        EOS --> EMBED
    end
```

**Processing Steps**

1. **Input Preparation**: Text is tokenized, images/videos are converted to pixel tensors
2. **Token Combination**: Text tokens and vision tokens are concatenated into a single sequence
3. **Transformer Encoding**: The combined sequence passes through all transformer layers
4. **Pooling**: The hidden state corresponding to the EOS token is extracted as the final embedding

Sources: [README.md:79-82]()

---

## EOS Token Pooling Strategy

The embedding model uses EOS (end-of-sequence) token pooling to extract the final semantic representation. This differs from other pooling strategies like mean pooling or CLS token pooling.

```mermaid
graph LR
    subgraph "Hidden States Sequence"
        T1["Token 1<br/>Hidden State"]
        T2["Token 2<br/>Hidden State"]
        T3["..."]
        TN["Token N<br/>Hidden State"]
        EOS["EOS Token<br/>Hidden State"]
    end
    
    subgraph "Pooling Operation"
        EXTRACT["Extract<br/>EOS Position"]
        EMB["Embedding<br/>Vector"]
    end
    
    T1 -.-> EXTRACT
    T2 -.-> EXTRACT
    T3 -.-> EXTRACT
    TN -.-> EXTRACT
    EOS --> EXTRACT
    
    EXTRACT --> EMB
    
    style EOS fill:#f0f0f0
    style EXTRACT fill:#f0f0f0
```

**EOS Token Extraction**

The model extracts the hidden state vector corresponding to the EOS token from the last transformer layer. This token position aggregates information from the entire input sequence through the self-attention mechanism, making it a natural choice for representing the semantic content of the input.

The EOS token pooling strategy provides:
- **Sequence-aware representation**: The EOS token has attended to all previous tokens
- **Consistent dimensionality**: Always produces a fixed-size vector regardless of input length
- **Model compatibility**: Leverages the pre-training objective where EOS marks sequence boundaries

Sources: [README.md:81]()

---

## Efficiency Benefits

The dual-tower architecture provides significant efficiency advantages for large-scale retrieval systems compared to single-tower architectures.

| Aspect | Dual-Tower (Embedding) | Single-Tower (Reranker) |
|--------|------------------------|-------------------------|
| **Encoding Independence** | Query and documents encoded separately | Query-document pairs encoded jointly |
| **Document Pre-computation** | Documents can be encoded offline once | Documents must be re-encoded for each query |
| **Similarity Computation** | Fast vector operations (cosine, dot product) | Requires full model forward pass |
| **Scaling** | O(N) for N documents | O(N × Q) for N documents and Q queries |
| **Index Support** | Compatible with vector databases (FAISS, Milvus) | Not compatible with vector indices |
| **Typical Use Case** | Initial recall from millions of documents | Reranking top-K candidates (K ≈ 100) |

**Retrieval Pipeline Position**

```mermaid
graph LR
    Q["Query"]
    CORPUS["Document Corpus<br/>(Millions)"]
    
    Q --> EMBED_Q["Encode Query<br/>(Dual-Tower)"]
    CORPUS --> EMBED_D["Encode Documents<br/>(Pre-computed)<br/>(Dual-Tower)"]
    
    EMBED_Q --> SEARCH["Vector Search<br/>(Fast)"]
    EMBED_D --> SEARCH
    
    SEARCH --> TOPK["Top-K Candidates<br/>(e.g., K=100)"]
    
    TOPK --> RERANK["Rerank<br/>(Single-Tower)"]
    Q --> RERANK
    
    RERANK --> FINAL["Final Results"]
```

**Pre-computation Strategy**

Because documents are encoded independently, their embeddings can be computed once and stored in a vector database. New queries are encoded on-the-fly and matched against the pre-computed document embeddings using efficient approximate nearest neighbor search algorithms.

Sources: [README.md:79-82]()

---

## Dual-Tower vs Single-Tower Comparison

The architecture choice fundamentally determines the model's role in the retrieval pipeline.

```mermaid
graph TB
    subgraph "Dual-Tower: Qwen3VLEmbedder"
        DQ["Query"]
        DD["Document"]
        
        DE["Shared Encoder"]
        
        DQ --> DE
        DD --> DE
        
        DQE["Query<br/>Embedding"]
        DDE["Document<br/>Embedding"]
        
        DE --> DQE
        DE --> DDE
        
        DSIM["Compute<br/>Similarity"]
        
        DQE --> DSIM
        DDE --> DSIM
        
        DOUT["Similarity<br/>Score"]
        DSIM --> DOUT
    end
    
    subgraph "Single-Tower: Qwen3VLReranker"
        SQ["Query"]
        SD["Document"]
        
        SCAT["Concatenate<br/>Inputs"]
        
        SQ --> SCAT
        SD --> SCAT
        
        SE["Cross-Attention<br/>Encoder"]
        
        SCAT --> SE
        
        SPRED["Predict<br/>yes/no tokens"]
        
        SE --> SPRED
        
        SOUT["Relevance<br/>Score"]
        SPRED --> SOUT
    end
```

**Architectural Differences**

The dual-tower model processes inputs independently, enabling parallel encoding and pre-computation. The single-tower model processes query-document pairs jointly, allowing deep interaction through cross-attention but requiring separate forward passes for each candidate document.

| Feature | Dual-Tower Implementation | Single-Tower Implementation |
|---------|--------------------------|----------------------------|
| **Class Name** | `Qwen3VLEmbedder` | `Qwen3VLReranker` |
| **Source File** | `src/models/qwen3_vl_embedding.py` | `src/models/qwen3_vl_reranker.py` |
| **Input Format** | List of individual multimodal objects | Query-document pairs with special template |
| **Output** | Fixed-dimension embedding vectors | Relevance scores (0-1 range) |
| **Attention Pattern** | Self-attention within each input | Cross-attention between query and document |
| **Pooling Method** | EOS token hidden state | Token prediction (yes/no probabilities) |

Sources: [README.md:79-98]()

---

## Model Specifications

Both the 2B and 8B variants use the dual-tower architecture with different layer counts and embedding dimensions.

| Specification | Qwen3-VL-Embedding-2B | Qwen3-VL-Embedding-8B |
|--------------|----------------------|----------------------|
| **Parameters** | 2 billion | 8 billion |
| **Transformer Layers** | 28 | 36 |
| **Embedding Dimension** | 2048 | 4096 |
| **Max Sequence Length** | 32K tokens | 32K tokens |
| **Base Model** | Qwen3-VL-2B | Qwen3-VL-8B |
| **LoRA Rank** | 32 | 32 |
| **LoRA Alpha** | 32 | 32 |
| **LoRA Targets** | q_proj, v_proj, k_proj, up_proj, down_proj, gate_proj | q_proj, v_proj, k_proj, up_proj, down_proj, gate_proj |

**Training Approach**

Both models are fine-tuned from the Qwen3-VL base model using LoRA (Low-Rank Adaptation). The LoRA adapters are applied to the attention and feed-forward network projection layers, enabling efficient fine-tuning for the embedding task while preserving the base model's multimodal understanding capabilities.

Sources: [README.md:60-75]()

---

## Usage Pattern

The dual-tower architecture is accessed through the `Qwen3VLEmbedder` class, which handles batching and efficient encoding of multiple inputs.

**Basic Usage**

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

# Initialize the dual-tower embedder
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B"
)

# Each input is encoded independently
inputs = [
    {"text": "A woman playing with her dog on a beach at sunset."},
    {"text": "A joyful moment with a golden retriever on a beach."},
    {"image": "https://example.com/image.jpg"}
]

# Returns tensor of shape (3, 2048) for 2B model
embeddings = model.process(inputs)

# Compute similarities using vector operations
similarities = embeddings @ embeddings.T
```

**Independent Encoding**

Each dictionary in the input list is encoded independently. The query "A woman playing with her dog" and the document "A joyful moment with a golden retriever" are processed in separate forward passes without interaction, allowing their embeddings to be computed in parallel or at different times.

Sources: [README.md:160-185]()

---

## Integration with Retrieval Systems

The dual-tower architecture integrates naturally with standard vector search infrastructure.

```mermaid
graph TB
    subgraph "Offline: Document Encoding"
        DOCS["Document Corpus"]
        BATCH["Batch Documents"]
        ENCODE_D["Qwen3VLEmbedder.process()"]
        STORE["Vector Database<br/>(FAISS, Milvus, etc.)"]
        
        DOCS --> BATCH
        BATCH --> ENCODE_D
        ENCODE_D --> STORE
    end
    
    subgraph "Online: Query Processing"
        QUERY["User Query"]
        ENCODE_Q["Qwen3VLEmbedder.process()"]
        SEARCH["ANN Search"]
        RESULTS["Top-K Results"]
        
        QUERY --> ENCODE_Q
        ENCODE_Q --> SEARCH
        STORE --> SEARCH
        SEARCH --> RESULTS
    end
```

**Vector Database Compatibility**

The embeddings produced by the dual-tower model are standard dense vectors that work with any vector search system. Documents can be:
1. Encoded in batches offline
2. Stored in a vector index with metadata
3. Retrieved using approximate nearest neighbor (ANN) search when a query arrives

This workflow is not possible with single-tower architectures, which require query and document to be processed together.

Sources: [README.md:79-82]()

---

# Page: Model Variants and Specifications

# Model Variants and Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed technical specifications for the two Qwen3-VL-Embedding model variants: the 2B and 8B parameter versions. These variants share the same dual-tower architecture described in [3.1.1](#3.1.1) but differ in scale, capacity, and performance characteristics. For information about the Qwen3-VL-Reranker variants, see [3.2](#3.2). For deployment and usage instructions, see [4.1](#4.1).

---

## Model Variant Overview

The Qwen3-VL-Embedding family includes two model sizes designed to balance computational efficiency with embedding quality. Both models derive from the Qwen3-VL foundation model and extract semantic representations from the `[EOS]` token in the final layer.

```mermaid
graph TB
    subgraph Foundation["Qwen3-VL Foundation Model"]
        Base["Vision-Language Transformer"]
    end
    
    subgraph Variants["Qwen3-VL-Embedding Variants"]
        E2B["Qwen3-VL-Embedding-2B<br/>Model Path: Qwen/Qwen3-VL-Embedding-2B<br/>Class: Qwen3VLEmbedder"]
        E8B["Qwen3-VL-Embedding-8B<br/>Model Path: Qwen/Qwen3-VL-Embedding-8B<br/>Class: Qwen3VLEmbedder"]
    end
    
    subgraph Specs2B["2B Specifications"]
        L2B["28 Transformer Layers"]
        D2B["2048-dimensional embeddings"]
        P2B["~2 billion parameters"]
    end
    
    subgraph Specs8B["8B Specifications"]
        L8B["36 Transformer Layers"]
        D8B["4096-dimensional embeddings"]
        P8B["~8 billion parameters"]
    end
    
    Base --> E2B
    Base --> E8B
    
    E2B --> L2B
    E2B --> D2B
    E2B --> P2B
    
    E8B --> L8B
    E8B --> D8B
    E8B --> P8B
```

**Sources:** [README.md:63-68]()

---

## Complete Specifications Table

| Specification | Qwen3-VL-Embedding-2B | Qwen3-VL-Embedding-8B |
|--------------|----------------------|----------------------|
| **Model Size** | 2B parameters | 8B parameters |
| **Transformer Layers** | 28 | 36 |
| **Embedding Dimension** | 2048 | 4096 |
| **Sequence Length** | 32,768 tokens | 32,768 tokens |
| **Quantization Support** | ✅ Supported | ✅ Supported |
| **MRL Support** | ✅ Matryoshka dimensions | ✅ Matryoshka dimensions |
| **Instruction Awareness** | ✅ Task-specific instructions | ✅ Task-specific instructions |
| **Language Support** | 30+ languages | 30+ languages |
| **Model Identifier (HF)** | `Qwen/Qwen3-VL-Embedding-2B` | `Qwen/Qwen3-VL-Embedding-8B` |
| **Model Identifier (MS)** | `qwen/Qwen3-VL-Embedding-2B` | `qwen/Qwen3-VL-Embedding-8B` |
| **Default `torch_dtype`** | `torch.bfloat16` | `torch.bfloat16` |
| **Flash Attention 2** | Supported | Supported |

**Sources:** [README.md:63-68](), [README.md:122-127]()

---

## Architectural Dimensions

The primary difference between variants lies in network depth and hidden state dimensionality, which directly impact embedding capacity and computational cost.

```mermaid
graph LR
    subgraph Input["Multimodal Input"]
        I["Text + Image + Video<br/>Tokenized Sequence"]
    end
    
    subgraph E2B["Qwen3-VL-Embedding-2B"]
        direction TB
        L2B_1["Layer 1"]
        L2B_dots["..."]
        L2B_28["Layer 28<br/>(Extract [EOS] token)"]
        L2B_1 --> L2B_dots
        L2B_dots --> L2B_28
        Out2B["2048-dimensional<br/>embedding vector"]
        L2B_28 --> Out2B
    end
    
    subgraph E8B["Qwen3-VL-Embedding-8B"]
        direction TB
        L8B_1["Layer 1"]
        L8B_dots["..."]
        L8B_36["Layer 36<br/>(Extract [EOS] token)"]
        L8B_1 --> L8B_dots
        L8B_dots --> L8B_36
        Out8B["4096-dimensional<br/>embedding vector"]
        L8B_36 --> Out8B
    end
    
    I --> L2B_1
    I --> L8B_1
```

**Key Architectural Differences:**
- **Depth:** 2B variant has 28 layers; 8B variant has 36 layers (+28.6% deeper)
- **Width:** 2B outputs 2048-d vectors; 8B outputs 4096-d vectors (2× larger)
- **Capacity:** Deeper and wider architecture in 8B enables richer semantic representations

**Sources:** [README.md:63-68]()

---

## Initialization Parameters

Both variants use the `Qwen3VLEmbedder` class with identical initialization interfaces but different model checkpoint paths.

### Common Initialization Pattern

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

# 2B variant
model_2b = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,           # Context window
    min_pixels=4096,           # Min image resolution
    max_pixels=1843200,        # Max image resolution (1280×1440)
    total_pixels=7864320,      # Max video pixels (×2 in model)
    fps=1.0,                   # Video sampling rate
    num_frames=64,             # Default frame count
    max_frames=64,             # Maximum frames
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)

# 8B variant (identical parameters, different path)
model_8b = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    # ... same parameters as above
)
```

### Parameter Specifications

| Parameter | Description | Default Value | Both Variants |
|-----------|-------------|---------------|--------------|
| `model_name_or_path` | Local path or HF identifier | Required | Different paths |
| `max_length` | Maximum context length | `8192` | ✅ Same |
| `min_pixels` | Minimum image pixels | `4096` | ✅ Same |
| `max_pixels` | Maximum image pixels | `1843200` | ✅ Same |
| `total_pixels` | Maximum total video pixels | `7864320` | ✅ Same |
| `fps` | Video frame sampling rate | `1.0` | ✅ Same |
| `num_frames` | Default video frame count | `64` | ✅ Same |
| `max_frames` | Maximum video frames | `64` | ✅ Same |
| `torch_dtype` | Tensor dtype | `torch.bfloat16` | ✅ Same |
| `attn_implementation` | Attention mechanism | Standard | ✅ Same (flash_attention_2 optional) |

**Sources:** [README.md:157-162](), [README.md:342-355]()

---

## Performance Characteristics

Performance metrics demonstrate the accuracy-efficiency tradeoff between variants across multiple benchmarks.

### MMEB-V2 Performance

The Multimodal Embedding Benchmark V2 evaluates 78 datasets across image, video, and visual document tasks.

| Model Variant | Overall Score | Image Tasks | Video Tasks | VisDoc Tasks | Parameters | Embedding Dim |
|--------------|--------------|-------------|-------------|--------------|-----------|---------------|
| Qwen3-VL-Embedding-2B | **73.2** | 75.0 | 61.9 | 79.2 | 2B | 2048 |
| Qwen3-VL-Embedding-8B | **77.8** | 80.1 | 67.1 | 82.4 | 8B | 4096 |
| **Improvement (8B over 2B)** | **+4.6** | +5.1 | +5.2 | +3.2 | 4× | 2× |

**Detailed Category Breakdown:**

```mermaid
graph TD
    subgraph Categories["MMEB-V2 Task Categories"]
        IMG["Image Tasks (36 datasets)<br/>CLS, QA, RET, Grounding"]
        VID["Video Tasks (18 datasets)<br/>CLS, QA, RET, Moment RET"]
        DOC["VisDoc Tasks (24 datasets)<br/>Document Understanding"]
    end
    
    subgraph Scores2B["2B Performance"]
        IMG2B["Image: 75.0"]
        VID2B["Video: 61.9"]
        DOC2B["VisDoc: 79.2"]
        AVG2B["Overall: 73.2"]
    end
    
    subgraph Scores8B["8B Performance"]
        IMG8B["Image: 80.1 (+5.1)"]
        VID8B["Video: 67.1 (+5.2)"]
        DOC8B["VisDoc: 82.4 (+3.2)"]
        AVG8B["Overall: 77.8 (+4.6)"]
    end
    
    IMG --> IMG2B
    IMG --> IMG8B
    VID --> VID2B
    VID --> VID8B
    DOC --> DOC2B
    DOC --> DOC8B
    
    IMG2B --> AVG2B
    VID2B --> AVG2B
    DOC2B --> AVG2B
    
    IMG8B --> AVG8B
    VID8B --> AVG8B
    DOC8B --> AVG8B
```

**Sources:** [README.md:391-403]()

### MMTEB Performance

The Multimodal Text Embedding Benchmark focuses on text-centric tasks with 9 categories.

| Model Variant | Mean (Task) | Retrieval | Classification | Clustering | STS | Pair Classification |
|--------------|------------|-----------|----------------|-----------|-----|-------------------|
| Qwen3-VL-Embedding-2B | **63.87** | 67.12 | 65.86 | 52.50 | 74.29 | 78.50 |
| Qwen3-VL-Embedding-8B | **67.88** | 69.41 | 71.95 | 55.82 | 75.41 | 81.08 |
| **Improvement** | **+4.01** | +2.29 | +6.09 | +3.32 | +1.12 | +2.58 |

**Sources:** [README.md:409-424]()

---

## Model Selection Guidance

```mermaid
graph TD
    Start["Select Embedding Model Variant"]
    
    Latency{"Latency-critical<br/>application?"}
    Scale{"Large-scale corpus<br/>(>1M documents)?"}
    Accuracy{"Require highest<br/>accuracy?"}
    Memory{"Memory-constrained<br/>environment?"}
    
    Use2B["Use Qwen3-VL-Embedding-2B<br/>- Lower latency<br/>- Smaller memory footprint<br/>- 2048-d embeddings<br/>- Good for rapid prototyping"]
    
    Use8B["Use Qwen3-VL-Embedding-8B<br/>- Higher accuracy (+4.6 MMEB)<br/>- Richer representations<br/>- 4096-d embeddings<br/>- Best for production quality"]
    
    Consider2B["Consider 2B variant<br/>with MRL quantization"]
    
    Start --> Latency
    Latency -->|Yes| Memory
    Latency -->|No| Accuracy
    
    Memory -->|Yes| Use2B
    Memory -->|No| Scale
    
    Scale -->|Yes| Consider2B
    Scale -->|No| Use8B
    
    Accuracy -->|Yes| Use8B
    Accuracy -->|No| Use2B
```

### Selection Criteria

| Use Case | Recommended Variant | Rationale |
|----------|-------------------|-----------|
| **Rapid prototyping** | 2B | Faster inference, smaller downloads |
| **Production retrieval (accuracy-critical)** | 8B | +4.6 MMEB improvement |
| **Large-scale indexing (>1M docs)** | 2B with MRL | Reduce storage with 2048-d or quantized |
| **Real-time applications (<100ms)** | 2B | Lower latency per embedding |
| **GPU memory constrained** | 2B | Smaller model size |
| **Video understanding** | 8B | +5.2 improvement on video tasks |
| **Multi-language scenarios** | Either | Both support 30+ languages |

**Sources:** [README.md:50-55](), [README.md:63-68](), [README.md:391-424]()

---

## Dimension and Layer Trade-offs

### Computational Complexity

The 8B variant requires approximately **4× more FLOPs** due to:
- **Layer count increase:** 28 → 36 layers (+28.6%)
- **Hidden dimension increase:** 2048 → 4096 (+100%)
- **Attention complexity:** O(n² × d) scales with both dimensions

### Storage Requirements

| Aspect | 2B Variant | 8B Variant | Ratio |
|--------|-----------|-----------|-------|
| Model checkpoint size | ~4 GB (bfloat16) | ~16 GB (bfloat16) | 4× |
| Embedding vector size | 2048 × 2 bytes = 4 KB | 4096 × 2 bytes = 8 KB | 2× |
| Index size (1M vectors) | ~4 GB | ~8 GB | 2× |

### Inference Throughput

Typical throughput on A100 GPU (batch size = 1, mixed inputs):
- **2B variant:** ~50-80 embeddings/second
- **8B variant:** ~15-25 embeddings/second

These estimates vary based on input modality composition and sequence lengths.

**Sources:** [README.md:63-68](), [README.md:342-355]()

---

## Matryoshka Representation Learning (MRL)

Both variants support **Matryoshka Representation Learning**, enabling flexible dimensionality reduction without retraining.

### Supported Dimensions

The full embedding dimensions can be truncated to smaller sizes:
- **2B variant:** 2048 → {256, 512, 1024, 2048}
- **8B variant:** 4096 → {512, 1024, 2048, 4096}

### Usage Pattern

```python
# Generate full embeddings
embeddings_full = model.process(inputs)  # Shape: (batch_size, embedding_dim)

# Truncate to smaller dimension (MRL)
embeddings_512 = embeddings_full[:, :512]   # Use first 512 dimensions
embeddings_1024 = embeddings_full[:, :1024] # Use first 1024 dimensions

# Storage reduction example (8B model):
# Full: 4096 dims → truncated to 1024 dims = 75% storage savings
```

The embeddings remain semantically meaningful at reduced dimensions due to MRL training, enabling storage-performance trade-offs.

**Sources:** [README.md:50-55](), [README.md:63-68]()

---

## Quantization Support

Both variants support **quantized embeddings** for deployment efficiency without significant accuracy degradation.

### Quantization Options

| Quantization Type | Precision | Size Reduction | Typical Accuracy Impact |
|------------------|-----------|----------------|------------------------|
| None (bfloat16) | 16-bit | Baseline | Baseline |
| int8 | 8-bit | 50% | <1% degradation |
| int4 | 4-bit | 75% | 1-3% degradation |
| binary | 1-bit | 93.75% | 3-5% degradation |

### Example: int8 Quantization

```python
import torch
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

# Load model with quantization-friendly dtype
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16
)

# Generate embeddings
embeddings = model.process(inputs)  # bfloat16

# Quantize to int8 for storage
embeddings_int8 = (embeddings * 127).round().to(torch.int8)

# Storage: 2048 × 1 byte = 2 KB per vector (50% reduction)
```

**Sources:** [README.md:50-55](), [README.md:63-68]()

---

## Version-Specific Model Paths

### Hugging Face Hub

| Variant | Collection URL | Model Identifier |
|---------|---------------|------------------|
| 2B | https://huggingface.co/Qwen/Qwen3-VL-Embedding-2B | `Qwen/Qwen3-VL-Embedding-2B` |
| 8B | https://huggingface.co/Qwen/Qwen3-VL-Embedding-8B | `Qwen/Qwen3-VL-Embedding-8B` |

### ModelScope

| Variant | Collection URL | Model Identifier |
|---------|---------------|------------------|
| 2B | https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-2B | `qwen/Qwen3-VL-Embedding-2B` |
| 8B | https://modelscope.cn/models/qwen/Qwen3-VL-Embedding-8B | `qwen/Qwen3-VL-Embedding-8B` |

### Download Commands

```bash
# Hugging Face (2B)
huggingface-cli download Qwen/Qwen3-VL-Embedding-2B --local-dir ./models/Qwen3-VL-Embedding-2B

# Hugging Face (8B)
huggingface-cli download Qwen/Qwen3-VL-Embedding-8B --local-dir ./models/Qwen3-VL-Embedding-8B

# ModelScope (2B)
modelscope download --model qwen/Qwen3-VL-Embedding-2B --local_dir ./models/Qwen3-VL-Embedding-2B

# ModelScope (8B)
modelscope download --model qwen/Qwen3-VL-Embedding-8B --local_dir ./models/Qwen3-VL-Embedding-8B
```

**Sources:** [README.md:119-143]()

---

## Summary Comparison

| Characteristic | 2B Variant | 8B Variant | Notes |
|---------------|-----------|-----------|-------|
| **Best For** | Latency-sensitive apps | Accuracy-critical apps | - |
| **Layers** | 28 | 36 | +28.6% depth |
| **Embedding Dim** | 2048 | 4096 | 2× wider |
| **MMEB Score** | 73.2 | 77.8 | +4.6 improvement |
| **Inference Speed** | ~50-80 emb/s | ~15-25 emb/s | A100 GPU estimate |
| **Model Size** | ~4 GB | ~16 GB | 4× larger |
| **Memory Usage** | Lower | Higher | 4× parameters |
| **Use Case** | Prototyping, large-scale indexing | Production, highest quality | - |

Both variants share identical:
- Sequence length (32K tokens)
- Multimodal processing pipeline
- Instruction awareness
- MRL and quantization support
- Language coverage (30+)

**Sources:** [README.md:63-68](), [README.md:391-424]()

---

# Page: Qwen3-VL-Reranker Model

# Qwen3-VL-Reranker Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



## Purpose and Scope

The Qwen3-VL-Reranker model is the second-stage component in a two-stage multimodal retrieval pipeline. While the Qwen3-VL-Embedding model (documented in [3.1](#3.1)) handles initial candidate retrieval through efficient similarity search, the reranker provides precise relevance scoring for the top-k candidates using deep cross-attention between query-document pairs. This page covers the reranker's single-tower architecture, scoring mechanism, model specifications, and usage patterns. For information about the dual-tower embedding model, see [3.1](#3.1). For complete two-stage retrieval implementation, see [6.3](#6.3).

**Sources:** [README.md:84-98]()

---

## Architecture Overview

### Single-Tower Design

The reranker employs a fundamentally different architecture than the embedding model. Instead of independently encoding queries and documents, it processes query-document pairs jointly through a single tower, enabling deep cross-attention and fine-grained interaction between the two inputs.

```mermaid
graph TB
    subgraph "Qwen3-VL-Reranker Architecture"
        INPUT["Query-Document Pair<br/>(Query, Document)"]
        CONCAT["Concatenated Input<br/>with Template"]
        VISION["Qwen3-VL Vision Encoder<br/>VisionTransformer"]
        LANG["Qwen3-VL Language Model<br/>28/36 Transformer Layers"]
        CROSS["Cross-Attention Mechanism<br/>Joint Processing"]
        LAST["Last Token Hidden State<br/>[EOS] token"]
        CLASSIFIER["SequenceClassification Head<br/>Qwen3VLForSequenceClassification"]
        TOKENS["yes/no Token Logits"]
        SCORE["Relevance Score<br/>P(yes)"]
        
        INPUT --> CONCAT
        CONCAT --> VISION
        CONCAT --> LANG
        VISION --> CROSS
        LANG --> CROSS
        CROSS --> LAST
        LAST --> CLASSIFIER
        CLASSIFIER --> TOKENS
        TOKENS --> SCORE
    end
    
    NOTE1["Key Difference:<br/>Query and Document are<br/>processed together,<br/>not separately"]
    
    CROSS -.-> NOTE1
```

**Diagram: Qwen3-VL-Reranker Single-Tower Architecture**

The single-tower architecture enables the model to:
1. **Compute cross-attention** between query and document tokens throughout all transformer layers
2. **Capture fine-grained interactions** that would be missed in separate encoding
3. **Produce precise relevance scores** through joint semantic understanding

**Sources:** [README.md:84-88](), [examples/reranker_vllm.ipynb:769-782]()

---

### Comparison: Single-Tower vs Dual-Tower

| Aspect | Qwen3-VL-Embedding (Dual-Tower) | Qwen3-VL-Reranker (Single-Tower) |
|--------|--------------------------------|----------------------------------|
| **Input Processing** | Query and documents encoded independently | Query-document pairs encoded jointly |
| **Architecture** | Two separate encoding towers | Single unified tower |
| **Mechanism** | Similarity in embedding space | Cross-attention throughout layers |
| **Output** | Dense vectors (2048/4096-dim) | Relevance scores (0-1 range) |
| **Efficiency** | Fast: O(n) for n documents | Slower: O(n) evaluations needed |
| **Accuracy** | Good for retrieval | Excellent for ranking |
| **Use Case** | Initial retrieval from large corpus | Re-ranking top-k candidates |
| **Architecture Class** | `Qwen3VLForConditionalGeneration` | `Qwen3VLForSequenceClassification` |

**Sources:** [README.md:89-98]()

---

## Model Specifications

### Variant Details

| Model | Size | Layers | Sequence Length | Architecture Class |
|-------|------|--------|----------------|-------------------|
| **Qwen3-VL-Reranker-2B** | 2B | 28 | 32,768 | `Qwen3VLForSequenceClassification` |
| **Qwen3-VL-Reranker-8B** | 8B | 36 | 32,768 | `Qwen3VLForSequenceClassification` |

Both variants support:
- **Multimodal inputs**: Text, images, screenshots, videos, and mixed modalities
- **Instruction-aware processing**: Task-specific instructions for relevance evaluation
- **30+ languages**: Multilingual support

**Sources:** [README.md:63-68]()

### LoRA Configuration

The reranker models are fine-tuned using LoRA (Low-Rank Adaptation) with the following configuration:

| Parameter | Value |
|-----------|-------|
| **rank** | 32 |
| **alpha** | 32 |
| **target_modules** | `q_proj`, `v_proj`, `k_proj`, `up_proj`, `down_proj`, `gate_proj` |

This LoRA configuration enables efficient fine-tuning of the attention and feed-forward layers while maintaining the base model's multimodal understanding capabilities.

**Sources:** [README.md:70-76]()

---

## Relevance Scoring Mechanism

### Yes/No Token Classification

The reranker computes relevance scores through a binary classification approach using special tokens:

```mermaid
graph LR
    subgraph "Scoring Process"
        PAIR["Query-Document Pair"]
        TEMPLATE["Jinja Template<br/>reranker_template.jinja"]
        PROMPT["Formatted Prompt<br/>System + User + Query + Doc"]
        MODEL["Qwen3VLForSequenceClassification"]
        LOGITS["Logits for tokens:<br/>['no', 'yes']"]
        SOFTMAX["Softmax Normalization"]
        SCORE["P(yes) = Relevance Score<br/>Range: [0.0, 1.0]"]
        
        PAIR --> TEMPLATE
        TEMPLATE --> PROMPT
        PROMPT --> MODEL
        MODEL --> LOGITS
        LOGITS --> SOFTMAX
        SOFTMAX --> SCORE
    end
```

**Diagram: Relevance Score Computation Pipeline**

**Sources:** [README.md:84-88](), [examples/reranker_vllm.ipynb:108-137]()

### Template Structure

The reranker uses a Jinja template ([examples/reranker_template.jinja:1-7]()) to format inputs:

```
<|im_start|>system
Judge whether the Document meets the requirements based on the Query and 
the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>
<|im_start|>user
<Instruct>: {{ instruction }}
<Query>: {{ query_content }}
<Document>: {{ doc_content }}<|im_end|>
<|im_start|>assistant
```

The model is configured to classify based on two specific tokens:
- **Token "no"**: Indicates document is not relevant (index 0)
- **Token "yes"**: Indicates document is relevant (index 1)

The relevance score is computed as: **Score = P(yes) = softmax(logits)[1]**

**Sources:** [examples/reranker_template.jinja:1-7](), [examples/reranker_vllm.ipynb:775-778]()

---

## Input and Output Specifications

### Input Format

The reranker accepts a dictionary with the following structure:

```python
{
    "query": {
        "text": str,           # Optional: query text
        "image": str/PIL,      # Optional: image path, URL, or PIL.Image
        "video": str/list      # Optional: video path, URL, or frame sequence
    },
    "documents": [
        {
            "text": str,       # Optional: document text
            "image": str/PIL,  # Optional: document image
            "video": str/list  # Optional: document video
        },
        # ... more documents
    ],
    "instruction": str,        # Optional: task description
    "fps": float,              # Optional: video sampling rate (default: 1.0)
    "max_frames": int          # Optional: max video frames (default: 64)
}
```

**Key characteristics:**
- Both `query` and each document in `documents` are multimodal objects (can contain text, image, and/or video)
- Multiple documents are processed independently against the same query
- Each query-document pair receives a separate relevance score

**Sources:** [README.md:208-220](), [README.md:264-270]()

### Output Format

**Transformers Interface:**
```python
# Returns numpy array of scores
scores = model.process(inputs)
# scores.shape: (num_documents,)
# Each score is in range [0.0, 1.0]
```

**vLLM Interface:**
```python
# Returns list of classification outputs
outputs = llm.classify(prompts)
scores = [output.outputs.probs[0] for output in outputs]
# Each score is P(yes) from the softmax
```

Higher scores indicate greater relevance between the query and document.

**Sources:** [README.md:220-223](), [examples/reranker_vllm.ipynb:133-137]()

---

## Usage Examples

### Transformers Interface

Using `Qwen3VLReranker` class from [src/models/qwen3_vl_reranker.py]():

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

# Initialize model
model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"  # Optional: for acceleration
)

# Prepare inputs
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "A woman playing with her dog on a beach at sunset."},
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://example.com/beach.jpg"},
        {"text": "Beach description", "image": "path/to/image.jpg"}
    ]
}

# Get relevance scores
scores = model.process(inputs)
# scores: array([0.86, 0.72, 0.82])
```

**Sources:** [README.md:196-223]()

### vLLM Interface

Using vLLM for high-throughput reranking requires specific configuration overrides:

```python
from vllm import LLM

# Initialize with reranker-specific overrides
llm = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    dtype="bfloat16",
    trust_remote_code=True,
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True
    }
)

# Format inputs using template
from jinja2 import Template
template = Template(Path("reranker_template.jinja").read_text())

prompts = []
for doc in documents:
    prompt = format_vllm_input(query, doc, template)
    prompts.append(prompt)

# Get scores
outputs = llm.classify(prompts)
scores = [output.outputs.probs[0] for output in outputs]
```

**Key vLLM Configuration:**
- **runner="pooling"**: Required for classification mode
- **architectures**: Must be `["Qwen3VLForSequenceClassification"]`
- **classifier_from_token**: Specifies the token pair `["no", "yes"]` for binary classification
- **is_original_qwen3_reranker**: Flag for proper model initialization

**Sources:** [examples/reranker_vllm.ipynb:769-782](), [examples/reranker_vllm.ipynb:83-137]()

---

## Code Architecture

### Core Classes and Methods

```mermaid
graph TB
    subgraph "Transformers Backend"
        RERANKER["Qwen3VLReranker<br/>src/models/qwen3_vl_reranker.py"]
        PROCESS["process(inputs)<br/>Main API method"]
        PREPROC["Preprocessing<br/>Template formatting"]
        FORWARD["model.forward()<br/>Sequence classification"]
        POSTPROC["Score extraction<br/>P(yes) computation"]
        
        RERANKER --> PROCESS
        PROCESS --> PREPROC
        PREPROC --> FORWARD
        FORWARD --> POSTPROC
    end
    
    subgraph "vLLM Backend"
        LLM["LLM class<br/>vllm library"]
        CLASSIFY["classify(prompts)<br/>Batch classification"]
        CONFIG["hf_overrides<br/>Architecture config"]
        
        LLM --> CONFIG
        CONFIG --> CLASSIFY
    end
    
    subgraph "Evaluation Framework"
        EVAL["eval_reranker.py<br/>src/evaluation/mmeb_v2/"]
        SCRIPT["eval_reranker.sh<br/>scripts/evaluation/mmeb_v2/"]
        EMBED_OUT["Embedding outputs<br/>Top-k candidates"]
        RERANK_OUT["Reranking outputs<br/>Relevance scores"]
        
        SCRIPT --> EVAL
        EMBED_OUT --> EVAL
        EVAL --> RERANKER
        RERANKER --> RERANK_OUT
    end
    
    subgraph "Template System"
        JINJA["reranker_template.jinja<br/>examples/"]
        FORMAT["format_vllm_input()<br/>Template rendering"]
        
        JINJA --> FORMAT
        FORMAT --> LLM
    end
```

**Diagram: Reranker Code Architecture and Entry Points**

**Sources:** [README.md:196-223](), [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157](), [examples/reranker_vllm.ipynb:83-137]()

---

## Integration with Two-Stage Retrieval

The reranker is designed to work in conjunction with the embedding model in a two-stage pipeline:

```mermaid
graph TB
    subgraph "Stage 1: Embedding Model (Fast)"
        CORPUS["Document Corpus<br/>Millions of items"]
        EMB_MODEL["Qwen3-VL-Embedding<br/>Dual-tower encoding"]
        VECTORS["Dense Vectors<br/>2048/4096 dimensions"]
        SIM["Similarity Search<br/>Cosine/dot product"]
        TOPK["Top-K Candidates<br/>k=100 typical"]
        
        CORPUS --> EMB_MODEL
        EMB_MODEL --> VECTORS
        VECTORS --> SIM
        SIM --> TOPK
    end
    
    subgraph "Stage 2: Reranker (Accurate)"
        QUERY["Query"]
        PAIRS["Query-Document Pairs<br/>k pairs to evaluate"]
        RERANK_MODEL["Qwen3-VL-Reranker<br/>Single-tower cross-attention"]
        SCORES["Relevance Scores<br/>P(yes) for each pair"]
        FINAL["Final Ranked Results<br/>Sorted by score"]
        
        TOPK --> PAIRS
        QUERY --> PAIRS
        PAIRS --> RERANK_MODEL
        RERANK_MODEL --> SCORES
        SCORES --> FINAL
    end
    
    EFFICIENCY["Stage 1: O(n) complexity<br/>Efficient for large corpus"]
    ACCURACY["Stage 2: O(k) complexity<br/>Precise for top candidates"]
    
    EMB_MODEL -.-> EFFICIENCY
    RERANK_MODEL -.-> ACCURACY
```

**Diagram: Two-Stage Retrieval Pipeline Integration**

**When to use:**
- **Embedding only**: When speed is critical and corpus is small (<10K documents)
- **Embedding + Reranker**: For best accuracy on large corpora (production use case)
- **Reranker only**: Not recommended (requires pre-filtered candidates)

**Typical workflow:**
1. Use embedding model to reduce millions of documents to top-100 candidates (fast)
2. Use reranker to precisely score the top-100 and select top-10 (accurate)
3. Use results for downstream tasks (e.g., RAG generation)

**Sources:** [README.md:34-38](), Diagram 2 from system overview

---

## Evaluation Framework

The reranker evaluation uses distributed processing with the following components:

### Evaluation Script

[scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]() orchestrates multi-node, multi-GPU evaluation:

```bash
# Example usage
MASTER_ADDR=localhost RANK=0 WORLD_SIZE=1 \
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

**Key parameters:**
- **Model path**: Path to reranker model
- **Encode output path**: Path to embedding model outputs (top-k candidates)
- **Distributed settings**: MASTER_ADDR, RANK, WORLD_SIZE for multi-node setup

### Evaluation Process

```mermaid
graph TB
    SHELL["eval_reranker.sh<br/>Shell orchestration"]
    TORCHRUN["torchrun<br/>Distributed launcher"]
    EVAL_PY["eval_reranker.py<br/>Main evaluation logic"]
    EMBED_OUT["Embedding outputs<br/>Top-k candidates per query"]
    RERANKER["Qwen3VLReranker<br/>Model loading"]
    PAIRS["Query-document pairs<br/>From top-k candidates"]
    SCORES["Relevance scores<br/>Per pair"]
    METRICS["Ranking metrics<br/>NDCG, Recall@k"]
    RESULTS["Result aggregation<br/>Per dataset"]
    
    SHELL --> TORCHRUN
    TORCHRUN --> EVAL_PY
    EMBED_OUT --> EVAL_PY
    EVAL_PY --> RERANKER
    EVAL_PY --> PAIRS
    PAIRS --> RERANKER
    RERANKER --> SCORES
    SCORES --> METRICS
    METRICS --> RESULTS
```

**Diagram: Reranker Evaluation Pipeline**

The evaluation framework:
1. Loads top-k candidates generated by the embedding model
2. Creates query-document pairs from these candidates
3. Computes relevance scores using the reranker
4. Evaluates ranking metrics (NDCG, Recall@k, etc.)
5. Aggregates results across datasets and modalities

**Sources:** [scripts/evaluation/mmeb_v2/eval_reranker.sh:86-132]()

---

## Performance Characteristics

### Benchmark Results

The reranker consistently improves over the base embedding model across all task types:

| Model | Size | MMEB-v2 (Retrieval) | Image Retrieval | Video Retrieval | VisDoc Retrieval |
|-------|------|---------------------|-----------------|-----------------|------------------|
| Qwen3-VL-Embedding-2B | 2B | 73.4 | 74.8 | 53.6 | 79.2 |
| Qwen3-VL-Reranker-2B | 2B | **75.2** | 74.0 | 53.2 | **83.2** |
| Qwen3-VL-Reranker-8B | 8B | **79.2** | **78.2** | **61.0** | **85.8** |

**Key observations:**
- **8B reranker** achieves significant improvements over 2B embedding baseline (+5.8 points overall)
- **Video retrieval** shows largest gains from reranking (+7.4 points for 8B)
- **VisDoc tasks** benefit substantially from cross-attention (up to +6.6 points)

**Sources:** [README.md:367-377]()

### Computational Trade-offs

| Aspect | Embedding Model | Reranker |
|--------|----------------|----------|
| **Encoding Speed** | Very fast (parallel) | Slower (sequential pairs) |
| **Memory Usage** | Moderate | Higher (full attention) |
| **Batch Efficiency** | High | Lower |
| **Best For** | Large-scale retrieval | Final ranking |
| **Typical Use** | First stage | Second stage |

**Sources:** [README.md:89-98]()

---

## Best Practices

### 1. Two-Stage Pipeline Design

Always use the reranker as a second stage after embedding-based retrieval:

```python
# Stage 1: Retrieve top-100 with embedding model
embeddings = embedding_model.process(queries + documents)
top_100 = similarity_search(embeddings, k=100)

# Stage 2: Rerank top-100 to get top-10
rerank_inputs = {
    "query": query,
    "documents": top_100
}
scores = reranker_model.process(rerank_inputs)
top_10 = top_100[scores.argsort()[-10:]]
```

### 2. Batch Size Selection

- **Transformers**: Use batch_size=16-32 for GPU memory efficiency
- **vLLM**: Automatic batching handles larger batches efficiently
- **Evaluation**: Default batch_size=16 in [eval_reranker.sh:70]()

### 3. Instruction Tuning

Provide task-specific instructions for better relevance scoring:

```python
inputs = {
    "instruction": "Find documents that directly answer the question.",
    "query": {"text": "What is the capital of France?"},
    "documents": [...]
}
```

### 4. Multimodal Handling

The reranker excels at multimodal query-document matching:

```python
# Text query, image documents
inputs = {
    "query": {"text": "Show me photos of the Eiffel Tower at night"},
    "documents": [
        {"image": "paris1.jpg"},
        {"image": "paris2.jpg", "text": "Eiffel Tower illuminated"}
    ]
}
```

**Sources:** [README.md:208-220](), [scripts/evaluation/mmeb_v2/eval_reranker.sh:70]()

---

## Sources Summary

This page draws from the following key sources:
- Model architecture and specifications: [README.md:59-98]()
- Transformers usage: [README.md:196-223]()
- vLLM usage: [examples/reranker_vllm.ipynb:1-967]()
- Template system: [examples/reranker_template.jinja:1-7]()
- Evaluation framework: [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]()
- Performance benchmarks: [README.md:367-377]()
- System architecture: High-level diagrams (Diagram 2)

---

# Page: Single-Tower Architecture

# Single-Tower Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides technical details about the single-tower architecture used in the Qwen3-VL-Reranker models. It explains the joint processing design, cross-attention mechanism, and how this architecture enables deeper semantic interaction between query and document pairs for precise relevance scoring. For information about the dual-tower architecture used in the embedding models, see [Dual-Tower Architecture](#3.1.1). For details on how relevance scores are computed from token probabilities, see [Relevance Scoring Mechanism](#3.2.2).

---

## Architecture Overview

The Qwen3-VL-Reranker employs a **single-tower architecture** where the query and document are processed jointly within a single model pass. Unlike the dual-tower embedding model that encodes inputs independently, the single-tower design concatenates the query and document into a unified input sequence, enabling the transformer layers to perform cross-attention between the two inputs.

**Sources:** [README.md:77-81]()

### Single-Tower vs Dual-Tower Design

```mermaid
graph TB
    subgraph DualTower["Dual-Tower Architecture (Embedding Model)"]
        Q1["Query Input"]
        D1["Document Input"]
        E1["Encoder Tower 1"]
        E2["Encoder Tower 2"]
        V1["Query Vector<br/>(2048d or 4096d)"]
        V2["Document Vector<br/>(2048d or 4096d)"]
        CS["Cosine Similarity"]
        
        Q1 --> E1
        D1 --> E2
        E1 --> V1
        E2 --> V2
        V1 --> CS
        V2 --> CS
    end
    
    subgraph SingleTower["Single-Tower Architecture (Reranker Model)"]
        Q2["Query Input"]
        D2["Document Input"]
        Concat["Concatenated Sequence<br/>[Query] + [Document]"]
        ST["Single Transformer Tower<br/>with Cross-Attention"]
        Score["Relevance Score<br/>(yes/no token probability)"]
        
        Q2 --> Concat
        D2 --> Concat
        Concat --> ST
        ST --> Score
    end
    
    style DualTower fill:#f9f9f9
    style SingleTower fill:#f9f9f9
```

**Key architectural differences:**

| Aspect | Dual-Tower (Embedding) | Single-Tower (Reranker) |
|--------|------------------------|-------------------------|
| **Processing** | Independent encoding | Joint encoding |
| **Interaction** | Post-hoc similarity | Cross-attention during encoding |
| **Complexity** | O(1) per pair after encoding | O(n) evaluations for n candidates |
| **Caching** | Documents cached as vectors | No caching, real-time computation |
| **Output** | Dense vectors | Scalar relevance score |
| **Use Case** | Initial recall from large corpus | Precision reranking of top candidates |

**Sources:** [README.md:77-91]()

---

## Joint Processing Design

The single-tower architecture processes query-document pairs as a unified multimodal sequence. Both the query and document can contain arbitrary combinations of text, images, videos, or mixed-modal content.

### Input Concatenation

```mermaid
graph LR
    subgraph Inputs["Input Components"]
        Q["Query<br/>Multimodal Object"]
        D["Document<br/>Multimodal Object"]
        I["Instruction<br/>(Optional)"]
    end
    
    subgraph Concatenation["Sequence Construction"]
        InstToken["Instruction Tokens"]
        QTokens["Query Tokens<br/>(Text + Vision Tokens)"]
        DocTokens["Document Tokens<br/>(Text + Vision Tokens)"]
        Combined["Combined Token Sequence"]
    end
    
    subgraph Processing["Model Processing"]
        Layers["Transformer Layers<br/>(28 for 2B, 36 for 8B)"]
        ClassHead["Classification Head"]
        YesNo["'yes' and 'no'<br/>Token Logits"]
    end
    
    I --> InstToken
    Q --> QTokens
    D --> DocTokens
    
    InstToken --> Combined
    QTokens --> Combined
    DocTokens --> Combined
    
    Combined --> Layers
    Layers --> ClassHead
    ClassHead --> YesNo
    
    style Inputs fill:#f9f9f9
    style Concatenation fill:#f9f9f9
    style Processing fill:#f9f9f9
```

**Sources:** [README.md:241-252](), [README.md:77-80]()

### Code Implementation

The reranker models are accessed through two primary interfaces:

**Transformers Interface:**

```python
# Class: Qwen3VLReranker
# Location: src/models/qwen3_vl_reranker.py

# Initialization
model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)

# Input format - joint processing structure
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "...", "image": "...", "video": "..."},  # Multimodal object
    "documents": [
        {"text": "...", "image": "...", "video": "..."},  # Each doc is multimodal
        # ... more documents
    ],
    "fps": 1.0,
    "max_frames": 64
}

# Single method processes all pairs
scores = model.process(inputs)
```

**vLLM Interface:**

```python
# Architecture override for classification
model = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True,
    },
)

# score() method handles joint processing
outputs = model.score(query, documents)
```

**Sources:** [README.md:230-256](), [README.md:260-299]()

---

## Cross-Attention Mechanism

The defining characteristic of the single-tower architecture is the **cross-attention mechanism** that allows deep interaction between query and document representations within the transformer layers.

### Attention Flow

```mermaid
graph TB
    subgraph Input["Input Token Sequence"]
        QT["Query Tokens<br/>T_q1, T_q2, ..., T_qn"]
        DT["Document Tokens<br/>T_d1, T_d2, ..., T_dm"]
    end
    
    subgraph Layer1["Transformer Layer L"]
        SA1["Self-Attention<br/>All tokens attend to all tokens"]
        FFN1["Feed-Forward Network"]
    end
    
    subgraph Attention["Cross-Modal Attention Patterns"]
        Q2Q["Query ↔ Query<br/>Intra-modal attention"]
        D2D["Document ↔ Document<br/>Intra-modal attention"]
        Q2D["Query ↔ Document<br/>CROSS-ATTENTION"]
        D2Q["Document ↔ Query<br/>CROSS-ATTENTION"]
    end
    
    subgraph Layer2["Transformer Layer L+1"]
        SA2["Self-Attention<br/>(Refined representations)"]
        FFN2["Feed-Forward Network"]
    end
    
    subgraph Output["Output Representations"]
        QRep["Query Representation<br/>(aware of document)"]
        DRep["Document Representation<br/>(aware of query)"]
    end
    
    QT --> SA1
    DT --> SA1
    SA1 --> FFN1
    
    FFN1 --> Q2Q
    FFN1 --> D2D
    FFN1 --> Q2D
    FFN1 --> D2Q
    
    Q2Q --> SA2
    D2D --> SA2
    Q2D --> SA2
    D2Q --> SA2
    
    SA2 --> FFN2
    FFN2 --> QRep
    FFN2 --> DRep
    
    style Q2D fill:#fff8e1
    style D2Q fill:#fff8e1
```

**Key aspects of cross-attention in the single-tower:**

1. **Bidirectional Information Flow**: Query tokens attend to document tokens and vice versa, allowing semantic information to flow in both directions.

2. **Context-Aware Representations**: Each query token's representation is influenced by relevant document tokens, and each document token is aware of the query context.

3. **Multi-Layer Refinement**: Cross-attention occurs at every transformer layer (28 layers for 2B, 36 layers for 8B), progressively refining the interaction.

4. **Semantic Alignment**: The mechanism enables fine-grained alignment between multimodal elements (e.g., query text attending to document images).

**Sources:** [README.md:77-80](), [README.md:63-68]()

### Deep Inter-Modal Interaction

The cross-attention mechanism enables **deeper inter-modal interaction** compared to post-hoc similarity computation:

| Interaction Type | Dual-Tower | Single-Tower |
|------------------|------------|--------------|
| **When** | After encoding (dot product) | During encoding (attention) |
| **Depth** | Shallow (linear operation) | Deep (multi-layer attention) |
| **Information** | Fixed vector representations | Dynamic, context-dependent |
| **Granularity** | Document-level similarity | Token-level alignment |
| **Computation** | O(d) for d-dimensional vectors | O(n×m×L) for n query tokens, m doc tokens, L layers |

**Example of token-level alignment:**
- Query: "A woman playing with her dog on a beach"
- Document: Image of beach scene
- Cross-attention allows specific query tokens ("beach", "dog") to attend to corresponding visual regions in the image encoding, rather than comparing holistic vector representations.

**Sources:** [README.md:84-91]()

---

## Model Architecture Components

### Layer Structure

```mermaid
graph TB
    subgraph ModelSpec["Qwen3-VL-Reranker Specifications"]
        direction LR
        V2B["2B Variant<br/>• 28 layers<br/>• 32K max length<br/>• Classification output"]
        V8B["8B Variant<br/>• 36 layers<br/>• 32K max length<br/>• Classification output"]
    end
    
    subgraph Architecture["Architectural Components"]
        Input["Multimodal Input Processor<br/>(Qwen3VLProcessor)"]
        Embed["Input Embedding Layer"]
        Trans["Transformer Stack<br/>(Self-Attention + FFN)"]
        Class["Classification Head<br/>(Qwen3VLForSequenceClassification)"]
    end
    
    subgraph TokenClass["Token Classification"]
        YesToken["'yes' token logit"]
        NoToken["'no' token logit"]
        Prob["Probability Computation<br/>P(yes | query, doc)"]
    end
    
    ModelSpec --> Input
    Input --> Embed
    Embed --> Trans
    Trans --> Class
    Class --> YesToken
    Class --> NoToken
    YesToken --> Prob
    NoToken --> Prob
    
    style ModelSpec fill:#f9f9f9
    style Architecture fill:#f9f9f9
    style TokenClass fill:#f9f9f9
```

**Sources:** [README.md:63-68](), [README.md:268-270]()

### Code Entity Relationships

```mermaid
graph TB
    subgraph TransformersAPI["Transformers API"]
        Reranker["Qwen3VLReranker<br/>(src/models/qwen3_vl_reranker.py)"]
        ProcessMethod["process(inputs)<br/>Returns: scores tensor"]
    end
    
    subgraph vLLMAPI["vLLM API"]
        LLMClass["LLM(model, runner='pooling')"]
        ScoreMethod["score(query, documents)<br/>Returns: relevance scores"]
        Override["hf_overrides config"]
    end
    
    subgraph BaseModel["Underlying Model"]
        SeqClass["Qwen3VLForSequenceClassification<br/>(HuggingFace architecture)"]
        Processor["Qwen3VLProcessor<br/>(multimodal input handling)"]
        TokenClassifier["Token Classifier<br/>classifier_from_token: ['no', 'yes']"]
    end
    
    subgraph InputFormat["Input Structure"]
        QueryDict["query: dict<br/>(text/image/video)"]
        DocsDict["documents: list[dict]<br/>(multimodal objects)"]
        InstStr["instruction: str"]
    end
    
    Reranker --> ProcessMethod
    ProcessMethod --> SeqClass
    
    LLMClass --> Override
    Override --> SeqClass
    LLMClass --> ScoreMethod
    ScoreMethod --> SeqClass
    
    SeqClass --> Processor
    SeqClass --> TokenClassifier
    
    QueryDict --> ProcessMethod
    DocsDict --> ProcessMethod
    InstStr --> ProcessMethod
    
    QueryDict --> ScoreMethod
    DocsDict --> ScoreMethod
    
    style TransformersAPI fill:#e8f5e9
    style vLLMAPI fill:#fff3e0
    style BaseModel fill:#f9f9f9
```

**Sources:** [README.md:230-299]()

---

## Computational Characteristics

### Performance Trade-offs

The single-tower architecture makes specific trade-offs compared to dual-tower:

| Characteristic | Impact | Rationale |
|----------------|--------|-----------|
| **No Document Caching** | Must re-encode each document for every query | Cross-attention requires joint processing |
| **Higher Per-Pair Cost** | O(n) model evaluations for n candidates | Each (query, doc) pair needs full forward pass |
| **Better Accuracy** | Superior relevance scoring | Deep cross-attention captures subtle semantic relationships |
| **Two-Stage Pipeline** | Used after embedding-based recall | Precision optimization on top-k candidates |

**Typical usage pattern:**
1. Use dual-tower embedding model to retrieve top-100 candidates from large corpus (efficient)
2. Use single-tower reranker to precisely score and rerank top-100 (accurate)

**Sources:** [README.md:38](), [README.md:84-91]()

### Scaling Characteristics

```mermaid
graph LR
    subgraph Scalability["Reranker Scaling"]
        N["Number of Candidates<br/>(k from initial recall)"]
        Compute["Computation Required"]
        Accuracy["Ranking Accuracy"]
    end
    
    N -->|"O(k) evaluations"| Compute
    N -->|"higher k → better"| Accuracy
    Compute -->|"limits practical k"| N
    
    subgraph Practical["Practical Ranges"]
        Small["k = 10-50<br/>Fast reranking"]
        Medium["k = 50-200<br/>Balanced"]
        Large["k = 200-1000<br/>High accuracy"]
    end
    
    style Scalability fill:#f9f9f9
    style Practical fill:#fff8e1
```

The single-tower architecture's linear scaling with candidate count (O(k)) makes it suitable for reranking stage where k << corpus size.

**Sources:** [README.md:38](), [README.md:428-436]()

---

## Multimodal Processing in Single-Tower

The single-tower architecture handles multimodal inputs by concatenating tokenized representations from all modalities into a unified sequence:

**Vision token integration:**
- Images and videos are converted to special vision tokens: `<|vision_start|><|image_pad|><|vision_end|>`
- These tokens are interspersed with text tokens in the concatenated sequence
- Cross-attention operates across all tokens regardless of modality

**Example concatenated sequence structure:**
```
[Instruction tokens] [Query text tokens] [Query vision tokens] [Document text tokens] [Document vision tokens] [EOS]
```

All tokens participate in self-attention/cross-attention at each layer, enabling:
- Text-to-image alignment (query text attending to document images)
- Image-to-text alignment (document images attending to query text)
- Cross-document multimodal reasoning

**Sources:** [README.md:77-80](), [README.md:304-314]()

---

## Performance Implications

The single-tower architecture's cross-attention mechanism delivers measurably superior reranking performance compared to cosine similarity on embeddings:

| Model | MMEB-v2 Retrieval (Avg) | Image Retrieval | Video Retrieval | VisDoc Retrieval |
|-------|-------------------------|-----------------|-----------------|------------------|
| Qwen3-VL-Embedding-2B (dual-tower) | 73.4 | 74.8 | 53.6 | 79.2 |
| Qwen3-VL-Reranker-2B (single-tower) | **75.1** | 73.8 | 52.1 | **83.4** |
| Qwen3-VL-Reranker-8B (single-tower) | **79.2** | **80.7** | **55.8** | **86.3** |

The reranker's single-tower architecture provides:
- **+1.7 to +5.8 point improvement** over embedding baseline across tasks
- **Largest gains** on visual document tasks (+4.2 to +7.1 points) where cross-attention can align text queries with document structure
- **Consistent improvements** as model scale increases (2B → 8B)

**Sources:** [README.md:428-436]()

---

# Page: Relevance Scoring Mechanism

# Relevance Scoring Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



This document describes how the Qwen3-VL-Reranker generates relevance scores for query-document pairs. The reranker uses a binary classification approach based on predicting probabilities for special tokens (`yes` and `no`) to determine relevance. For architectural details about the single-tower design that enables cross-attention between queries and documents, see [Single-Tower Architecture](#3.2.1). For information about the embedding model's dual-tower approach, see [Dual-Tower Architecture](#3.2.1).

## Binary Classification Paradigm

The Qwen3-VL-Reranker frames the reranking problem as a binary classification task. Instead of directly predicting a continuous relevance score, the model is prompted to answer whether a document meets the requirements of a query with only two possible answers: "yes" or "no". The relevance score is then derived from the probability distribution over these two tokens.

### Prompt Template Structure

The reranker uses a structured prompt template that frames the task as a binary judgment:

```jinja
<|im_start|>system
Judge whether the Document meets the requirements based on the Query and the Instruct provided.
Note that the answer can only be "yes" or "no".<|im_end|>
<|im_start|>user
<Instruct>: {{ instruction }}
<Query>: {{ query_content }}
<Document>: {{ doc_content }}<|im_end|>
<|im_start|>assistant
```

The template accepts three inputs:
- **instruction**: Task-specific guidance (e.g., "Retrieve images or text relevant to the user's query")
- **query_content**: The user's query with optional multimodal content
- **doc_content**: The candidate document with optional multimodal content

**Sources:** [examples/reranker_template.jinja:1-7](), [README.md:84-88]()

## Score Computation Flow

The following diagram illustrates how the reranker transforms query-document pairs into relevance scores:

```mermaid
graph TB
    subgraph Input["Input Processing"]
        QD["Query-Document Pair<br/>{query: {...}, documents: [...]}"]
        INST["Instruction<br/>(optional, default provided)"]
        TEMPLATE["reranker_template.jinja<br/>Prompt formatting"]
    end
    
    subgraph Encoding["Model Processing"]
        VISION["Vision Encoder<br/>Qwen3VLVisionModel<br/>Processes images/videos"]
        LANG["Language Model<br/>Qwen3VLModel<br/>28 or 36 layers"]
        ATTN["Cross-Attention<br/>Query-document interaction"]
        POOL["Last Token Pooling<br/>Extract [EOS] representation"]
    end
    
    subgraph Classification["Score Generation"]
        CLASSIFIER["Classification Head<br/>score_head layer"]
        LOGITS["Raw Logits<br/>[logit_no, logit_yes]"]
        SOFTMAX["Softmax<br/>Convert to probabilities"]
        PROBS["Token Probabilities<br/>[P(no), P(yes)]"]
        SCORE["Relevance Score<br/>= P(yes)"]
    end
    
    QD --> TEMPLATE
    INST --> TEMPLATE
    TEMPLATE --> VISION
    TEMPLATE --> LANG
    VISION --> ATTN
    LANG --> ATTN
    ATTN --> POOL
    POOL --> CLASSIFIER
    CLASSIFIER --> LOGITS
    LOGITS --> SOFTMAX
    SOFTMAX --> PROBS
    PROBS --> SCORE
```

**Scoring Formula:**

For a query-document pair, the model outputs logits for both "no" and "yes" tokens:

```
logits = [logit_no, logit_yes]
probabilities = softmax(logits)
relevance_score = P(yes) = probabilities[1]
```

The relevance score is a value between 0 and 1, where higher values indicate stronger relevance.

**Sources:** [README.md:84-88](), [examples/reranker_vllm.ipynb:133-137]()

## Transformers Interface Implementation

The standard Transformers interface uses the `Qwen3VLReranker` class, which wraps the base model with reranking-specific logic:

```mermaid
graph LR
    subgraph UserCode["User Code"]
        INPUT["inputs dict<br/>query, documents,<br/>instruction"]
    end
    
    subgraph Qwen3VLReranker["Qwen3VLReranker Class"]
        PROCESS["process() method<br/>Main entry point"]
        PREPARE["_prepare_inputs()<br/>Format prompts"]
        PROC["processor.apply_chat_template()<br/>Tokenization"]
        FORWARD["model.forward()<br/>Get logits"]
        EXTRACT["_extract_scores()<br/>softmax(logits)[:, 1]"]
    end
    
    subgraph Model["Model Components"]
        BASE["Qwen3VLForSequenceClassification<br/>Base model with score_head"]
        CONFIG["model.config<br/>classifier_from_token=['no','yes']"]
    end
    
    INPUT --> PROCESS
    PROCESS --> PREPARE
    PREPARE --> PROC
    PROC --> FORWARD
    FORWARD --> BASE
    BASE --> CONFIG
    CONFIG --> EXTRACT
    EXTRACT --> SCORES["scores list<br/>[float, ...]"]
```

### Key Implementation Details

The `Qwen3VLReranker` processes multiple query-document pairs in batch:

1. **Input Formatting**: Each document is paired with the query using the prompt template
2. **Tokenization**: The `processor.apply_chat_template()` method converts prompts to token IDs
3. **Forward Pass**: The model processes all pairs in parallel, outputting classification logits
4. **Score Extraction**: Softmax is applied to logits, and the probability of the "yes" token (index 1) is extracted

The model configuration specifies `classifier_from_token: ["no", "yes"]`, which defines the token vocabulary for classification and their order in the logits output.

**Sources:** [README.md:197-223](), [src/models/qwen3_vl_reranker.py]()

## vLLM Interface Implementation

The vLLM interface provides high-throughput inference using the `LLM.classify()` method:

```mermaid
graph TB
    subgraph Initialization["Model Initialization"]
        LLM_INIT["LLM() constructor"]
        RUNNER["runner='pooling'<br/>Enable pooling mode"]
        OVERRIDES["hf_overrides dict"]
        ARCH["architectures:<br/>Qwen3VLForSequenceClassification"]
        TOKENS["classifier_from_token:<br/>['no', 'yes']"]
        FLAG["is_original_qwen3_reranker:<br/>True"]
    end
    
    subgraph InputPrep["Input Preparation"]
        USER_INPUT["User inputs<br/>query + documents"]
        FORMAT["format_vllm_input()<br/>Combine multimodal data"]
        TEMPLATE_RENDER["Template.render()<br/>Apply prompt template"]
        PROMPTS["List of prompts<br/>+ multi_modal_data"]
    end
    
    subgraph Inference["Inference Engine"]
        CLASSIFY["llm.classify()<br/>Batch classification"]
        ENGINE["vLLM Engine<br/>PagedAttention, batching"]
        OUTPUT["ClassificationOutput<br/>per prompt"]
        PROBS["output.outputs.probs[0]<br/>Extract P(yes)"]
    end
    
    LLM_INIT --> RUNNER
    LLM_INIT --> OVERRIDES
    OVERRIDES --> ARCH
    OVERRIDES --> TOKENS
    OVERRIDES --> FLAG
    
    USER_INPUT --> FORMAT
    FORMAT --> TEMPLATE_RENDER
    TEMPLATE_RENDER --> PROMPTS
    PROMPTS --> CLASSIFY
    CLASSIFY --> ENGINE
    ENGINE --> OUTPUT
    OUTPUT --> PROBS
    PROBS --> SCORES["List of scores"]
```

### Configuration Requirements

The vLLM interface requires specific `hf_overrides` to enable classification mode:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `architectures` | `["Qwen3VLForSequenceClassification"]` | Load classification model variant |
| `classifier_from_token` | `["no", "yes"]` | Define classification token vocabulary |
| `is_original_qwen3_reranker` | `True` | Enable reranker-specific behavior |
| `runner` | `"pooling"` | Enable pooling mode for classification |

The `classifier_from_token` parameter is critical—it specifies which tokens are used for classification and their order in the output probability array. The score is always extracted from index 0 of `output.outputs.probs`, which corresponds to the probability of the "yes" token (the second element in the classifier vocabulary).

**Sources:** [examples/reranker_vllm.ipynb:769-782](), [examples/reranker_vllm.ipynb:133-137]()

## Multimodal Content Handling

The relevance scoring mechanism seamlessly handles multimodal query-document pairs. Both text and visual content are encoded using the vision encoder before being processed by the language model:

```mermaid
graph LR
    subgraph QueryDoc["Query-Document Pair"]
        Q_TEXT["Query text"]
        Q_IMAGE["Query image<br/>(optional)"]
        D_TEXT["Document text"]
        D_IMAGE["Document image<br/>(optional)"]
    end
    
    subgraph Encoding["Content Encoding"]
        PARSE["parse_input_dict()<br/>Extract text & image"]
        VISION_TOK["Vision tokens<br/>&lt;|vision_start|&gt;&lt;|image_pad|&gt;&lt;|vision_end|&gt;"]
        TEXT_TOK["Text tokens<br/>Standard tokenization"]
        COMBINE["Combined sequence<br/>vision + text tokens"]
    end
    
    subgraph Processing["Cross-Modal Processing"]
        VISION_ENC["Vision Encoder<br/>Process image patches"]
        LM["Language Model<br/>Attend over vision + text"]
        CROSS["Cross-Attention<br/>Query ↔ Document"]
    end
    
    Q_TEXT --> PARSE
    Q_IMAGE --> PARSE
    D_TEXT --> PARSE
    D_IMAGE --> PARSE
    
    PARSE --> VISION_TOK
    PARSE --> TEXT_TOK
    VISION_TOK --> COMBINE
    TEXT_TOK --> COMBINE
    
    COMBINE --> VISION_ENC
    COMBINE --> LM
    VISION_ENC --> CROSS
    LM --> CROSS
    CROSS --> SCORE["Relevance Score"]
```

When images or videos are present, they are converted to vision tokens that are interleaved with text tokens. The vision encoder processes image patches, and the language model attends over both modalities to compute the final relevance score.

**Sources:** [examples/reranker_vllm.ipynb:46-81](), [README.md:232-248]()

## Evaluation Usage

The reranker evaluation pipeline demonstrates the scoring mechanism at scale:

```mermaid
graph TB
    subgraph Input["Evaluation Input"]
        EMB_OUTPUT["Embedding Output<br/>encode_embeddings.pkl<br/>Top-K candidates"]
        CONFIG["Dataset Config<br/>image_retrieval.yaml"]
    end
    
    subgraph Reranking["Reranking Process"]
        LOAD["Load candidates<br/>Load top-K per query"]
        BATCH["Batch Processing<br/>per_device_eval_batch_size"]
        RERANK["Qwen3VLReranker.process()<br/>Score all pairs"]
        SCORES_OUT["Reranked scores<br/>[score1, score2, ...]"]
        SORT["Sort by score<br/>Descending order"]
    end
    
    subgraph Output["Output Files"]
        RERANK_PKL["reranked_results.pkl<br/>indices + scores"]
        METRICS["Evaluation Metrics<br/>hit@k, ndcg@k"]
    end
    
    EMB_OUTPUT --> LOAD
    CONFIG --> LOAD
    LOAD --> BATCH
    BATCH --> RERANK
    RERANK --> SCORES_OUT
    SCORES_OUT --> SORT
    SORT --> RERANK_PKL
    RERANK_PKL --> METRICS
```

The evaluation script [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]() processes embeddings from the first-stage retrieval and reranks the top-K candidates. The script:

1. Loads embedding outputs from the first stage (typically top-100 candidates per query)
2. Batches query-candidate pairs for efficient processing
3. Computes relevance scores using the reranker
4. Sorts candidates by descending score
5. Saves reranked results and computes ranking metrics

**Example reranked output structure:**

| Field | Type | Description |
|-------|------|-------------|
| `reranked_indices` | `list[int]` | Original candidate indices sorted by relevance |
| `reranked_scores` | `list[float]` | Relevance scores in descending order |

**Sources:** [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157](), [examples/rerank_results/image_rerank_results.pkl](), [examples/rerank_results/text_rerank_results.pkl]()

## Token Probability Extraction Details

The relevance score is extracted from the model's output logits through the following process:

1. **Logit Generation**: The classification head produces raw logits for each token in `classifier_from_token`
2. **Softmax Normalization**: Logits are converted to probabilities that sum to 1.0
3. **Score Selection**: The probability of the "yes" token is selected as the relevance score

**Probability Interpretation:**

| Score Range | Interpretation |
|-------------|----------------|
| 0.9 - 1.0 | Very high relevance |
| 0.7 - 0.9 | High relevance |
| 0.5 - 0.7 | Moderate relevance |
| 0.3 - 0.5 | Low relevance |
| 0.0 - 0.3 | Very low relevance |

The binary framing with softmax ensures that scores are well-calibrated probabilities, making them directly comparable across different query-document pairs.

**Sources:** [examples/reranker_vllm.ipynb:136-137](), [README.md:87-88]()

---

# Page: Multimodal Input Processing

# Multimodal Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This document describes how the Qwen3-VL-Embedding and Qwen3-VL-Reranker models process multimodal inputs, including text, images, and videos. It covers the input format specifications, vision token generation, video frame sampling, and preprocessing pipeline. For information about the overall model architecture, see [Model Architecture](#3). For usage examples, see [Usage Guide](#4).

## Overview

The Qwen3-VL-Embedding and Qwen3-VL-Reranker models accept three types of inputs that can be combined in a single request:
- **Text**: Strings or lists of strings
- **Images**: Local file paths, URLs, PIL Image objects, or lists thereof
- **Videos**: Local file paths, URLs, frame sequences, or lists thereof

All inputs are processed through a unified framework that converts visual content into vision tokens and combines them with text tokens in a shared semantic space.

**Sources:** [README.md:231-270](), [README.md:275-288]()

## Input Format Specification

### Multimodal Object Structure

The fundamental unit of input is a **multimodal object** - a Python dictionary that can contain any combination of modalities:

```mermaid
graph TB
    subgraph "Multimodal Object Dictionary"
        TEXT["'text': str | list[str]"]
        IMAGE["'image': path | URL | PIL.Image | list"]
        VIDEO["'video': path | URL | frames | list"]
        INST["'instruction': str (optional)"]
        FPS["'fps': float (optional)"]
        MAXF["'max_frames': int (optional)"]
    end
    
    subgraph "Embedding Model Input"
        EMB_LIST["List[multimodal_object]"]
    end
    
    subgraph "Reranker Model Input"
        RANK_DICT["Dictionary with:<br/>- query: multimodal_object<br/>- documents: list[multimodal_object]<br/>- instruction (optional)<br/>- fps, max_frames (optional)"]
    end
    
    TEXT --> EMB_LIST
    IMAGE --> EMB_LIST
    VIDEO --> EMB_LIST
    INST --> EMB_LIST
    
    TEXT --> RANK_DICT
    IMAGE --> RANK_DICT
    VIDEO --> RANK_DICT
```

**Sources:** [README.md:231-270](), [examples/embedding.ipynb:171-181](), [examples/Qwen3VL_Multimodal_RAG.ipynb:209-212]()

### Input Type Details

| Modality | Supported Formats | Example |
|----------|-------------------|---------|
| **Text** | `str`, `list[str]` | `"A woman playing with her dog"` |
| **Image** | Local path, URL, `PIL.Image.Image`, list of any | `"path/to/image.jpg"`, `"https://example.com/image.png"` |
| **Video** | Local path, URL, frame sequence (`list[PIL.Image]`), list of any | `"path/to/video.mp4"`, `[frame1, frame2, ...]` |

**Sources:** [README.md:234-246]()

### Model-Specific Input Formats

```mermaid
graph LR
    subgraph "Embedding Model"
        EMB_IN["List of dicts<br/>Each dict = multimodal object"]
        EMB_PROC["Qwen3VLEmbedder.process()"]
        EMB_OUT["Tensor [N, D]"]
        
        EMB_IN --> EMB_PROC --> EMB_OUT
    end
    
    subgraph "Reranker Model"
        RNK_IN["Single dict with:<br/>query, documents, instruction"]
        RNK_PROC["Qwen3VLReranker.process()"]
        RNK_OUT["List of scores [N]"]
        
        RNK_IN --> RNK_PROC --> RNK_OUT
    end
```

**Embedding Model Example:**
```python
inputs = [
    {"text": "A woman playing with her dog", "instruction": "Retrieve relevant images"},
    {"image": "demo.jpeg"},
    {"text": "Description", "image": "demo.jpeg"}  # Mixed modality
]
embeddings = embedder.process(inputs)  # Returns [3, 2048] tensor
```

**Reranker Model Example:**
```python
inputs = {
    "query": {"text": "A woman playing with her dog"},
    "documents": [
        {"text": "A woman shares a joyful moment..."},
        {"image": "demo.jpeg"},
        {"text": "Description", "image": "demo.jpeg"}
    ],
    "instruction": "Retrieve relevant images or text",
    "fps": 1.0,
    "max_frames": 64
}
scores = reranker.process(inputs)  # Returns [3] scores
```

**Sources:** [README.md:160-185](), [README.md:197-222](), [examples/embedding.ipynb:172-184]()

## Vision Token Generation

### Image Processing Pipeline

Images are converted into a grid of vision tokens based on their resolution and the model's pixel constraints:

```mermaid
graph TB
    IMG_INPUT["Image Input<br/>(path/URL/PIL.Image)"]
    LOAD["Load & Validate"]
    RESIZE["Smart Resize<br/>Based on min_pixels, max_pixels"]
    PATCH["Divide into Patches<br/>(e.g., 14x14 pixel patches)"]
    VISION_TOKENS["Vision Tokens<br/>[num_patches, hidden_dim]"]
    GRID["image_grid_thw<br/>(temporal, height, width)"]
    
    IMG_INPUT --> LOAD --> RESIZE --> PATCH --> VISION_TOKENS
    RESIZE --> GRID
    
    style VISION_TOKENS fill:#e1f5ff
    style GRID fill:#fff4e1
```

The model uses **dynamic resolution** to adapt to various image sizes while respecting constraints:

| Parameter | 2B Model Default | 8B Model Default | Description |
|-----------|------------------|------------------|-------------|
| `min_pixels` | 4,096 | 4,096 | Minimum pixels (e.g., 64×64) |
| `max_pixels` | 1,843,200 | 1,843,200 | Maximum pixels per image (≈1280×1440) |
| `total_pixels` | 7,864,320 | 7,864,320 | Maximum total pixels for videos (×2 internally) |

**Vision Token Count Calculation:**
- Each patch is typically 14×14 pixels
- For a 1280×1440 image: ~(1280/14) × (1440/14) ≈ 91 × 102 ≈ 9,282 vision tokens
- Images are resized if they exceed `max_pixels` or fall below `min_pixels`

**Sources:** [README.md:277-287](), [README.md:63-68]()

### Video Frame Sampling

Videos require additional processing to extract representative frames before converting to vision tokens:

```mermaid
graph TB
    VID_INPUT["Video Input<br/>(path/URL/frame_list)"]
    CHECK{Is video file?}
    EXTRACT["Extract Frames<br/>Using fps parameter"]
    LIMIT["Limit to max_frames"]
    FRAMES["Frame Sequence<br/>[num_frames, H, W, C]"]
    PROCESS["Process Each Frame<br/>as Image"]
    VID_TOKENS["Video Vision Tokens<br/>[num_frames × patches, D]"]
    
    VID_INPUT --> CHECK
    CHECK -->|Yes| EXTRACT
    CHECK -->|No| FRAMES
    EXTRACT --> LIMIT --> FRAMES
    FRAMES --> PROCESS --> VID_TOKENS
    
    style VID_TOKENS fill:#e1f5ff
```

**Video Sampling Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `fps` | 1.0 | Frames per second to sample from video files |
| `max_frames` | 64 | Maximum number of frames to process |

**Frame Extraction Logic:**
- For video files (`.mp4`, `.avi`, etc.): Frames are extracted using `fps` parameter
- For pre-extracted frames: Passed directly as a list of PIL Images
- Each frame is then processed independently as an image (subject to `min_pixels`/`max_pixels`)
- **Total pixel constraint:** For 16-frame video, each frame can have up to 983,040 pixels (1280×768)

**Calculation Example:**
```
total_pixels = 7,864,320 (multiplied by 2 internally = 15,728,640)
For 16 frames: 15,728,640 / 16 = 983,040 pixels per frame
This allows approximately 1280×768 resolution per frame
```

**Sources:** [README.md:252-256](), [README.md:282-286](), [examples/embedding.ipynb:118-132]()

## Preprocessing Architecture

### Data Flow Overview

```mermaid
graph TB
    subgraph "User Input Layer"
        USER_TEXT["Text strings"]
        USER_IMG["Image paths/URLs/objects"]
        USER_VID["Video paths/frames"]
        USER_INST["Instructions (optional)"]
    end
    
    subgraph "Qwen3VLEmbedder/Reranker"
        PROCESS["process() method"]
        BUILD_INPUT["_build_multimodal_input()"]
        PROCESSOR["Qwen2VLProcessor"]
    end
    
    subgraph "Processing Pipeline"
        TEXT_TOK["Text Tokenization<br/>Qwen2TokenizerFast"]
        IMG_PROC["Image Processing<br/>Qwen2VLImageProcessor"]
        VID_PROC["Video Processing<br/>Frame extraction + resize"]
        
        TEXT_TOK_OUT["input_ids<br/>attention_mask"]
        IMG_TOK_OUT["pixel_values<br/>image_grid_thw"]
        VID_TOK_OUT["pixel_values (frames)<br/>image_grid_thw (per frame)"]
    end
    
    subgraph "Model Input"
        UNIFIED["Unified Tensor Dict:<br/>- input_ids<br/>- attention_mask<br/>- pixel_values<br/>- image_grid_thw"]
    end
    
    USER_TEXT --> PROCESS
    USER_IMG --> PROCESS
    USER_VID --> PROCESS
    USER_INST --> PROCESS
    
    PROCESS --> BUILD_INPUT --> PROCESSOR
    
    PROCESSOR --> TEXT_TOK --> TEXT_TOK_OUT
    PROCESSOR --> IMG_PROC --> IMG_TOK_OUT
    PROCESSOR --> VID_PROC --> VID_TOK_OUT
    
    TEXT_TOK_OUT --> UNIFIED
    IMG_TOK_OUT --> UNIFIED
    VID_TOK_OUT --> UNIFIED
    
    style UNIFIED fill:#e1f5ff
```

**Sources:** [README.md:160-185](), [examples/embedding.ipynb:86-100]()

### Tokenization and Collation

For evaluation workloads, the `MultimodalEvalDataCollator` handles batch preparation:

```mermaid
graph TB
    subgraph "Dataset Loader Output"
        RAW_BATCH["Raw batch items:<br/>- query_input or cand_input<br/>- dataset_infos"]
    end
    
    subgraph "MultimodalEvalDataCollator"
        COLLATE["__call__(batch)"]
        SIDE{encode_side?}
        EXTRACT_QRY["Extract query_input"]
        EXTRACT_CAND["Extract cand_input"]
        TO_PROCESSOR["Send to model processor"]
    end
    
    subgraph "Processor Operations"
        TOKEN["Tokenize text"]
        RESIZE["Resize images"]
        PAD["Pad sequences"]
        GRID["Compute image_grid_thw"]
    end
    
    subgraph "Output Tensors"
        OUT_IDS["input_ids: [B, L]"]
        OUT_MASK["attention_mask: [B, L]"]
        OUT_PIX["pixel_values: [B, N, C, H, W]"]
        OUT_GRID["image_grid_thw: [B, N, 3]"]
        OUT_INFO["dataset_infos: list"]
    end
    
    RAW_BATCH --> COLLATE --> SIDE
    SIDE -->|qry| EXTRACT_QRY --> TO_PROCESSOR
    SIDE -->|cand| EXTRACT_CAND --> TO_PROCESSOR
    
    TO_PROCESSOR --> TOKEN
    TO_PROCESSOR --> RESIZE
    TO_PROCESSOR --> PAD
    TO_PROCESSOR --> GRID
    
    TOKEN --> OUT_IDS
    PAD --> OUT_MASK
    RESIZE --> OUT_PIX
    GRID --> OUT_GRID
    COLLATE --> OUT_INFO
    
    style OUT_IDS fill:#e1f5ff
    style OUT_PIX fill:#e1ffe1
```

**Key Operations:**

1. **Text Tokenization:** Uses `Qwen2TokenizerFast` to convert text into token IDs
2. **Image Resizing:** Applies smart resizing based on `min_pixels`, `max_pixels` constraints
3. **Padding:** Pads sequences to uniform length within batch
4. **Grid Metadata:** Computes `image_grid_thw` tensors indicating (temporal, height, width) dimensions for each image/video

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:206-215](), [src/evaluation/mmeb_v2/eval_embedding.py:242-251]()

### Special Token Handling

The preprocessing pipeline inserts special tokens to demarcate different content types:

```
[Text tokens] <|vision_start|> [Vision tokens] <|vision_end|> [More text tokens]
```

For mixed-modality inputs (text + image), both modalities are encoded in a single sequence with vision tokens interspersed among text tokens. The model's attention mechanism allows it to process both types of tokens jointly.

**Sources:** [README.md:79-87]()

## Initialization Parameters

The following parameters control multimodal input processing when initializing `Qwen3VLEmbedder` or `Qwen3VLReranker`:

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,           # Maximum sequence length (text + vision tokens)
    min_pixels=4096,           # Minimum pixels for input images (e.g., 64×64)
    max_pixels=1843200,        # Maximum pixels per image (~1280×1440)
    total_pixels=7864320,      # Maximum total pixels for videos (×2 internally)
    fps=1.0,                   # Default frame sampling rate for video files
    max_frames=64,             # Maximum number of video frames to process
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_length` | int | 8192 | Context window for combined text+vision tokens |
| `min_pixels` | int | 4,096 | Minimum image resolution (prevents over-compression) |
| `max_pixels` | int | 1,843,200 | Maximum pixels per image (prevents OOM errors) |
| `total_pixels` | int | 7,864,320 | Maximum total pixels across all video frames |
| `fps` | float | 1.0 | Frame extraction rate for video files |
| `max_frames` | int | 64 | Maximum frames to extract from videos |

**Memory Considerations:**
- Higher `max_pixels` and `max_frames` increase GPU memory usage
- Vision tokens consume the same memory as text tokens in the context window
- For a 1280×1440 image: ~9,282 vision tokens (leaving ~2,000 tokens for text with `max_length=8192`)

**Sources:** [README.md:275-288](), [examples/embedding.ipynb:93-98]()

## Implementation Details

### File Processing

The models automatically handle various input formats without requiring explicit preprocessing:

```mermaid
graph LR
    subgraph "Image Input Types"
        IMG_PATH["Local file path"]
        IMG_URL["HTTP/HTTPS URL"]
        IMG_PIL["PIL.Image object"]
        IMG_LIST["List of any above"]
    end
    
    subgraph "Processing Layer"
        LOADER["Qwen2VLProcessor<br/>handles all formats"]
    end
    
    subgraph "Output"
        TENSORS["Unified tensor format"]
    end
    
    IMG_PATH --> LOADER
    IMG_URL --> LOADER
    IMG_PIL --> LOADER
    IMG_LIST --> LOADER
    
    LOADER --> TENSORS
```

**URL Handling:** The processor automatically downloads images from URLs during preprocessing.

**Path Resolution:** For evaluation datasets, paths are resolved relative to configured base directories:
- `image_root`: Base directory for image files
- `video_root`: Base directory for video files
- `frame_root`: Base directory for extracted video frames

**Sources:** [README.md:234-246](), [src/evaluation/mmeb_v2/eval_embedding.py:176-180]()

### Batch Processing in Evaluation

During distributed evaluation, the `encode_embeddings` function processes batches efficiently:

```python
@torch.no_grad()
def encode_embeddings(
    model: MMEBEmbeddingModel,
    loader: DataLoader,
    encode_side: str,  # 'qry' or 'cand'
    full_dataset_len: int,
    description: str = "Encoding"
) -> tuple[np.ndarray, list]:
```

**Process:**
1. Batch items are collated by `MultimodalEvalDataCollator`
2. Model encodes batch using `model.encode_input(batch_inputs)`
3. Embeddings are accumulated and synchronized across DDP processes
4. Metadata (ground truth labels, candidate IDs) is tracked separately

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-106]()

## Usage Examples

### Basic Mixed-Modality Embedding

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

embedder = Qwen3VLEmbedder("./models/Qwen3-VL-Embedding-2B")

# Mix of text-only, image-only, and text+image inputs
inputs = [
    {"text": "A beach scene", "instruction": "Retrieve relevant images"},
    {"image": "beach.jpg"},
    {"text": "Description", "image": "beach.jpg"}
]

embeddings = embedder.process(inputs)  # [3, 2048] tensor
```

### Video Input with Custom Sampling

```python
# Extract 8 frames at 2 fps from a video file
video_input = {
    "video": "action.mp4",
    "fps": 2.0,
    "max_frames": 8,
    "instruction": "Classify the video action"
}

embedding = embedder.process([video_input])  # [1, 2048] tensor
```

### Reranker with Mixed Queries

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

reranker = Qwen3VLReranker("./models/Qwen3-VL-Reranker-2B")

inputs = {
    "query": {"text": "Find documents about climate change"},
    "documents": [
        {"text": "Climate change report..."},
        {"image": "chart.png"},  # Visual document
        {"text": "Intro", "image": "diagram.jpg"}  # Mixed
    ]
}

scores = reranker.process(inputs)  # [3] scores
```

**Sources:** [examples/embedding.ipynb:171-184](), [examples/Qwen3VL_Multimodal_RAG.ipynb:242-262](), [README.md:208-222]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This document provides comprehensive technical specifications for using the Qwen3-VL-Embedding and Qwen3-VL-Reranker models. It covers both the Transformers interface (native Python API using `Qwen3VLEmbedder` and `Qwen3VLReranker` classes) and the vLLM interface (high-throughput serving using `LLM` class). For architectural details about the dual-tower and single-tower designs, see [Model Architecture](#3). For practical end-to-end examples, see [Examples and Recipes](#6).

The guide assumes models have been downloaded following [Downloading Models](#2.2) and the environment has been configured per [Installation and Environment Setup](#2.1).

---

## Interface Selection Overview

The repository provides two parallel deployment interfaces for both embedding generation and reranking operations:

```mermaid
graph TB
    subgraph Input["Input Layer"]
        MM["Multimodal Objects<br/>{text, image, video}"]
    end
    
    subgraph Interfaces["API Interfaces"]
        TF["Transformers Interface<br/>src.models.*"]
        VLLM["vLLM Interface<br/>vllm.LLM"]
    end
    
    subgraph TF_Classes["Transformers Classes"]
        Embedder["Qwen3VLEmbedder<br/>.process()"]
        Reranker["Qwen3VLReranker<br/>.process()"]
    end
    
    subgraph VLLM_Methods["vLLM Methods"]
        Embed["LLM(runner='pooling')<br/>.embed()"]
        Score["LLM(runner='pooling')<br/>.score()"]
    end
    
    subgraph Output["Output Layer"]
        Vectors["Embeddings<br/>torch.Tensor"]
        Scores["Relevance Scores<br/>List[float]"]
    end
    
    MM --> TF
    MM --> VLLM
    
    TF --> Embedder
    TF --> Reranker
    
    VLLM --> Embed
    VLLM --> Score
    
    Embedder --> Vectors
    Reranker --> Scores
    Embed --> Vectors
    Score --> Scores
```

**Sources:** [README.md:145-299]()

---

## Transformers Interface

The Transformers interface provides native Python classes located in the `src.models` module. This interface offers simplicity and direct control over model parameters.

### Architecture Mapping

```mermaid
graph LR
    subgraph Models["Model Files"]
        EmbedFile["src/models/<br/>qwen3_vl_embedding.py"]
        RerankFile["src/models/<br/>qwen3_vl_reranker.py"]
    end
    
    subgraph Classes["Exported Classes"]
        EmbedClass["Qwen3VLEmbedder"]
        RerankClass["Qwen3VLReranker"]
    end
    
    subgraph Methods["Primary Methods"]
        ProcessEmbed[".process(inputs)<br/>→ torch.Tensor"]
        ProcessRerank[".process(inputs)<br/>→ List[float]"]
    end
    
    EmbedFile --> EmbedClass
    RerankFile --> RerankClass
    
    EmbedClass --> ProcessEmbed
    RerankClass --> ProcessRerank
```

**Sources:** [README.md:149-256]()

### Embedding Generation

The `Qwen3VLEmbedder` class generates semantic embeddings for multimodal inputs through a unified dual-tower architecture.

#### Initialization

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,
    min_pixels=4096,
    max_pixels=1843200,
    total_pixels=7864320,
    fps=1.0,
    num_frames=64,
    max_frames=64,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

#### Parameter Specifications

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | Required | Local path or Hugging Face model ID |
| `max_length` | int | 8192 | Maximum sequence length for tokenization |
| `min_pixels` | int | 4096 | Minimum pixel count for input images |
| `max_pixels` | int | 1843200 | Maximum pixel count for images (~1280×1440) |
| `total_pixels` | int | 7864320 | Maximum total pixels for videos (multiplied by 2 internally) |
| `fps` | float | 1.0 | Default frame sampling rate for video files |
| `num_frames` | int | 64 | Default frame count for frame sequence inputs |
| `max_frames` | int | 64 | Maximum frames allowed for video inputs |
| `torch_dtype` | torch.dtype | None | Data type for model weights (e.g., `torch.bfloat16`) |
| `attn_implementation` | str | None | Attention mechanism (`"flash_attention_2"` for optimization) |

**Sources:** [README.md:341-356]()

#### Process Method

The `.process()` method accepts a list of multimodal object dictionaries and returns a normalized embedding tensor.

```python
inputs = [
    {
        "text": "A woman playing with her dog on a beach at sunset.",
        "instruction": "Retrieve images or text relevant to the user's query."
    },
    {
        "text": "A woman shares a joyful moment with her golden retriever..."
    },
    {
        "image": "https://example.com/image.jpg"
    },
    {
        "text": "Caption text",
        "image": "/path/to/image.png"
    }
]

embeddings = model.process(inputs)  # Returns: torch.Tensor of shape (4, embedding_dim)
```

**Input Format:**
- **Type:** `List[Dict[str, Any]]`
- **Keys per dictionary:**
  - `text` (optional): String content
  - `image` (optional): Path, URL, or `PIL.Image.Image`
  - `video` (optional): Path, URL, or frame sequence
  - `instruction` (optional): Task-specific instruction string
  - `fps` (optional): Video sampling rate (overrides model default)
  - `max_frames` (optional): Maximum frames (overrides model default)

**Output:**
- **Type:** `torch.Tensor`
- **Shape:** `(batch_size, embedding_dim)`
  - 2B model: `embedding_dim = 2048`
  - 8B model: `embedding_dim = 4096`
- **Normalization:** Embeddings are L2-normalized for cosine similarity

**Sources:** [README.md:152-178](), [README.md:325-329](), [README.md:341-356]()

### Reranking Documents

The `Qwen3VLReranker` class computes relevance scores for query-document pairs through cross-attention mechanisms.

#### Initialization

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

The reranker shares initialization parameters with the embedder except for dimension-related settings, as it outputs scalar scores rather than vectors.

**Sources:** [README.md:230-239]()

#### Process Method

The `.process()` method accepts a dictionary containing a query and document list, returning relevance scores.

```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {
        "text": "A woman playing with her dog on a beach at sunset."
    },
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://example.com/demo.jpeg"},
        {
            "text": "Mixed-modal document",
            "image": "https://example.com/demo.jpeg"
        }
    ],
    "fps": 1.0,
    "max_frames": 64
}

scores = model.process(inputs)  # Returns: List[float] with 3 scores
```

**Input Format:**
- **Type:** `Dict[str, Any]`
- **Required keys:**
  - `query`: Multimodal object dictionary
  - `documents`: List of multimodal object dictionaries
- **Optional keys:**
  - `instruction`: Task description (default: "Represent the user's input")
  - `fps`: Video sampling rate
  - `max_frames`: Maximum video frames

**Output:**
- **Type:** `List[float]`
- **Length:** Equal to `len(documents)`
- **Range:** Unbounded float values (higher = more relevant)
- **Computation:** Derived from `P(yes) / (P(yes) + P(no))` token probabilities

**Sources:** [README.md:241-256](), [README.md:330-336]()

---

## vLLM Interface

The vLLM interface provides high-throughput serving capabilities using the `vllm.LLM` class with `runner="pooling"` mode. This interface is optimized for production deployments requiring batch processing and efficient GPU utilization.

```mermaid
graph TB
    subgraph Init["Initialization"]
        ModelPath["model='Qwen/Qwen3-VL-Embedding-2B'"]
        Runner["runner='pooling'"]
        Overrides["hf_overrides={...}<br/>(Reranker only)"]
    end
    
    subgraph LLM_Class["vllm.LLM Instance"]
        EmbedMethod[".embed(inputs)<br/>→ List[EmbeddingRequestOutput]"]
        ScoreMethod[".score(query, documents)<br/>→ List[RequestOutput]"]
    end
    
    subgraph Processing["Output Extraction"]
        EmbedExtract["outputs[i].outputs.embedding"]
        ScoreExtract["outputs[i].outputs.score"]
    end
    
    ModelPath --> LLM_Class
    Runner --> LLM_Class
    Overrides --> LLM_Class
    
    LLM_Class --> EmbedMethod
    LLM_Class --> ScoreMethod
    
    EmbedMethod --> EmbedExtract
    ScoreMethod --> ScoreExtract
```

**Sources:** [README.md:180-299]()

### vLLM Embedding Generation

#### Model Initialization

```python
from vllm import LLM

model = LLM(
    model="Qwen/Qwen3-VL-Embedding-2B",  # or local path
    runner="pooling"
)
```

The `runner="pooling"` parameter is required to enable embedding extraction mode. Without this parameter, vLLM defaults to text generation mode.

**Sources:** [README.md:199]()

#### Input Formatting

vLLM requires explicit vision token placeholders and a different input structure:

```python
from io import BytesIO
import requests
from PIL import Image

def get_image_from_url(url) -> Image.Image:
    response = requests.get(url)
    img = Image.open(BytesIO(response.content)).convert("RGB")
    return img

image = get_image_from_url("https://example.com/image.jpg")
image_placeholder = "<|vision_start|><|image_pad|><|vision_end|>"

inputs = [
    {
        "prompt": "Text-only input"
    },
    {
        "prompt": image_placeholder,
        "multi_modal_data": {"image": image}
    },
    {
        "prompt": f"{image_placeholder}\nCaption text",
        "multi_modal_data": {"image": image}
    }
]
```

**Vision Token Requirements:**
- **Text-only:** No special tokens needed
- **Image input:** Must include `<|vision_start|><|image_pad|><|vision_end|>` in prompt
- **Mixed-modal:** Image placeholder followed by text content
- **Multi-modal data:** Passed via `multi_modal_data` dictionary with `"image"` key

**Sources:** [README.md:182-218]()

#### Embed Method

```python
outputs = model.embed(inputs)
embeddings = torch.tensor([o.outputs.embedding for o in outputs])
```

**Output Structure:**
- **Type:** `List[EmbeddingRequestOutput]`
- **Access pattern:** `outputs[i].outputs.embedding`
- **Embedding type:** List or array (convert to `torch.Tensor` for operations)
- **Normalization:** Pre-normalized for cosine similarity

**Sources:** [README.md:220-223]()

### vLLM Reranking

#### Model Initialization with Configuration Override

The reranker requires explicit `hf_overrides` configuration to enable scoring mode:

```python
from vllm import LLM

model = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True
    }
)
```

**Configuration Keys:**
- `architectures`: Specifies sequence classification architecture
- `classifier_from_token`: Token identifiers for probability computation
- `is_original_qwen3_reranker`: Flag for compatibility mode

**Sources:** [README.md:264-272]()

#### Score Method Input Format

vLLM reranker uses a different input structure compared to Transformers:

```python
query = "A woman playing with her dog on a beach at sunset."

documents = {
    "content": [
        {
            "type": "text",
            "text": "Document text content"
        },
        {
            "type": "image_url",
            "image_url": {
                "url": "https://example.com/image.jpg"
            }
        },
        {
            "type": "video_url",
            "video_url": {
                "url": "https://example.com/video.mp4"
            }
        }
    ]
}

outputs = model.score(query, documents)
scores = [output.outputs.score for output in outputs]
```

**Document Content Types:**

| Type | Structure | Purpose |
|------|-----------|---------|
| `text` | `{"type": "text", "text": "..."}` | Plain text documents |
| `image_url` | `{"type": "image_url", "image_url": {"url": "..."}}` | Image documents via URL |
| `video_url` | `{"type": "video_url", "video_url": {"url": "..."}}` | Video documents via URL |

**Output Extraction:**
```python
relevance_scores = [output.outputs.score for output in outputs]
```

**Sources:** [README.md:274-299]()

---

## Advanced Configuration

### Flash Attention 2 Optimization

Both Transformers and vLLM interfaces support Flash Attention 2 for memory efficiency and speed improvements:

```python
# Transformers
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    attn_implementation="flash_attention_2"
)

# Note: Requires flash-attn package installation
# pip install flash-attn
```

Flash Attention 2 reduces memory consumption during attention computation and accelerates forward passes, particularly beneficial for high-resolution images or long videos.

**Sources:** [README.md:159-161](), [README.md:237-238]()

### Data Type Configuration

Precision control via `torch_dtype` parameter:

```python
import torch

# Full precision (default)
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.float32
)

# Half precision (recommended)
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16
)
```

**Precision Comparison:**

| Data Type | Memory Usage | Speed | Precision | Recommendation |
|-----------|--------------|-------|-----------|----------------|
| `torch.float32` | High (baseline) | Slower | Highest | Development/debugging |
| `torch.bfloat16` | 50% reduction | ~2x faster | Sufficient | Production (recommended) |
| `torch.float16` | 50% reduction | ~2x faster | Lower range | Use with caution |

**Sources:** [README.md:160](), [README.md:237](), [README.md:352]()

### Video Processing Parameters

Fine-grained control over video sampling behavior:

```mermaid
graph LR
    subgraph Input["Video Input"]
        VidFile["Video File<br/>(e.g., .mp4)"]
        VidFrames["Frame Sequence<br/>(List[PIL.Image])"]
    end
    
    subgraph Params["Sampling Parameters"]
        FPS["fps=1.0<br/>Frames per second"]
        MaxFrames["max_frames=64<br/>Maximum frame count"]
        NumFrames["num_frames=64<br/>Default for sequences"]
        TotalPixels["total_pixels=7864320<br/>Pixel budget"]
    end
    
    subgraph Output["Sampled Frames"]
        SampledFrames["Selected Frames<br/>(≤ max_frames)"]
    end
    
    VidFile --> FPS
    VidFile --> MaxFrames
    VidFile --> TotalPixels
    VidFrames --> NumFrames
    
    FPS --> SampledFrames
    MaxFrames --> SampledFrames
    NumFrames --> SampledFrames
    TotalPixels --> SampledFrames
```

**Parameter Specifications:**

| Parameter | Scope | Default | Description |
|-----------|-------|---------|-------------|
| `fps` | Model init / Per-input | 1.0 | Frame extraction rate for video files (frames per second) |
| `max_frames` | Model init / Per-input | 64 | Upper limit on extracted frames |
| `num_frames` | Model init only | 64 | Default frame count when input is a frame sequence |
| `total_pixels` | Model init only | 7864320 | Total pixel budget for video (internally multiplied by 2)<br/>For 16 frames: 983040 pixels/frame (~1280×768) |

**Calculation Example:**
```python
# For a 10-second video with fps=1.0 and max_frames=64
# Expected frames: min(10 * 1.0, 64) = 10 frames

# For a 100-second video with fps=2.0 and max_frames=64  
# Expected frames: min(100 * 2.0, 64) = 64 frames (capped)
```

**Per-Input Override:**
```python
# Model-level defaults
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    fps=1.0,
    max_frames=64
)

# Override for specific input
inputs = [{
    "video": "/path/to/video.mp4",
    "fps": 2.0,        # Override model default
    "max_frames": 32   # Override model default
}]
```

**Sources:** [README.md:241-256](), [README.md:318-322](), [README.md:349-351]()

### Image Resolution Constraints

Control image processing through pixel boundaries:

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    min_pixels=4096,      # Minimum: 64×64
    max_pixels=1843200    # Maximum: ~1280×1440
)
```

**Pixel Parameter Effects:**

| Parameter | Value | Equivalent Resolution | Behavior |
|-----------|-------|----------------------|----------|
| `min_pixels` | 4096 | 64×64 | Images smaller than this are upscaled |
| `max_pixels` | 1843200 | ~1280×1440 | Images larger than this are downscaled |

**Processing Logic:**
1. If image pixels < `min_pixels`: Upscale to meet minimum
2. If image pixels > `max_pixels`: Downscale to meet maximum
3. Otherwise: Use original resolution
4. Aspect ratio is preserved during scaling

**Sources:** [README.md:345-346]()

---

## Input Format Specifications

### Multimodal Object Dictionary Schema

The fundamental data structure for all model inputs:

```mermaid
graph TB
    subgraph MMObject["Multimodal Object Dictionary"]
        Text["text: str<br/>(optional)"]
        Image["image: str | PIL.Image<br/>(optional)"]
        Video["video: str | List[PIL.Image]<br/>(optional)"]
        Instruction["instruction: str<br/>(optional)"]
        FPS["fps: float<br/>(optional)"]
        MaxFrames["max_frames: int<br/>(optional)"]
    end
    
    subgraph ImageTypes["Image Value Types"]
        ImgPath["Local file path<br/>'/path/to/image.jpg'"]
        ImgURL["Network URL<br/>'https://...'"]
        ImgPIL["PIL.Image.Image instance"]
    end
    
    subgraph VideoTypes["Video Value Types"]
        VidPath["Local file path<br/>'/path/to/video.mp4'"]
        VidURL["Network URL<br/>'https://...'"]
        VidFrames["List[PIL.Image.Image]<br/>Frame sequence"]
    end
    
    Image --> ImgPath
    Image --> ImgURL
    Image --> ImgPIL
    
    Video --> VidPath
    Video --> VidURL
    Video --> VidFrames
```

**Complete Specification:**

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `text` | `str` | No | Text content or query string |
| `image` | `str \| PIL.Image.Image` | No | Image file path, URL, or PIL object |
| `video` | `str \| List[PIL.Image.Image]` | No | Video file path, URL, or frame sequence |
| `instruction` | `str` | No | Task-specific instruction (embedding only) |
| `fps` | `float` | No | Frame sampling rate for video files |
| `max_frames` | `int` | No | Maximum frames to extract from videos |

**Validity Rules:**
- At least one of `text`, `image`, or `video` must be present
- `instruction` is only applicable for embedding generation, not reranking
- `fps` and `max_frames` only apply when `video` value is a file path or URL
- All keys are optional, but an empty dictionary is invalid

**Sources:** [README.md:303-322]()

### Embedding Model Input Structure

**Transformers Interface:**
```python
inputs: List[Dict[str, Any]] = [
    {"text": "query text", "instruction": "..."},
    {"image": "/path/to/img.jpg"},
    {"video": "https://example.com/vid.mp4", "fps": 2.0, "max_frames": 32},
    {"text": "caption", "image": "img.jpg", "video": "vid.mp4"}
]

embeddings = model.process(inputs)
```

**vLLM Interface:**
```python
inputs: List[Dict[str, Any]] = [
    {"prompt": "text-only prompt"},
    {"prompt": "<|vision_start|><|image_pad|><|vision_end|>",
     "multi_modal_data": {"image": pil_image}},
    {"prompt": "<|vision_start|><|image_pad|><|vision_end|>\ntext",
     "multi_modal_data": {"image": pil_image}}
]

outputs = model.embed(inputs)
```

**Key Differences:**

| Aspect | Transformers | vLLM |
|--------|-------------|------|
| Top-level key | Direct keys in dict | `"prompt"` + `"multi_modal_data"` |
| Vision tokens | Implicit | Explicit placeholders required |
| Image passing | Direct value | Via `multi_modal_data["image"]` |
| Instruction | Separate key | Include in prompt text |

**Sources:** [README.md:164-174](), [README.md:203-218](), [README.md:325-329]()

### Reranker Model Input Structure

**Transformers Interface:**
```python
inputs: Dict[str, Any] = {
    "query": {"text": "query text"},
    "documents": [
        {"text": "doc1"},
        {"image": "doc2.jpg"},
        {"text": "doc3", "image": "doc3.jpg"}
    ],
    "instruction": "Task description",
    "fps": 1.0,
    "max_frames": 64
}

scores = model.process(inputs)
```

**vLLM Interface:**
```python
query: str = "query text"

documents: Dict[str, List[Dict[str, Any]]] = {
    "content": [
        {"type": "text", "text": "doc1"},
        {"type": "image_url", "image_url": {"url": "https://..."}},
        {"type": "video_url", "video_url": {"url": "https://..."}}
    ]
}

outputs = model.score(query, documents)
```

**Structural Comparison:**

| Component | Transformers | vLLM |
|-----------|-------------|------|
| Query format | Multimodal object dict | Plain string |
| Document container | List of multimodal objects | `{"content": [...]}` |
| Document format | Multimodal object dict | Type-specific dicts |
| Instruction | Top-level key | Not supported |
| Video parameters | Top-level keys | Not supported |

**Sources:** [README.md:241-256](), [README.md:274-299](), [README.md:330-336]()

### Vision Token Specifications

For vLLM interface, explicit vision token markers are required:

```python
IMAGE_PLACEHOLDER = "<|vision_start|><|image_pad|><|vision_end|>"
VIDEO_PLACEHOLDER = "<|vision_start|><|video_pad|><|vision_end|>"
```

**Token Semantics:**

| Token | Purpose | Position |
|-------|---------|----------|
| `<|vision_start|>` | Begin vision content | Before vision tokens |
| `<|image_pad|>` | Image content placeholder | Between start/end for images |
| `<|video_pad|>` | Video content placeholder | Between start/end for videos |
| `<|vision_end|>` | End vision content | After vision tokens |

**Usage Patterns:**
```python
# Image-only
prompt = "<|vision_start|><|image_pad|><|vision_end|>"

# Image with text caption
prompt = "<|vision_start|><|image_pad|><|vision_end|>\nCaption text here"

# Text query for image retrieval (no vision tokens needed)
prompt = "Find images of a sunset"
```

**Sources:** [README.md:202]()

### Complete Input Examples

**Text-Only Input:**
```python
# Transformers
{"text": "Machine learning algorithms"}

# vLLM
{"prompt": "Machine learning algorithms"}
```

**Image-Only Input:**
```python
# Transformers
{"image": "/data/images/photo.jpg"}

# vLLM
{
    "prompt": "<|vision_start|><|image_pad|><|vision_end|>",
    "multi_modal_data": {"image": pil_image}
}
```

**Video Input with Parameters:**
```python
# Transformers
{
    "video": "https://example.com/video.mp4",
    "fps": 2.0,
    "max_frames": 32
}

# vLLM (via reranker's document format)
{
    "type": "video_url",
    "video_url": {"url": "https://example.com/video.mp4"}
}
```

**Mixed-Modal Input:**
```python
# Transformers
{
    "text": "A golden retriever playing on the beach",
    "image": "reference.jpg",
    "instruction": "Find similar images"
}

# vLLM
{
    "prompt": "<|vision_start|><|image_pad|><|vision_end|>\nA golden retriever playing on the beach",
    "multi_modal_data": {"image": pil_image}
}
```

**Sources:** [README.md:164-178](), [README.md:203-223](), [README.md:241-256](), [README.md:274-299]()

---

## Interface Compatibility Matrix

Summary of feature availability across interfaces:

| Feature | Transformers Embedder | Transformers Reranker | vLLM Embedder | vLLM Reranker |
|---------|----------------------|----------------------|---------------|---------------|
| Text-only input | ✅ | ✅ | ✅ | ✅ |
| Image input | ✅ | ✅ | ✅ | ✅ |
| Video input | ✅ | ✅ | ❌ | ✅ |
| Mixed-modal input | ✅ | ✅ | ✅ | ✅ |
| Custom instructions | ✅ | ✅ | ⚠️ (manual) | ❌ |
| Per-input fps | ✅ | ✅ | ❌ | ❌ |
| Per-input max_frames | ✅ | ✅ | ❌ | ❌ |
| Flash Attention 2 | ✅ | ✅ | ⚠️ (auto) | ⚠️ (auto) |
| Batch processing | ✅ | ❌ (sequential) | ✅ | ✅ |
| Streaming output | ❌ | ❌ | ❌ | ❌ |

**Legend:**
- ✅ Fully supported
- ⚠️ Supported with limitations
- ❌ Not supported

**Sources:** [README.md:145-356]()

---

# Page: Transformers Interface

# Transformers Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



## Purpose and Scope

This document describes the native Transformers interface for Qwen3-VL-Embedding and Qwen3-VL-Reranker models. The Transformers interface provides a Python API using the `Qwen3VLEmbedder` and `Qwen3VLReranker` classes from the `src.models` module. This interface is designed for simplicity and ease of development, suitable for research prototyping and low-to-medium scale deployments.

For high-throughput production deployments, see [vLLM Interface](#4.2). For detailed parameter configurations, see [Advanced Configuration](#4.3). For input format specifications, see [Input Format Specifications](#4.4).

**Sources:** [README.md:145-257]()

---

## Overview

The Transformers interface exposes two primary wrapper classes that provide simplified access to the Qwen3-VL models:

| Class | File Location | Primary Method | Return Type | Purpose |
|-------|---------------|----------------|-------------|---------|
| `Qwen3VLEmbedder` | `src/models/qwen3_vl_embedding.py` | `process(inputs)` | `torch.Tensor` | Generate L2-normalized embeddings from multimodal inputs |
| `Qwen3VLReranker` | `src/models/qwen3_vl_reranker.py` | `process(inputs)` | `List[float]` | Compute relevance scores for query-document pairs |

Both classes wrap the base `Qwen3VLForConditionalGeneration` model and `Qwen3VLProcessor` from the Transformers library. They provide custom preprocessing via `process()` methods that handle multimodal input formatting, tokenization, and output extraction.

**Sources:** [README.md:157-222](), [examples/embedding.ipynb:86-100]()

---

## Class Architecture

The following diagram illustrates the relationship between the Transformers interface classes and their underlying components:

**Diagram: Transformers Interface Class Structure**

```mermaid
graph TB
    subgraph UserCode["User Code"]
        AppEmbedding["from src.models.qwen3_vl_embedding import Qwen3VLEmbedder"]
        AppReranker["from src.models.qwen3_vl_reranker import Qwen3VLReranker"]
    end
    
    subgraph WrapperClasses["Wrapper Classes"]
        Embedder["Qwen3VLEmbedder<br/>methods: __init__, process"]
        Reranker["Qwen3VLReranker<br/>methods: __init__, process"]
    end
    
    subgraph HuggingFace["Transformers Library Components"]
        BaseModel["Qwen3VLForConditionalGeneration<br/>base model forward pass"]
        Processor["Qwen3VLProcessor<br/>tokenization + vision encoding"]
    end
    
    subgraph InputDict["Input Dictionary Keys"]
        TextKey["text: str | List[str]"]
        ImageKey["image: str | Path | PIL.Image | List"]
        VideoKey["video: str | Path | List[PIL.Image] | List"]
        InstrKey["instruction: str"]
        FPSKey["fps: float"]
        MaxFramesKey["max_frames: int"]
    end
    
    subgraph OutputData["Output Data"]
        EmbedTensor["torch.Tensor<br/>shape: (batch, 2048 or 4096)<br/>L2 normalized"]
        ScoreList["List[float]<br/>yes token probabilities<br/>range: [0, 1]"]
    end
    
    AppEmbedding --> Embedder
    AppReranker --> Reranker
    
    Embedder -->|"loads via transformers.AutoModel"| BaseModel
    Embedder -->|"loads via transformers.AutoProcessor"| Processor
    Reranker -->|"loads via transformers.AutoModel"| BaseModel
    Reranker -->|"loads via transformers.AutoProcessor"| Processor
    
    Embedder -->|"process() returns"| EmbedTensor
    Reranker -->|"process() returns"| ScoreList
    
    InputDict -->|"passed to"| Embedder
    InputDict -->|"passed to"| Reranker
```

**Sources:** [README.md:157-169](), [README.md:197-222]()

---

## Initialization Pattern

Both `Qwen3VLEmbedder` and `Qwen3VLReranker` accept similar initialization parameters. The constructor loads the base model and processor from the Hugging Face Transformers library.

### Common Initialization Parameters

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `model_name_or_path` | `str` | Model checkpoint path or Hugging Face model ID | **Required** |
| `max_length` | `int` | Maximum sequence length for tokenization | `8192` |
| `min_pixels` | `int` | Minimum pixel count for image inputs | `4096` |
| `max_pixels` | `int` | Maximum pixel count per image (e.g., 1280×1440) | `1843200` |
| `total_pixels` | `int` | Maximum total pixels for video inputs (×2 in model) | `7864320` |
| `fps` | `float` | Default frame sampling rate for video files | `1.0` |
| `num_frames` | `int` | Default number of frames for frame sequence inputs | `64` |
| `max_frames` | `int` | Maximum frames to extract from video | `64` |
| `torch_dtype` | `torch.dtype` | Model weight precision | `torch.bfloat16` |
| `attn_implementation` | `str` | Attention backend (`"flash_attention_2"`, `"eager"`, `"sdpa"`) | `None` |

### Initialization Examples

**Basic initialization:**
```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

embedder = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B"
)
```

**Optimized initialization with Flash Attention 2:**
```python
import torch
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

embedder = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

The initialization process internally calls:
1. `Qwen3VLForConditionalGeneration.from_pretrained()` to load the base model
2. `AutoProcessor.from_pretrained()` to load the processor
3. Configures vision processing parameters (`min_pixels`, `max_pixels`, etc.)

**Sources:** [README.md:164-169](), [README.md:275-288](), [examples/embedding.ipynb:86-100]()

---

## Processing Workflow

The following diagram illustrates the end-to-end workflow for both embedding and reranking operations using the Transformers interface:

**Diagram: Processing Pipeline - Embedding vs Reranking**

```mermaid
graph TB
    subgraph EmbedInput["Qwen3VLEmbedder Input Format"]
        EmbedListInput["List[Dict] where Dict contains:<br/>- text: str | List[str]<br/>- image: str | PIL.Image | List<br/>- video: str | List[PIL.Image]<br/>- instruction: str"]
    end
    
    subgraph RerankInput["Qwen3VLReranker Input Format"]
        RerankDictInput["Dict containing:<br/>- query: Dict (multimodal object)<br/>- documents: List[Dict]<br/>- instruction: str<br/>- fps: float<br/>- max_frames: int"]
    end
    
    subgraph ProcessMethod["process() Method"]
        EmbedProcess["Qwen3VLEmbedder.process()"]
        RerankProcess["Qwen3VLReranker.process()"]
    end
    
    subgraph InternalOps["Internal Operations"]
        Processor["Qwen3VLProcessor<br/>- apply_chat_template()<br/>- tokenize text<br/>- encode images/videos<br/>returns: input_ids, attention_mask,<br/>pixel_values, image_grid_thw"]
        Model["Qwen3VLForConditionalGeneration.forward()<br/>returns: hidden_states"]
        Extract["Output Extraction<br/>Embedding: hidden_states[-1][:, -1, :]<br/>Reranker: logits for yes/no tokens"]
        Normalize["Normalization<br/>Embedding: F.normalize(embedding, dim=-1)<br/>Reranker: softmax to probabilities"]
    end
    
    subgraph Output["Output Data"]
        EmbedOutput["torch.Tensor<br/>shape: (batch_size, embed_dim)<br/>dtype: torch.float32<br/>L2 normalized"]
        RerankOutput["List[float]<br/>length: len(documents)<br/>range: [0.0, 1.0]"]
    end
    
    EmbedListInput --> EmbedProcess
    RerankDictInput --> RerankProcess
    
    EmbedProcess --> Processor
    RerankProcess --> Processor
    
    Processor --> Model
    Model --> Extract
    Extract --> Normalize
    
    Normalize -->|"embedding path"| EmbedOutput
    Normalize -->|"reranking path"| RerankOutput
```

**Sources:** [README.md:157-184](), [README.md:197-222]()

---

## Model Variants and Specifications

The Transformers interface supports four model checkpoints across two model families:

### Model Specifications Table

| Model | HuggingFace ID | Layers | Embedding Dimension | Context Length | LoRA Config | Architecture |
|-------|----------------|--------|---------------------|----------------|-------------|--------------|
| Qwen3-VL-Embedding-2B | `Qwen/Qwen3-VL-Embedding-2B` | 28 | 2048 | 32K | rank=32, alpha=32 | Dual-tower |
| Qwen3-VL-Embedding-8B | `Qwen/Qwen3-VL-Embedding-8B` | 36 | 4096 | 32K | rank=32, alpha=32 | Dual-tower |
| Qwen3-VL-Reranker-2B | `Qwen/Qwen3-VL-Reranker-2B` | 28 | N/A (classification) | 32K | rank=32, alpha=32 | Single-tower |
| Qwen3-VL-Reranker-8B | `Qwen/Qwen3-VL-Reranker-8B` | 36 | N/A (classification) | 32K | rank=32, alpha=32 | Single-tower |

### LoRA Target Modules

All models use LoRA adapters with the following configuration:
- **Target modules:** `q_proj`, `v_proj`, `k_proj`, `up_proj`, `down_proj`, `gate_proj`
- **Rank:** 32
- **Alpha:** 32

The LoRA adapters are merged into the base model weights during inference for optimal performance.

### Feature Support Matrix

| Feature | Qwen3VLEmbedder | Qwen3VLReranker |
|---------|-----------------|-----------------|
| Matryoshka Representation Learning | ✅ Yes | ❌ No |
| Quantization (int8/int4) | ✅ Yes | ❌ No |
| Instruction-aware | ✅ Yes | ✅ Yes |
| Flash Attention 2 | ✅ Yes | ✅ Yes |
| 30+ languages | ✅ Yes | ✅ Yes |

**Sources:** [README.md:61-75]()

---

## Input Format Overview

The Transformers interface uses Python dictionaries to represent multimodal inputs. The structure differs between the two model types:

### Embedding Model Input Format

`Qwen3VLEmbedder.process()` accepts a **list of dictionaries** (`List[Dict]`), where each dictionary is a multimodal object containing:

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `text` | `str \| List[str]` | No | Text content (single string or list) |
| `image` | `str \| Path \| PIL.Image \| List` | No | Image file path, URL, PIL object, or list of any combination |
| `video` | `str \| Path \| List[PIL.Image] \| List` | No | Video file path, URL, frame sequence, or list of any combination |
| `instruction` | `str` | No | Task description (default: "Represent the user's input") |
| `fps` | `float` | No | Frame sampling rate for video files (overrides model default) |
| `max_frames` | `int` | No | Maximum frames for video files (overrides model default) |

**Note:** At least one of `text`, `image`, or `video` must be provided in each dictionary.

### Reranking Model Input Format

`Qwen3VLReranker.process()` accepts a **single dictionary** (`Dict`) with the following structure:

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `query` | `Dict` | Yes | A multimodal object (same structure as embedding input) |
| `documents` | `List[Dict]` | Yes | List of multimodal objects to score |
| `instruction` | `str` | No | Task description (default: "Retrieve relevant items") |
| `fps` | `float` | No | Frame sampling rate for video files |
| `max_frames` | `int` | No | Maximum frames for video files |

For detailed input examples and edge cases, see [Input Format Specifications](#4.4).

**Sources:** [README.md:231-269]()

---

## Usage Comparison

The following table contrasts the usage patterns between `Qwen3VLEmbedder` and `Qwen3VLReranker`:

| Aspect | Qwen3VLEmbedder | Qwen3VLReranker |
|--------|-----------------|-----------------|
| **Import Statement** | `from src.models.qwen3_vl_embedding import Qwen3VLEmbedder` | `from src.models.qwen3_vl_reranker import Qwen3VLReranker` |
| **Primary Method** | `process(inputs: List[Dict]) -> torch.Tensor` | `process(inputs: Dict) -> List[float]` |
| **Input Type** | `List[Dict]` (batch of items) | `Dict` (query + documents) |
| **Input Keys** | `text`, `image`, `video`, `instruction`, `fps`, `max_frames` | `query`, `documents`, `instruction`, `fps`, `max_frames` |
| **Output Type** | `torch.Tensor` | `List[float]` |
| **Output Shape** | `(batch_size, 2048)` for 2B or `(batch_size, 4096)` for 8B | `(num_documents,)` |
| **Output Properties** | L2-normalized, dtype=float32 | Probabilities in range [0, 1] |
| **Typical Use Case** | Encode queries and documents for retrieval | Rerank top-k candidates from first-stage retrieval |
| **Next Processing Step** | Compute `embeddings @ embeddings.T` for similarity | Sort documents by scores in descending order |
| **Batch Processing** | Processes multiple items in parallel | Processes one query against multiple documents |

**Sources:** [README.md:157-184](), [README.md:197-222]()

---

## Model Loading from Multiple Sources

The `model_name_or_path` parameter in the constructor accepts three types of paths:

### Model Source Options

| Source | Format | Example | Use Case |
|--------|--------|---------|----------|
| **Hugging Face Hub** | `Qwen/Model-Name` | `Qwen/Qwen3-VL-Embedding-2B` | Automatic download on first use |
| **ModelScope** | `qwen/Model-Name` | `qwen/Qwen3-VL-Embedding-2B` | Alternative model hosting platform |
| **Local Path** | Absolute or relative path | `./models/Qwen3-VL-Embedding-2B` | Pre-downloaded or custom fine-tuned models |

### Download Commands

**From Hugging Face Hub:**
```bash
# Install huggingface-hub
uv pip install huggingface-hub

# Download model
huggingface-cli download Qwen/Qwen3-VL-Embedding-2B --local-dir ./models/Qwen3-VL-Embedding-2B
```

**From ModelScope:**
```bash
# Install modelscope
uv pip install modelscope

# Download model
modelscope download --model qwen/Qwen3-VL-Embedding-2B --local_dir ./models/Qwen3-VL-Embedding-2B
```

**Diagram: Model Loading Flow**

```mermaid
graph TB
    subgraph Sources["Model Repository Sources"]
        HF["Hugging Face Hub<br/>ID: Qwen/Qwen3-VL-Embedding-2B"]
        MS["ModelScope<br/>ID: qwen/Qwen3-VL-Embedding-2B"]
    end
    
    subgraph CLI["Download CLI Tools"]
        HFCLI["huggingface-cli download"]
        MSCLI["modelscope download"]
    end
    
    subgraph Local["Local Storage"]
        LocalDir["./models/Qwen3-VL-Embedding-2B/<br/>- config.json<br/>- model.safetensors<br/>- tokenizer files<br/>- processor_config.json"]
    end
    
    subgraph Loading["Model Initialization"]
        Init["Qwen3VLEmbedder(model_name_or_path)"]
        HFLoad["Qwen3VLForConditionalGeneration.from_pretrained()"]
        ProcLoad["AutoProcessor.from_pretrained()"]
    end
    
    HF -->|"HF token required<br/>for private models"| HFCLI
    MS --> MSCLI
    
    HFCLI -->|"downloads files"| LocalDir
    MSCLI -->|"downloads files"| LocalDir
    
    LocalDir --> Init
    HF -->|"direct load<br/>auto-download"| Init
    MS -->|"direct load<br/>auto-download"| Init
    
    Init --> HFLoad
    Init --> ProcLoad
```

### Cache Behavior

- **First load:** Models are downloaded to `~/.cache/huggingface/hub/` or `~/.cache/modelscope/hub/`
- **Subsequent loads:** Models are loaded from cache (no re-download)
- **Offline mode:** Set `HF_HUB_OFFLINE=1` environment variable to force local loading

**Sources:** [README.md:125-150]()

---

## Memory and Performance Optimization

The Transformers interface supports several optimization techniques to reduce memory usage and improve inference speed:

### Optimization Options

| Technique | Parameter | Effect | Requirements | Tradeoff |
|-----------|-----------|--------|--------------|----------|
| **Flash Attention 2** | `attn_implementation="flash_attention_2"` | 2-4× memory reduction<br/>~2× faster inference | GPU with compute capability ≥ 8.0<br/>(A100, RTX 30/40 series) | None (lossless) |
| **BFloat16 Precision** | `torch_dtype=torch.bfloat16` | 50% memory reduction vs float32 | GPU with BF16 support | Negligible accuracy loss |
| **Image Resolution** | `max_pixels=1843200` | Limits memory per image | None | May downsample large images |
| **Video Frame Limit** | `max_frames=64` | Limits memory per video | None | May skip frames |
| **FPS Sampling** | `fps=1.0` | Controls frame extraction rate | None | Lower FPS = fewer frames |

### Memory Usage Estimates

Approximate VRAM requirements for different configurations (batch_size=1):

| Model | Default (BF16) | + Flash Attention 2 | Images | Videos |
|-------|----------------|---------------------|--------|--------|
| 2B | ~5 GB | ~3 GB | +200 MB each | +800 MB per 16 frames |
| 8B | ~18 GB | ~12 GB | +200 MB each | +800 MB per 16 frames |

### Example: Optimized Configuration

```python
import torch
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

# Recommended production configuration
embedder = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16,              # Half precision
    attn_implementation="flash_attention_2",  # Memory-efficient attention
    max_pixels=1843200,                      # Equivalent to 1280×1440
    total_pixels=7864320,                    # Limit total video pixels
    max_frames=64,                           # Maximum frames per video
    fps=1.0                                  # Sample 1 frame per second
)
```

**Sources:** [README.md:275-288](), [README.md:164-169]()

---

## Next Steps

- For detailed embedding generation examples, see [Embedding Generation](#4.1.1)
- For detailed reranking examples, see [Reranking Documents](#4.1.2)
- For high-throughput serving, see [vLLM Interface](#4.2)
- For advanced parameter tuning, see [Advanced Configuration](#4.3)
- For complete input specifications, see [Input Format Specifications](#4.4)
- For practical examples, see [Examples and Recipes](#6)

**Sources:** [README.md:1-470]()

---

# Page: Embedding Generation

# Embedding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page documents how to generate embeddings using the `Qwen3VLEmbedder` class through the Transformers interface. For information about reranking documents using generated embeddings, see [Reranking Documents](#4.1.2). For high-performance inference using vLLM, see [vLLM Embedding Generation](#4.2.1).

## Purpose and Scope

The `Qwen3VLEmbedder` class provides a standardized interface for generating semantic embeddings from multimodal inputs including text, images, and videos. These embeddings map diverse input modalities into a unified semantic space where similarity can be computed via dot product or cosine similarity. This page covers:

- Initializing the `Qwen3VLEmbedder` model
- Formatting multimodal inputs for the `process()` method
- Configuration parameters for input processing
- Output format and normalization
- Batch processing strategies

## Embedding Generation Pipeline

The following diagram illustrates the complete flow from multimodal inputs to normalized embeddings:

**Embedding Generation Data Flow**

```mermaid
graph TB
    subgraph "Input Layer"
        TEXT["Text Input<br/>{'text': str}"]
        IMAGE["Image Input<br/>{'image': path/PIL/URL}"]
        VIDEO["Video Input<br/>{'video': path/frames}"]
        MIXED["Mixed Input<br/>{'text': str, 'image': path}"]
    end
    
    subgraph "Qwen3VLEmbedder"
        INIT["__init__()<br/>model_name_or_path<br/>max_length, fps, etc."]
        PROCESS["process(inputs)<br/>Main API method"]
        PROCESSOR["Qwen2VLProcessor<br/>Tokenization & Vision"]
        MODEL["Qwen3VLForConditionalGeneration<br/>LoRA adapters loaded"]
        POOL["Pooling Layer<br/>Extract [EOS] token hidden state"]
        NORM["Normalization<br/>L2 normalize if enabled"]
    end
    
    subgraph "Output"
        EMBED["torch.Tensor<br/>[Batch, Embedding_Dim]<br/>dtype=float32, normalized"]
    end
    
    TEXT --> PROCESS
    IMAGE --> PROCESS
    VIDEO --> PROCESS
    MIXED --> PROCESS
    
    INIT -.initializes.-> PROCESSOR
    INIT -.initializes.-> MODEL
    
    PROCESS --> PROCESSOR
    PROCESSOR --> MODEL
    MODEL --> POOL
    POOL --> NORM
    NORM --> EMBED
    
    style PROCESS fill:#e1f5ff,stroke:#333,stroke-width:3px
    style EMBED fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:156-185](), [examples/embedding.ipynb:86-100](), [src/models/qwen3_vl_embedding.py]() (inferred structure)

## Qwen3VLEmbedder Class

The `Qwen3VLEmbedder` class is the primary interface for generating embeddings. It wraps the `Qwen3VLForConditionalGeneration` base model with LoRA adapters trained specifically for embedding generation.

### Initialization

**Basic Initialization:**

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B"
)
```

**Advanced Initialization with Configuration:**

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    max_length=8192,
    min_pixels=4096,
    max_pixels=1843200,
    total_pixels=7864320,
    fps=1.0,
    max_frames=64,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

**Sources:** [README.md:164-169](), [README.md:275-288](), [examples/embedding.ipynb:86-100]()

### Configuration Parameters

The following table summarizes the initialization parameters for `Qwen3VLEmbedder`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | Required | Path to model directory or HuggingFace model identifier |
| `max_length` | int | 8192 | Maximum sequence length for tokenization |
| `min_pixels` | int | 4096 | Minimum resolution for input images (in pixels) |
| `max_pixels` | int | 1843200 | Maximum resolution for input images (≈1280×1440) |
| `total_pixels` | int | 7864320 | Maximum total pixels for video frames (multiplied by 2 internally) |
| `fps` | float | 1.0 | Default frame sampling rate for video files (frames per second) |
| `max_frames` | int | 64 | Maximum number of frames to extract from video input |
| `torch_dtype` | torch.dtype | None | Model precision (e.g., `torch.bfloat16`, `torch.float16`) |
| `attn_implementation` | str | None | Attention implementation (`"flash_attention_2"` for acceleration) |

**Note on Video Processing:** For a 16-frame video with `total_pixels=7864320`, each frame can have up to 983,040 pixels (≈1280×768 resolution) after the internal multiplication by 2.

**Sources:** [README.md:275-288]()

## The process() Method

The `process()` method is the main API for generating embeddings. It accepts a list of multimodal input dictionaries and returns normalized embeddings as a PyTorch tensor.

### Method Signature

```python
def process(
    inputs: List[Dict[str, Any]]
) -> torch.Tensor
```

**Parameters:**
- `inputs`: List of dictionaries, where each dictionary represents one multimodal input sample

**Returns:**
- `torch.Tensor` of shape `[Batch, Embedding_Dim]` where `Embedding_Dim` is 2048 for 2B models and 4096 for 8B models

**Sources:** [README.md:183](), [examples/embedding.ipynb:153]()

### Input Format Specification

Each input dictionary can contain the following keys:

**Multimodal Content Keys:**

| Key | Type | Description |
|-----|------|-------------|
| `text` | str or List[str] | Text input(s) |
| `image` | str/Path/PIL.Image/List | Image path, URL, PIL.Image instance, or list of these |
| `video` | str/Path/List[PIL.Image]/List | Video path, URL, frame sequence, or list of these |
| `instruction` | str | Optional task description (default: "Represent the user's input") |
| `fps` | float | Optional frame sampling rate for this specific video input |
| `max_frames` | int | Optional maximum frames for this specific video input |

**Examples:**

```python
# Text-only input
{"text": "A woman playing with her dog on a beach at sunset."}

# Text with instruction
{
    "text": "Query text here",
    "instruction": "Retrieve images or text relevant to the user's query."
}

# Image input
{"image": "path/to/image.jpg"}

# Image from URL
{"image": "https://example.com/image.jpg"}

# Multiple images
{"image": ["image1.jpg", "image2.jpg"]}

# Video input
{"video": "path/to/video.mp4", "fps": 2.0, "max_frames": 32}

# Mixed modality (text + image)
{
    "text": "Description text",
    "image": "image.jpg"
}
```

**Sources:** [README.md:171-181](), [README.md:233-269](), [examples/embedding.ipynb:171-181]()

## Multimodal Input Processing Flow

The following diagram shows how different input types are processed by the `Qwen3VLEmbedder`:

**Multimodal Processing Architecture**

```mermaid
graph TB
    subgraph "Input Types"
        T["Text String(s)"]
        I["Image Path/URL/PIL"]
        V["Video Path/Frames"]
        M["Mixed: Text + Image/Video"]
    end
    
    subgraph "Preprocessing"
        LOAD_IMG["Image Loading<br/>URL download or file read<br/>Convert to PIL.Image"]
        LOAD_VID["Video Frame Extraction<br/>cv2.VideoCapture<br/>Sample at fps rate<br/>Limit to max_frames"]
        INST_PREP["Instruction Formatting<br/>Prepend to text input"]
    end
    
    subgraph "Qwen2VLProcessor"
        TOK["Tokenization<br/>text → input_ids<br/>+ attention_mask"]
        VIS["Vision Processing<br/>image/video → pixel_values<br/>+ image_grid_thw"]
        MERGE["Merge Modalities<br/>Combine tokens and vision"]
    end
    
    subgraph "Model Forward Pass"
        EMB["Embedding Extraction<br/>model.forward()<br/>Get hidden_states"]
        EOS["EOS Token Selection<br/>Extract last token<br/>from final layer"]
        NORMALIZE["L2 Normalization<br/>Optional, enabled by default"]
    end
    
    T --> INST_PREP
    I --> LOAD_IMG
    V --> LOAD_VID
    M --> INST_PREP
    M --> LOAD_IMG
    
    INST_PREP --> TOK
    LOAD_IMG --> VIS
    LOAD_VID --> VIS
    TOK --> MERGE
    VIS --> MERGE
    
    MERGE --> EMB
    EMB --> EOS
    EOS --> NORMALIZE
    
    NORMALIZE --> OUT["Output Tensor<br/>[B, D]"]
    
    style MERGE fill:#e1f5ff,stroke:#333,stroke-width:2px
    style EOS fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:171-185](), [examples/embedding.ipynb:86-100](), [src/evaluation/mmeb_v2/eval_embedding.py:68-71]()

## Output Format

The `process()` method returns a normalized PyTorch tensor containing the semantic embeddings.

### Output Characteristics

- **Shape:** `[Batch_Size, Embedding_Dimension]`
- **Embedding Dimensions:**
  - Qwen3-VL-Embedding-2B: 2048 dimensions
  - Qwen3-VL-Embedding-8B: 4096 dimensions
- **Data Type:** `torch.float32` (CPU) or matches input device dtype
- **Normalization:** L2-normalized by default (unit vectors)
- **Device:** Matches the model's device (CPU or CUDA)

### Example Output

```python
embeddings = model.process([
    {"text": "Sample text"},
    {"image": "image.jpg"}
])

print(embeddings.shape)  # torch.Size([2, 2048])
print(embeddings.dtype)  # torch.float32
print(torch.norm(embeddings[0]))  # ~1.0 (normalized)
```

**Sources:** [README.md:183-184](), [examples/embedding.ipynb:153-155]()

## Batch Processing

The `Qwen3VLEmbedder` processes multiple inputs efficiently by batching them together. Larger batch sizes improve throughput but require more GPU memory.

### Encoding Helper Function

For large-scale corpus encoding, use batch processing to manage memory:

```python
def encode_corpus(inputs, batch_size=8):
    """Encode corpus in batches."""
    embeddings_list = []
    for i in range(0, len(inputs), batch_size):
        batch = inputs[i:i+batch_size]
        batch_emb = embedder.process(batch)
        embeddings_list.append(batch_emb)
    return torch.cat(embeddings_list, dim=0)

# Usage
corpus_inputs = [{"text": text} for text in corpus_texts]
corpus_embeddings = encode_corpus(corpus_inputs, batch_size=16)
```

**Sources:** [examples/embedding.ipynb:148-156]()

### Distributed Encoding

For evaluation at scale, the framework supports distributed data parallel (DDP) encoding:

```python
# In eval_embedding.py
@torch.no_grad()
def encode_embeddings(
    model: MMEBEmbeddingModel,
    loader: DataLoader,
    encode_side: str,
    full_dataset_len: int,
    description: str = "Encoding"
) -> tuple[np.ndarray, list]:
    # Distributed encoding with DDP
    local_embeds = []
    for batch_inputs, dataset_info in loader:
        with torch.autocast(enabled=True, dtype=torch.bfloat16, device_type="cuda"):
            reps = model.encode_input(batch_inputs)
        local_embeds.append(reps)
    
    # Gather from all processes
    if dist.is_initialized():
        gathered_embeds = [torch.zeros_like(local_embeds_tensor) for _ in range(world_size)]
        dist.all_gather(gathered_embeds, local_embeds_tensor)
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-106]()

## Similarity Computation

Once embeddings are generated, compute similarity using matrix multiplication:

```python
# Generate embeddings
query_embeddings = model.process(queries)      # [N_queries, D]
corpus_embeddings = model.process(documents)   # [N_docs, D]

# Compute similarity matrix
similarity_scores = query_embeddings @ corpus_embeddings.T  # [N_queries, N_docs]

# Retrieve top-k for each query
k = 10
top_k_scores, top_k_indices = torch.topk(similarity_scores, k, dim=1)
```

**Sources:** [examples/embedding.ipynb:134-146](), [README.md:183-184]()

## Common Use Cases

### Text Classification

Encode label names as corpus and classify by finding highest similarity:

```python
# Encode labels
labels = ["World", "Sports", "Business", "Sci/Tech"]
label_inputs = [{"text": label} for label in labels]
label_embeddings = model.process(label_inputs)

# Encode query
query_input = [{
    "text": "Stock market reaches new high",
    "instruction": "Classify the news article."
}]
query_embedding = model.process(query_input)

# Find most similar label
scores = query_embedding @ label_embeddings.T
predicted_idx = torch.argmax(scores[0])
print(f"Predicted: {labels[predicted_idx]}")
```

**Sources:** [examples/embedding.ipynb:217-308]()

### Image Classification

Similar to text classification but with image inputs:

```python
# Encode label names
labels = ['airplane', 'automobile', 'bird', 'cat', ...]
label_embeddings = model.process([{"text": label} for label in labels])

# Encode query image
query_input = [{
    "image": "image.jpg",
    "instruction": "Classify the object in this image."
}]
query_embedding = model.process(query_input)

# Classify
scores = query_embedding @ label_embeddings.T
predicted_label = labels[torch.argmax(scores[0])]
```

**Sources:** [examples/embedding.ipynb:693-812]()

### Retrieval Tasks

For document retrieval, encode corpus once and reuse for multiple queries:

```python
# One-time corpus encoding
corpus_inputs = [{"text": doc} for doc in corpus_documents]
corpus_embeddings = encode_corpus(corpus_inputs, batch_size=8)

# Per-query retrieval
for query_text in queries:
    query_input = [{
        "text": query_text,
        "instruction": "Retrieve relevant passages."
    }]
    query_embedding = model.process(query_input)
    
    # Rank documents
    scores = query_embedding @ corpus_embeddings.T
    ranked_indices = torch.argsort(scores[0], descending=True)
    top_k_docs = [corpus_documents[i] for i in ranked_indices[:10]]
```

**Sources:** [examples/embedding.ipynb:490-657]()

### Multimodal RAG Pipeline

Generate embeddings for mixed-modality retrieval:

```python
# Index PDF pages as images
document_inputs = [{"image": page_image} for page_image in pdf_pages]
document_embeddings = model.process(document_inputs)

# Query with text
query_input = [{"text": "How much did world temperature change?"}]
query_embedding = model.process(query_input)

# Retrieve relevant pages
similarity = query_embedding @ document_embeddings.T
top_pages = torch.argsort(similarity[0], descending=True)[:3]
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:242-319]()

## Memory and Performance Considerations

### Mixed Precision

Using `torch.bfloat16` reduces memory usage and accelerates inference:

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    torch_dtype=torch.bfloat16
)
```

### Flash Attention 2

Enable flash attention for faster attention computation:

```python
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

**Sources:** [README.md:167-169](), [README.md:286-287]()

### Batch Size Selection

Recommended batch sizes based on GPU memory:

| GPU Memory | 2B Model | 8B Model |
|------------|----------|----------|
| 16GB | 16-32 | 8-16 |
| 24GB | 32-64 | 16-32 |
| 40GB+ | 64-128 | 32-64 |

Adjust based on input complexity (text-only vs. images vs. videos).

**Sources:** [examples/embedding.ipynb:148-156](), [src/evaluation/mmeb_v2/eval_embedding.py:208-215]()

---

# Page: Reranking Documents

# Reranking Documents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page documents how to use the `Qwen3VLReranker.process()` method through the Transformers interface to rerank retrieved documents with precise relevance scores. For embedding-based retrieval, see [Embedding Generation](#4.1.1). For high-throughput reranking using vLLM, see [vLLM Reranking](#4.2.2). For the complete two-stage retrieval pipeline combining both approaches, see [Two-Stage Retrieval Implementation](#6.3).

## Overview

The `Qwen3VLReranker` class provides pointwise reranking of query-document pairs using Qwen3-VL's single-tower architecture. Unlike embedding models that encode queries and documents independently, the reranker processes them jointly to compute precise relevance scores through cross-attention mechanisms.

**Key characteristics:**
- **Input:** Query + list of candidate documents (any modality)
- **Output:** Relevance score for each document (0-1 probability)
- **Architecture:** Single-tower with joint processing
- **Scoring:** Based on `yes`/`no` token probabilities

Sources: [README.md:84-88](), [README.md:193-223]()

## Basic Usage Pattern

```mermaid
graph TB
    subgraph "Input Preparation"
        QUERY["Query<br/>{text/image/video}"]
        DOCS["List of Documents<br/>[{doc1}, {doc2}, ...]"]
        INST["Optional Instruction"]
    end
    
    subgraph "Qwen3VLReranker.process()"
        INPUT_DICT["Input Dictionary<br/>query, documents,<br/>instruction, fps, max_frames"]
        TOKENIZE["Qwen2TokenizerFast<br/>Tokenization + Padding"]
        VISION_PROC["Vision Processing<br/>Qwen3VLProcessor"]
        MODEL["Qwen3VLForSequenceClassification<br/>Single-tower cross-attention"]
        LOGITS["Classification Logits"]
        SOFTMAX["Softmax on yes/no tokens"]
    end
    
    OUTPUT["Relevance Scores<br/>List[float]<br/>Range: 0.0-1.0"]
    
    QUERY --> INPUT_DICT
    DOCS --> INPUT_DICT
    INST --> INPUT_DICT
    INPUT_DICT --> TOKENIZE
    INPUT_DICT --> VISION_PROC
    TOKENIZE --> MODEL
    VISION_PROC --> MODEL
    MODEL --> LOGITS
    LOGITS --> SOFTMAX
    SOFTMAX --> OUTPUT
    
    style INPUT_DICT fill:#e1f5ff
    style MODEL fill:#ffe1f5
    style OUTPUT fill:#e1ffe1
```

**Sources:** [README.md:196-223](), [examples/Qwen3VL_Multimodal_RAG.ipynb:382-412]()

## Initialization

The reranker is initialized similarly to the embedding model but uses a different base model architecture:

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"  # Optional, for acceleration
)
```

**Model variants:**
| Model | Layers | Context Length | Base Architecture |
|-------|--------|----------------|-------------------|
| Qwen3-VL-Reranker-2B | 28 | 32K | Qwen3VLForSequenceClassification |
| Qwen3-VL-Reranker-8B | 36 | 32K | Qwen3VLForSequenceClassification |

**Sources:** [README.md:199-206](), [README.md:67-68]()

## Input Format Specification

The `process()` method accepts a single dictionary with the following structure:

```mermaid
graph TB
    subgraph "Required Fields"
        QUERY["query:<br/>Multimodal Object<br/>{text/image/video}"]
        DOCS["documents:<br/>List[Multimodal Object]<br/>[{doc1}, {doc2}, ...]"]
    end
    
    subgraph "Optional Fields"
        INST["instruction: str<br/>Default: 'Represent the user's input'"]
        FPS["fps: float<br/>Video frame sampling rate<br/>Default: 1.0"]
        MAX["max_frames: int<br/>Maximum video frames<br/>Default: 64"]
    end
    
    INPUT["Input Dictionary<br/>for process()"]
    
    QUERY --> INPUT
    DOCS --> INPUT
    INST -.-> INPUT
    FPS -.-> INPUT
    MAX -.-> INPUT
```

### Multimodal Object Format

Each query and document is a dictionary supporting:

| Key | Type | Description |
|-----|------|-------------|
| `text` | `str` or `List[str]` | Text content |
| `image` | Path, URL, PIL.Image, or list | Image input(s) |
| `video` | Path, URL, frames, or list | Video input(s) |

### Complete Input Structure

```python
inputs = {
    "query": {
        "text": "A woman playing with her dog on a beach at sunset."
    },
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://example.com/beach_dog.jpeg"},
        {"text": "...", "image": "..."}  # Mixed modality
    ],
    "instruction": "Retrieve images or text relevant to the user's query.",
    "fps": 1.0,
    "max_frames": 64
}
```

**Sources:** [README.md:208-219](), [README.md:232-270]()

## Relevance Scoring Mechanism

The reranker uses a classification approach to score relevance:

```mermaid
graph LR
    subgraph "Per Document Pair"
        PAIR["Query + Document<br/>Joint Encoding"]
        FORWARD["model.forward()"]
        LOGITS["Classification Logits<br/>[batch_size, 2]"]
        YES_NO["Index 0: 'no' token<br/>Index 1: 'yes' token"]
    end
    
    subgraph "Score Computation"
        SOFTMAX["torch.nn.functional.softmax<br/>dim=-1"]
        YES_PROB["Probability of 'yes'<br/>Range: 0.0-1.0"]
    end
    
    PAIR --> FORWARD
    FORWARD --> LOGITS
    LOGITS --> YES_NO
    YES_NO --> SOFTMAX
    SOFTMAX --> YES_PROB
    
    style LOGITS fill:#ffe1e1
    style YES_PROB fill:#e1ffe1
```

**Key points:**
- Each query-document pair is processed independently
- The model outputs logits for binary classification (`yes`/`no`)
- Final score = `softmax(logits)[..., 1]` (probability of "yes")
- Higher scores indicate greater relevance

**Sources:** [README.md:84-88]()

## Example: Basic Reranking

From the README example:

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B"
)

inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {"text": "A woman playing with her dog on a beach at sunset."},
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust."},
        {"image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"},
        {"text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust.", 
         "image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"}
    ],
    "fps": 1.0, 
    "max_frames": 64
}

scores = model.process(inputs)
print(scores)
# Output: tensor([0.8234, 0.7891, 0.9123])  # Example scores
```

**Sources:** [README.md:196-223]()

## Example: Reranking in RAG Pipeline

This example from the multimodal RAG notebook demonstrates reranking top-k results from embedding-based retrieval:

```mermaid
graph TB
    subgraph "Stage 1: Initial Retrieval"
        EMB_SEARCH["Embedding Similarity Search<br/>Returns top-k candidates"]
        TOP_K["top_indices = [0, 4, 1]<br/>Initial ranking"]
    end
    
    subgraph "Stage 2: Reranking"
        BUILD_INPUT["Build Reranker Input<br/>query + top-k documents"]
        RERANK["reranker.process()"]
        SCORES["Reranker Scores<br/>[0.5188, 0.4743, 0.6626]"]
        REORDER["np.argmax(scores)<br/>Find best document"]
    end
    
    FINAL["best_page_idx = 2<br/>Final ranking"]
    
    EMB_SEARCH --> TOP_K
    TOP_K --> BUILD_INPUT
    BUILD_INPUT --> RERANK
    RERANK --> SCORES
    SCORES --> REORDER
    REORDER --> FINAL
    
    style EMB_SEARCH fill:#e1f5ff
    style RERANK fill:#ffe1f5
    style FINAL fill:#e1ffe1
```

**Code implementation:**

```python
# Step 1: Get top-k from embedding retrieval
top_indices, _ = retrieve_top_k(query_embeddings[0], document_embeddings, k=3)

# Step 2: Prepare reranker input
reranker_inputs = {
    "instruction": "Retrieve pages relevant to the user's query about climate change.",
    "query": {"text": "How much did the world temperature change so far?"},
    "documents": [{"image": f"temp_page_{idx}.png"} for idx in top_indices],
    "fps": 1.0
}

# Step 3: Rerank
reranker_scores = reranker.process(reranker_inputs)

# Step 4: Select best result
best_page_idx = top_indices[np.argmax(reranker_scores)]
```

**Output:**
```
Reranking results for: How much did the world temperature change so far?
  1. Page 1 (reranker score: 0.5188)
  2. Page 5 (reranker score: 0.4743)
  3. Page 2 (reranker score: 0.6626)

Best page after reranking: Page 2
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:382-458]()

## Performance Characteristics

Comparison with embedding-based retrieval:

| Aspect | Embedding Model | Reranker |
|--------|----------------|----------|
| **Speed** | Very fast (precomputed embeddings) | Slower (per-pair inference) |
| **Accuracy** | Good for initial retrieval | Higher precision |
| **Scalability** | Millions of documents | Hundreds of candidates |
| **Use Case** | First-stage recall | Second-stage ranking |

**Typical workflow:**
1. Use embedding model to retrieve top-100 candidates from large corpus
2. Use reranker to precisely rank top-100 down to top-10
3. Use results for downstream tasks (generation, display, etc.)

**Benchmark results on MMEB-v2 (Retrieval tasks):**

| Model | Size | Image Retrieval | Video Retrieval | VisDoc Retrieval |
|-------|------|-----------------|-----------------|------------------|
| Qwen3-VL-Embedding-2B | 2B | 74.8 | 53.6 | 79.2 |
| Qwen3-VL-Reranker-2B | 2B | 74.0 | 53.2 | 83.2 |
| Qwen3-VL-Reranker-8B | 8B | **78.2** | **61.0** | **85.8** |

**Sources:** [README.md:369-377]()

## Configuration Options

The reranker inherits configuration from the base Qwen3-VL model:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_length` | 8192 | Maximum sequence length |
| `min_pixels` | 4096 | Minimum pixels for images |
| `max_pixels` | 1843200 | Maximum pixels per image |
| `total_pixels` | 7864320 | Maximum total pixels for videos |
| `fps` | 1.0 | Video frame sampling rate |
| `max_frames` | 64 | Maximum frames per video |
| `torch_dtype` | - | Model precision (e.g., `torch.bfloat16`) |
| `attn_implementation` | - | Attention type (e.g., `flash_attention_2`) |

**Example with custom configuration:**

```python
model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-8B",
    max_length=8192,
    max_pixels=1843200,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

For video inputs, adjust `fps` and `max_frames` per-request:

```python
inputs = {
    "query": {"text": "Find videos about cooking"},
    "documents": [
        {"video": "recipe1.mp4"},
        {"video": "recipe2.mp4"}
    ],
    "fps": 2.0,        # Sample 2 frames per second
    "max_frames": 32   # Limit to 32 frames total
}
```

**Sources:** [README.md:275-289]()

## Error Handling

Common issues and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| Out of memory | Too many documents or large images | Reduce batch size, resize images |
| Slow inference | Large candidate set | Only rerank top-k from initial retrieval |
| Low scores | Query-document mismatch | Check modality alignment, adjust instruction |
| Tokenization warnings | Long text sequences | Use `max_length` parameter |

**Memory optimization example:**

```python
# Process documents in smaller batches
def rerank_in_batches(query, documents, batch_size=10):
    all_scores = []
    for i in range(0, len(documents), batch_size):
        batch_docs = documents[i:i+batch_size]
        batch_inputs = {
            "query": query,
            "documents": batch_docs
        }
        batch_scores = model.process(batch_inputs)
        all_scores.extend(batch_scores.tolist())
    return all_scores
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:383-412]()

---

# Page: vLLM Interface

# vLLM Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



This page documents the vLLM serving interface for Qwen3-VL-Embedding and Qwen3-VL-Reranker models. The vLLM interface is designed for high-throughput production deployments where serving efficiency and batch processing capabilities are critical.

For the standard development interface using Hugging Face Transformers, see [Transformers Interface](#4.1). For general usage guidance across both interfaces, see [Usage Guide](#4).

---

## Overview

The vLLM interface provides a production-optimized serving layer for both embedding generation and document reranking. It uses the `vllm.LLM` class with specialized pooling runners to achieve higher throughput compared to the Transformers interface, making it suitable for large-scale retrieval systems.

**Key characteristics:**
- **High throughput**: Optimized batch processing and memory management
- **Specialized methods**: Separate `.embed()` and `.score()` methods for embedding and reranking
- **Different input format**: Uses prompt-based inputs with explicit vision tokens
- **Production focus**: Designed for serving at scale rather than development/experimentation

**Requirements:**
- vLLM version >= 0.14.0

Sources: [README.md:180-299]()

---

## Architecture and Integration

The vLLM interface integrates with Qwen3-VL models through the pooling runner mechanism, which allows the models to be used for embedding generation and reranking tasks rather than standard text generation.

```mermaid
graph TB
    subgraph UserCode["User Code"]
        Import["from vllm import LLM"]
        Init["LLM(model=..., runner='pooling')"]
        EmbedCall[".embed(inputs)"]
        ScoreCall[".score(query, documents)"]
    end
    
    subgraph vLLMCore["vLLM Core Engine"]
        PoolingRunner["Pooling Runner"]
        BatchEngine["Batch Processing Engine"]
        MemoryMgmt["Memory Management"]
    end
    
    subgraph ModelLayer["Model Layer"]
        Qwen3VLEmbed["Qwen3-VL-Embedding<br/>Extract [EOS] token"]
        Qwen3VLRerank["Qwen3VLForSequenceClassification<br/>Predict yes/no tokens"]
    end
    
    subgraph Output["Output Processing"]
        EmbedOutput["EmbeddingRequestOutput<br/>.outputs.embedding"]
        ScoreOutput["EmbeddingRequestOutput<br/>.outputs.score"]
    end
    
    Import --> Init
    Init --> PoolingRunner
    EmbedCall --> PoolingRunner
    ScoreCall --> PoolingRunner
    
    PoolingRunner --> BatchEngine
    BatchEngine --> MemoryMgmt
    
    MemoryMgmt --> Qwen3VLEmbed
    MemoryMgmt --> Qwen3VLRerank
    
    Qwen3VLEmbed --> EmbedOutput
    Qwen3VLRerank --> ScoreOutput
    
    style UserCode fill:#e3f2fd
    style vLLMCore fill:#fff3e0
    style ModelLayer fill:#c8e6c9
    style Output fill:#f3e5f5
```

**Architecture components:**

| Component | Purpose | Key Characteristic |
|-----------|---------|-------------------|
| `vllm.LLM` | Main interface class | Initialized with `runner="pooling"` parameter |
| Pooling Runner | Specialized execution mode | Extracts embeddings/scores instead of generating text |
| Batch Engine | Request batching | Optimizes throughput through intelligent batching |
| Memory Management | GPU memory optimization | Efficient memory allocation for large batches |

Sources: [README.md:180-224](), [README.md:259-299]()

---

## Embedding Generation with vLLM

The vLLM embedding interface uses the `.embed()` method on an `LLM` instance initialized with the `runner="pooling"` parameter.

### Initialization

```mermaid
graph LR
    ModelPath["Model Path<br/>'Qwen/Qwen3-VL-Embedding-2B'<br/>or local path"]
    RunnerParam["runner='pooling'<br/>Required parameter"]
    LLMInstance["LLM Instance<br/>Ready for .embed()"]
    
    ModelPath --> LLMInstance
    RunnerParam --> LLMInstance
    
    style ModelPath fill:#e1f5ff
    style RunnerParam fill:#fff3e0
    style LLMInstance fill:#c8e6c9
```

**Initialization code pattern:**

```python
from vllm import LLM

model = LLM(
    model="Qwen/Qwen3-VL-Embedding-2B",  # or "./models/Qwen3-VL-Embedding-2B"
    runner="pooling"                      # Required for embedding generation
)
```

Sources: [README.md:199]()

### Input Format Requirements

The vLLM interface requires a different input format compared to the Transformers interface. Each input is a dictionary with specific structure:

```mermaid
graph TB
    subgraph TextOnly["Text-Only Input"]
        T1["{'prompt': 'text content'}"]
    end
    
    subgraph ImageOnly["Image-Only Input"]
        I1["{'prompt': image_placeholder}"]
        I2["{'multi_modal_data': {'image': PIL.Image}}"]
        I1 -.-> I2
    end
    
    subgraph Mixed["Mixed-Modal Input"]
        M1["{'prompt': image_placeholder + '\\n' + text}"]
        M2["{'multi_modal_data': {'image': PIL.Image}}"]
        M1 -.-> M2
    end
    
    subgraph PlaceholderDef["Vision Token Placeholder"]
        P["image_placeholder = '<|vision_start|><|image_pad|><|vision_end|>'"]
    end
    
    PlaceholderDef -.-> ImageOnly
    PlaceholderDef -.-> Mixed
    
    style TextOnly fill:#e3f2fd
    style ImageOnly fill:#fff3e0
    style Mixed fill:#c8e6c9
    style PlaceholderDef fill:#ffebee
```

**Key differences from Transformers interface:**

| Aspect | Transformers Interface | vLLM Interface |
|--------|----------------------|----------------|
| Input key | `text`, `image`, `video` | `prompt` |
| Vision tokens | Automatic | Manual insertion required |
| Multi-modal data | Included in main dict | Separate `multi_modal_data` key |
| Image format | Path/URL/PIL | PIL.Image only in `multi_modal_data` |

**Vision token placeholder:**
The placeholder string `<|vision_start|><|image_pad|><|vision_end|>` must be inserted at the location where visual content appears in the prompt.

Sources: [README.md:202-218]()

### Complete Embedding Example

The following example demonstrates all input types (text-only, image-only, and mixed-modal):

```python
from io import BytesIO
import requests
import torch
from PIL import Image
from vllm import LLM

def get_image_from_url(url) -> Image.Image:
    response = requests.get(url)
    img = Image.open(BytesIO(response.content)).convert("RGB")
    return img

# Initialize model
model = LLM(model="Qwen/Qwen3-VL-Embedding-2B", runner="pooling")

# Prepare image
image = get_image_from_url("https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg")
image_placeholder = "<|vision_start|><|image_pad|><|vision_end|>"

# Prepare inputs with different modalities
inputs = [
    # Text-only query
    {
        "prompt": "A woman playing with her dog on a beach at sunset.",
    },
    # Text-only document
    {
        "prompt": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset."
    },
    # Image-only document
    {
        "prompt": image_placeholder,
        "multi_modal_data": {"image": image},
    },
    # Mixed-modal document (image + text)
    {
        "prompt": f"{image_placeholder}\nA woman shares a joyful moment with her golden retriever.",
        "multi_modal_data": {"image": image},
    },
]

# Generate embeddings
outputs = model.embed(inputs)
embeddings = torch.tensor([o.outputs.embedding for o in outputs])

# Calculate similarity scores
scores = embeddings[:2] @ embeddings[2:].T
print(scores.tolist())
```

**Output structure:**
Each output is an `EmbeddingRequestOutput` object with an `.outputs.embedding` attribute containing the embedding vector.

Sources: [README.md:182-224]()

### Embedding Dimensions

The embedding dimensions match the model variant:

| Model Variant | Embedding Dimension |
|--------------|-------------------|
| Qwen3-VL-Embedding-2B | 2048 |
| Qwen3-VL-Embedding-8B | 4096 |

Sources: [README.md:63-68]()

---

## Reranking with vLLM

The vLLM reranking interface uses the `.score()` method with specialized configuration through the `hf_overrides` parameter.

### Initialization with hf_overrides

The reranker requires specific Hugging Face configuration overrides to enable proper sequence classification:

```mermaid
graph TB
    subgraph InitParams["Initialization Parameters"]
        ModelPath["model='Qwen/Qwen3-VL-Reranker-2B'"]
        Runner["runner='pooling'"]
        HFOver["hf_overrides = {...}"]
    end
    
    subgraph HFOverridesConfig["hf_overrides Configuration"]
        Arch["'architectures':<br/>['Qwen3VLForSequenceClassification']"]
        Classifier["'classifier_from_token':<br/>['no', 'yes']"]
        IsQwen["'is_original_qwen3_reranker':<br/>True"]
    end
    
    subgraph LLMInstance["LLM Instance"]
        ScoreMethod["Ready for .score() calls"]
    end
    
    ModelPath --> LLMInstance
    Runner --> LLMInstance
    HFOver --> HFOverridesConfig
    HFOverridesConfig --> LLMInstance
    
    style InitParams fill:#e3f2fd
    style HFOverridesConfig fill:#fff3e0
    style LLMInstance fill:#c8e6c9
```

**Required initialization code:**

```python
from vllm import LLM

model = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True,
    },
)
```

**hf_overrides parameters explained:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `architectures` | `["Qwen3VLForSequenceClassification"]` | Specifies the model class for sequence classification |
| `classifier_from_token` | `["no", "yes"]` | Defines the tokens used for binary relevance prediction |
| `is_original_qwen3_reranker` | `True` | Flag to enable Qwen3-specific reranker behavior |

Sources: [README.md:264-272]()

### Score Method Usage

The `.score()` method takes two arguments: a query string and a documents dictionary with OpenAI-style content format.

```mermaid
graph LR
    subgraph Inputs["Method Inputs"]
        Query["query: str<br/>(text only)"]
        Docs["documents: dict<br/>{'content': [...]}"]
    end
    
    subgraph ContentTypes["Document Content Types"]
        TextType["{'type': 'text',<br/>'text': '...'}"]
        ImageType["{'type': 'image_url',<br/>'image_url': {'url': '...'}}"]
        VideoType["{'type': 'video_url',<br/>'video_url': {'url': '...'}}"]
    end
    
    subgraph Output["Output"]
        Scores["List[EmbeddingRequestOutput]<br/>.outputs.score"]
    end
    
    Query --> Scores
    Docs --> ContentTypes
    ContentTypes --> Scores
    
    style Inputs fill:#e3f2fd
    style ContentTypes fill:#fff3e0
    style Output fill:#c8e6c9
```

**Document content format:**

The `documents` dictionary must have a `"content"` key containing a list of content items. Each item is a dictionary with a `"type"` field:

- **Text content:** `{"type": "text", "text": "content string"}`
- **Image content:** `{"type": "image_url", "image_url": {"url": "path or URL"}}`
- **Video content:** `{"type": "video_url", "video_url": {"url": "path or URL"}}`

Sources: [README.md:274-298]()

### Complete Reranking Example

```python
from vllm import LLM

# Initialize model with required hf_overrides
model = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True,
    },
)

# Define query (text only)
query = "A woman playing with her dog on a beach at sunset."

# Define documents with mixed content types
documents = {
    "content": [
        {
            "type": "text",
            "text": "A woman shares a joyful moment with her golden retriever on a sun-drenched beach at sunset, as the dog offers its paw in a heartwarming display of companionship and trust."
        },
        {
            "type": "image_url",
            "image_url": {
                "url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"
            },
        },
        {
            "type": "video_url",
            "video_url": {
                "url": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-Omni/demo/draw.mp4"
            },
        },
    ]
}

# Generate relevance scores
outputs = model.score(query, documents)
print("Relevance scores:", [output.outputs.score for output in outputs])
```

**Output structure:**
Each output is an `EmbeddingRequestOutput` object with an `.outputs.score` attribute containing the relevance score for the corresponding document.

Sources: [README.md:260-299]()

---

## Input Format Comparison: vLLM vs Transformers

Understanding the input format differences between vLLM and Transformers interfaces is critical for correct usage.

```mermaid
graph TB
    subgraph TransformersFormat["Transformers Input Format"]
        TF1["Single dict with 'text', 'image', 'video' keys"]
        TF2["Automatic vision token insertion"]
        TF3["Supports URL/path/PIL for images"]
    end
    
    subgraph vLLMFormat["vLLM Input Format"]
        VF1["Dict with 'prompt' key"]
        VF2["Manual vision token insertion required"]
        VF3["PIL.Image in 'multi_modal_data'"]
        VF4["Reranker uses OpenAI-style content format"]
    end
    
    subgraph ConversionLogic["Key Differences"]
        C1["Vision tokens: Auto vs Manual"]
        C2["Image handling: Integrated vs Separated"]
        C3["Reranker format: Simple dict vs Content array"]
    end
    
    TransformersFormat -.-> ConversionLogic
    vLLMFormat -.-> ConversionLogic
    
    style TransformersFormat fill:#e3f2fd
    style vLLMFormat fill:#fff3e0
    style ConversionLogic fill:#ffebee
```

### Side-by-Side Comparison Table

| Feature | Transformers Interface | vLLM Interface |
|---------|----------------------|----------------|
| **Embedding - Text Input** | `{"text": "content"}` | `{"prompt": "content"}` |
| **Embedding - Image Input** | `{"image": path_or_url_or_pil}` | `{"prompt": "<\|vision_start\|><\|image_pad\|><\|vision_end\|>", "multi_modal_data": {"image": pil_image}}` |
| **Embedding - Mixed Input** | `{"text": "content", "image": path}` | `{"prompt": "<\|vision_start\|><\|image_pad\|><\|vision_end\|>\ncontent", "multi_modal_data": {"image": pil_image}}` |
| **Reranker - Documents** | `[{"text": "..."}, {"image": "..."}]` | `{"content": [{"type": "text", "text": "..."}, {"type": "image_url", "image_url": {"url": "..."}}]}` |
| **Vision Token Handling** | Automatic | Manual insertion required |
| **Image Format** | Path/URL/PIL.Image | PIL.Image only (in multi_modal_data) |
| **Video Support** | `{"video": path_or_url}` | `{"prompt": video_placeholder, "multi_modal_data": {"video": ...}}` |

Sources: [README.md:154-178](), [README.md:182-224](), [README.md:260-299]()

---

## Configuration and Advanced Parameters

While the vLLM interface primarily uses model-level configuration, certain parameters can be controlled during initialization.

### Model Initialization Parameters

```mermaid
graph TB
    subgraph CoreParams["Core Parameters"]
        Model["model: str<br/>Model path or HF identifier"]
        Runner["runner: str<br/>'pooling' (required)"]
    end
    
    subgraph EmbedParams["Embedding-Specific"]
        None1["No additional required params"]
    end
    
    subgraph RerankParams["Reranker-Specific"]
        HFOverrides["hf_overrides: dict<br/>Architecture configuration"]
    end
    
    subgraph Optional["Optional Parameters"]
        TorchDtype["torch_dtype"]
        TensorParallel["tensor_parallel_size"]
        GPU["gpu_memory_utilization"]
    end
    
    CoreParams --> EmbedParams
    CoreParams --> RerankParams
    RerankParams --> HFOverrides
    
    style CoreParams fill:#e3f2fd
    style EmbedParams fill:#c8e6c9
    style RerankParams fill:#fff3e0
    style Optional fill:#f3e5f5
```

**Parameter reference:**

| Parameter | Type | Embedding | Reranker | Description |
|-----------|------|-----------|----------|-------------|
| `model` | str | Required | Required | Model path or Hugging Face identifier |
| `runner` | str | Required | Required | Must be `"pooling"` for both embedding and reranking |
| `hf_overrides` | dict | Not used | Required | Configuration overrides for reranker architecture |
| `torch_dtype` | torch.dtype | Optional | Optional | Data type for model weights (e.g., `torch.bfloat16`) |
| `tensor_parallel_size` | int | Optional | Optional | Number of GPUs for tensor parallelism |
| `gpu_memory_utilization` | float | Optional | Optional | Fraction of GPU memory to use (0.0-1.0) |

### Video Processing Parameters

Video processing parameters are controlled through model initialization in the Transformers interface, but in vLLM, these are determined by the model's default configuration. For custom video processing, use the Transformers interface (see [Transformers Interface](#4.1)).

Sources: [README.md:199](), [README.md:264-272]()

---

## Performance Considerations

The vLLM interface is optimized for production deployments where throughput is critical. Understanding when to use vLLM versus Transformers helps optimize your deployment strategy.

```mermaid
graph TB
    subgraph DecisionFactors["Decision Factors"]
        Scale["Deployment Scale"]
        Throughput["Throughput Requirements"]
        BatchSize["Typical Batch Size"]
        Development["Development Phase"]
    end
    
    subgraph UseTransformers["Use Transformers If:"]
        T1["Prototyping/Development"]
        T2["Small batch sizes < 10"]
        T3["Need custom video params"]
        T4["Frequent model switching"]
    end
    
    subgraph UseVLLM["Use vLLM If:"]
        V1["Production serving"]
        V2["Large batch sizes > 100"]
        V3["High throughput required"]
        V4["GPU memory constrained"]
    end
    
    DecisionFactors --> UseTransformers
    DecisionFactors --> UseVLLM
    
    style DecisionFactors fill:#ffebee
    style UseTransformers fill:#e3f2fd
    style UseVLLM fill:#c8e6c9
```

### When to Use vLLM

**Advantages of vLLM interface:**
- **Higher throughput**: Optimized batch processing for large-scale serving
- **Memory efficiency**: Better GPU memory management for concurrent requests
- **Production stability**: Robust serving infrastructure for long-running deployments
- **Multi-GPU support**: Built-in tensor parallelism for large models

**Best use cases:**
1. Production retrieval APIs serving many concurrent users
2. Large-scale document reranking (thousands of documents)
3. Batch processing of embedding generation jobs
4. Deployments where GPU memory is constrained

### When to Use Transformers

**Advantages of Transformers interface:**
- **Simpler input format**: More intuitive dictionary-based inputs
- **Automatic vision tokens**: No need to manually insert placeholders
- **Flexible media handling**: Supports paths, URLs, and PIL objects directly
- **Custom video parameters**: Fine-grained control over fps, max_frames, etc.

**Best use cases:**
1. Development and prototyping
2. Small-scale deployments or single-user scenarios
3. Research experiments requiring custom configurations
4. Integration with existing Transformers-based pipelines

### Performance Metrics Comparison

| Metric | Transformers | vLLM | Notes |
|--------|-------------|------|-------|
| **Cold start time** | Faster | Slower | vLLM has additional initialization overhead |
| **Batch throughput** | Baseline | 2-5x faster | Depends on batch size and GPU |
| **Memory efficiency** | Baseline | 1.5-2x better | vLLM's memory management |
| **Latency (single request)** | Lower | Higher | vLLM optimized for batches, not single requests |
| **GPU utilization** | 60-70% | 85-95% | vLLM maximizes GPU usage |

**Note:** Actual performance varies based on hardware, model size, batch size, and input characteristics. Benchmark your specific use case to determine optimal interface.

Sources: [README.md:180-299]()

---

## Migration Guide: Transformers to vLLM

For users migrating from the Transformers interface to vLLM, here's a practical conversion guide:

### Embedding Migration

**Transformers code:**
```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B"
)

inputs = [
    {"text": "query text"},
    {"image": "path/to/image.jpg"},
    {"text": "text with image", "image": "path/to/image.jpg"}
]

embeddings = model.process(inputs)
```

**vLLM equivalent:**
```python
from vllm import LLM
from PIL import Image

model = LLM(
    model="./models/Qwen3-VL-Embedding-2B",
    runner="pooling"
)

image = Image.open("path/to/image.jpg")
image_placeholder = "<|vision_start|><|image_pad|><|vision_end|>"

inputs = [
    {"prompt": "query text"},
    {"prompt": image_placeholder, "multi_modal_data": {"image": image}},
    {"prompt": f"{image_placeholder}\ntext with image", "multi_modal_data": {"image": image}}
]

outputs = model.embed(inputs)
embeddings = torch.tensor([o.outputs.embedding for o in outputs])
```

### Reranking Migration

**Transformers code:**
```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B"
)

inputs = {
    "query": {"text": "query text"},
    "documents": [
        {"text": "document 1"},
        {"image": "path/to/image.jpg"}
    ]
}

scores = model.process(inputs)
```

**vLLM equivalent:**
```python
from vllm import LLM

model = LLM(
    model="./models/Qwen3-VL-Reranker-2B",
    runner="pooling",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True,
    }
)

query = "query text"
documents = {
    "content": [
        {"type": "text", "text": "document 1"},
        {"type": "image_url", "image_url": {"url": "path/to/image.jpg"}}
    ]
}

outputs = model.score(query, documents)
scores = [output.outputs.score for output in outputs]
```

Sources: [README.md:154-178](), [README.md:230-256](), [README.md:182-224](), [README.md:260-299]()

---

# Page: vLLM Embedding Generation

# vLLM Embedding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



This page documents how to use vLLM for high-throughput embedding generation with Qwen3-VL-Embedding models. vLLM provides accelerated inference through optimizations including CUDA graph capture, chunked prefill, Flash Attention integration, and efficient batching. This interface is recommended for production deployments requiring high throughput.

For basic embedding generation using the Transformers library, see [Embedding Generation](#4.1.1). For vLLM-accelerated reranking, see [vLLM Reranking](#4.2.2).

## vLLM Embedding Pipeline Overview

The vLLM embedding pipeline consists of three main stages: input conversion to conversation format, vLLM-specific input preparation, and batch embedding generation.

```mermaid
graph TB
    subgraph "Input Layer"
        RAW["Raw Input Dictionaries<br/>{text, image, video, instruction}"]
    end
    
    subgraph "Conversion Layer"
        CONV["format_input_to_conversation()<br/>Converts to message format"]
        PREP["prepare_vllm_inputs()<br/>Creates prompt and multi_modal_data"]
        TOKENIZER["llm.llm_engine.tokenizer<br/>apply_chat_template()"]
        IMG_PROC["Image Processing<br/>fetch_image() / Image.open()"]
    end
    
    subgraph "vLLM Engine"
        LLM["LLM Instance<br/>runner='pooling'<br/>dtype='bfloat16'"]
        EMBED["llm.embed(vllm_inputs)<br/>Batch Processing"]
        ENGINE["EngineCore<br/>CUDA Graph + Chunked Prefill"]
    end
    
    subgraph "Output Layer"
        OUTPUT["EmbeddingRequestOutput<br/>outputs.embedding"]
        VECTORS["Embedding Vectors<br/>np.array shape (N, 2048)"]
    end
    
    RAW --> CONV
    CONV --> TOKENIZER
    CONV --> IMG_PROC
    TOKENIZER --> PREP
    IMG_PROC --> PREP
    PREP --> |"Dict[prompt, multi_modal_data]"| EMBED
    EMBED --> ENGINE
    LLM --> ENGINE
    ENGINE --> OUTPUT
    OUTPUT --> VECTORS
```

**Sources:** [examples/embedding_vllm.ipynb:1-970]()

## Initialization and Configuration

### Creating the LLM Instance

Initialize the vLLM `LLM` class with `runner="pooling"` to enable embedding mode. The engine automatically resolves this to pooling configuration and sets up the model for embedding extraction.

```mermaid
graph LR
    subgraph "Initialization Parameters"
        MODEL["model<br/>Qwen/Qwen3-VL-Embedding-2B/8B"]
        RUNNER["runner='pooling'<br/>Enables embedding mode"]
        DTYPE["dtype='bfloat16'<br/>Mixed precision"]
        TRUST["trust_remote_code=True<br/>Required for custom model"]
    end
    
    subgraph "Engine Setup"
        RESOLVE["Model Resolution<br/>Qwen3VLForConditionalGeneration"]
        POOLER["PoolerConfig<br/>seq_pooling_type='LAST'"]
        CUDA["CUDA Graph Mode<br/>cudagraph_mode=PIECEWISE"]
        CACHE["KV Cache Allocation<br/>~610k tokens"]
    end
    
    subgraph "Capabilities"
        TASKS["Supported Tasks<br/>['embed', 'token_embed']"]
    end
    
    MODEL --> RESOLVE
    RUNNER --> POOLER
    DTYPE --> RESOLVE
    TRUST --> RESOLVE
    RESOLVE --> CUDA
    POOLER --> CACHE
    CUDA --> TASKS
```

The initialization process performs several steps:
1. Resolves model architecture to `Qwen3VLForConditionalGeneration` [examples/embedding_vllm.ipynb:176]()
2. Sets maximum model length to 262,144 tokens [examples/embedding_vllm.ipynb:183]()
3. Enables chunked prefill with `max_num_batched_tokens=16384` [examples/embedding_vllm.ipynb:197]()
4. Configures asynchronous scheduling for better throughput [examples/embedding_vllm.ipynb:204]()
5. Overrides CUDA graph mode to `PIECEWISE` for pooling models [examples/embedding_vllm.ipynb:218]()
6. Allocates KV cache based on available GPU memory [examples/embedding_vllm.ipynb:492]()

### Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model` | Required | Model name or path (e.g., "Qwen/Qwen3-VL-Embedding-2B") |
| `runner` | Required | Must be "pooling" for embedding generation |
| `dtype` | "auto" | Data type: "bfloat16", "float16", or "auto" |
| `trust_remote_code` | False | Set to True for Qwen3-VL models |
| `enable_prefix_caching` | True | Enables KV cache reuse for repeated prefixes |
| `enable_chunked_prefill` | True | Processes long sequences in chunks |
| `max_num_batched_tokens` | 16384 | Maximum tokens per batch for chunked prefill |

**Sources:** [examples/embedding_vllm.ipynb:769-774]()

## Input Preparation

### Input Dictionary Format

Raw inputs are provided as dictionaries with the following structure:

```python
{
    "text": str,           # Text content (optional)
    "image": str | Image, # Image URL, file path, or PIL.Image (optional)
    "video": str,         # Video URL or file path (optional)
    "instruction": str    # Task instruction (optional, defaults to "Represent the user's input.")
}
```

For complete input format specifications, see [Input Format Specifications](#4.4).

### Conversion Pipeline

The conversion from raw inputs to vLLM-compatible format involves two functions defined in the notebook:

```mermaid
graph TB
    subgraph "format_input_to_conversation()"
        DICT["Input Dictionary"]
        INST["Extract instruction<br/>default: 'Represent the user's input.'"]
        CONTENT["Build content list"]
        IMG_CONTENT["Add image content<br/>type: 'image'"]
        TXT_CONTENT["Add text content<br/>type: 'text'"]
        CONV["Build conversation<br/>[system, user] messages"]
    end
    
    subgraph "prepare_vllm_inputs()"
        CONV_OUT["Conversation format"]
        TEMPLATE["apply_chat_template()<br/>tokenize=False"]
        PROMPT["prompt_text<br/>Tokenizable string"]
        MODAL["Process multi_modal_data"]
        FETCH["fetch_image() for URLs"]
        OPEN["Image.open() for paths"]
        MODAL_DATA["multi_modal_data<br/>{image: PIL.Image}"]
        RESULT["Return dict<br/>{prompt, multi_modal_data}"]
    end
    
    DICT --> INST
    DICT --> CONTENT
    INST --> CONV
    CONTENT --> IMG_CONTENT
    CONTENT --> TXT_CONTENT
    IMG_CONTENT --> CONV
    TXT_CONTENT --> CONV
    CONV --> CONV_OUT
    
    CONV_OUT --> TEMPLATE
    CONV_OUT --> MODAL
    TEMPLATE --> PROMPT
    MODAL --> FETCH
    MODAL --> OPEN
    FETCH --> MODAL_DATA
    OPEN --> MODAL_DATA
    PROMPT --> RESULT
    MODAL_DATA --> RESULT
```

**Function: `format_input_to_conversation()`** [examples/embedding_vllm.ipynb:46-84]()

Converts a raw input dictionary to the conversation message format expected by the tokenizer. The function:
1. Extracts the `instruction` field or uses a default
2. Builds a content list with image and text entries
3. Creates a two-message conversation with system and user roles

**Function: `prepare_vllm_inputs()`** [examples/embedding_vllm.ipynb:86-122]()

Prepares the vLLM-specific input format by:
1. Calling `format_input_to_conversation()` to get the message format
2. Applying the chat template via `llm.llm_engine.tokenizer.apply_chat_template()` [examples/embedding_vllm.ipynb:92-96]()
3. Processing images: fetching from URLs or loading from local paths [examples/embedding_vllm.ipynb:99-116]()
4. Returning a dictionary with `prompt` (string) and `multi_modal_data` (dict or None)

### Image Handling

Images are processed differently based on their input format:

| Input Type | Processing | Result |
|------------|------------|--------|
| HTTP(S) URL | `fetch_image(url)` from `vllm.multimodal.utils` | PIL.Image |
| File path | `Image.open(abs_path)` | PIL.Image |
| PIL.Image object | Used directly | PIL.Image |

The resulting PIL.Image object is stored in the `multi_modal_data` dictionary under the key "image" [examples/embedding_vllm.ipynb:105-116]().

**Sources:** [examples/embedding_vllm.ipynb:38-122]()

## Generating Embeddings

### Batch Processing with `llm.embed()`

The primary method for generating embeddings is `llm.embed()`, which accepts a list of vLLM input dictionaries:

```mermaid
graph LR
    subgraph "Input Preparation"
        INPUTS["List of input dicts"]
        CONVERT["prepare_vllm_inputs()"]
        VLLM_INPUTS["List of vllm_inputs"]
    end
    
    subgraph "llm.embed() Processing"
        SUBMIT["Submit to EngineCore"]
        BATCH["Batch processing"]
        PREFILL["Chunked prefill"]
        GRAPH["CUDA graph execution"]
        POOL["LAST token pooling"]
    end
    
    subgraph "Output Extraction"
        OUTPUTS["List[EmbeddingRequestOutput]"]
        EXTRACT["output.outputs.embedding"]
        EMB_LIST["List of embedding arrays"]
        STACK["np.array(embeddings_list)"]
        MATRIX["Shape: (N, 2048)"]
    end
    
    INPUTS --> CONVERT
    CONVERT --> VLLM_INPUTS
    VLLM_INPUTS --> SUBMIT
    SUBMIT --> BATCH
    BATCH --> PREFILL
    PREFILL --> GRAPH
    GRAPH --> POOL
    POOL --> OUTPUTS
    OUTPUTS --> EXTRACT
    EXTRACT --> EMB_LIST
    EMB_LIST --> STACK
    STACK --> MATRIX
```

### Code Example

```python
# Convert inputs to vLLM format
vllm_inputs = [prepare_vllm_inputs(inp, llm) for inp in inputs]

# Generate embeddings
outputs = llm.embed(vllm_inputs)

# Extract embedding vectors
embeddings_list = []
for output in outputs:
    emb = output.outputs.embedding
    embeddings_list.append(emb)

# Convert to numpy array
embeddings = np.array(embeddings_list)
# Shape: (batch_size, 2048) for 2B model or (batch_size, 4096) for 8B model
```

The `llm.embed()` method [examples/embedding_vllm.ipynb:896]():
- Accepts a list of vLLM input dictionaries
- Processes inputs in batches using chunked prefill
- Returns a list of `EmbeddingRequestOutput` objects
- Each output contains an `outputs.embedding` attribute with the embedding vector

### Output Format

Each `EmbeddingRequestOutput` object contains:
- `outputs.embedding`: NumPy array representing the embedding vector
- Dimension: 2048 for the 2B model, 4096 for the 8B model

The embeddings can be used directly for similarity computation [examples/embedding_vllm.ipynb:941-945]():

```python
# Calculate similarity matrix
similarity_scores = embeddings @ embeddings.T
```

**Sources:** [examples/embedding_vllm.ipynb:813-906]()

## Performance Characteristics

### Initialization Overhead

The vLLM initialization process includes several time-consuming steps documented in the notebook output:

| Phase | Duration | Description |
|-------|----------|-------------|
| Model loading | ~2.5 seconds | Loading weights into GPU memory (4.4 GiB) [examples/embedding_vllm.ipynb:408]() |
| torch.compile | ~10.3 seconds | JIT compilation of model graphs [examples/embedding_vllm.ipynb:478]() |
| KV cache allocation | < 1 second | Allocating 65.22 GiB available memory [examples/embedding_vllm.ipynb:492]() |
| CUDA graph capture | ~3 seconds | Capturing 51 different batch sizes [examples/embedding_vllm.ipynb:720]() |
| Total init time | ~28 seconds | Complete engine initialization [examples/embedding_vllm.ipynb:734]() |

### Runtime Performance

Once initialized, vLLM provides high-throughput embedding generation:

```mermaid
graph TB
    subgraph "Performance Optimizations"
        CHUNKED["Chunked Prefill<br/>max_num_batched_tokens=16384"]
        GRAPH["CUDA Graph Capture<br/>51 batch size variants"]
        CACHE["Prefix Caching<br/>KV cache reuse"]
        ASYNC["Asynchronous Scheduling<br/>Better GPU utilization"]
        FLASH["Flash Attention<br/>MMEncoderAttention"]
    end
    
    subgraph "Throughput Characteristics"
        BATCH["Efficient Batching<br/>Multiple inputs per forward pass"]
        MEMORY["Memory Efficient<br/>KV cache: 610,560 tokens"]
        CONCURRENT["Max Concurrency<br/>2.33x for 262k token requests"]
    end
    
    CHUNKED --> BATCH
    GRAPH --> BATCH
    CACHE --> MEMORY
    ASYNC --> BATCH
    FLASH --> MEMORY
    BATCH --> CONCURRENT
    MEMORY --> CONCURRENT
```

### Key Performance Features

1. **Chunked Prefill** [examples/embedding_vllm.ipynb:197](): Processes long sequences in chunks of 16,384 tokens, preventing memory overflow
2. **CUDA Graph Capture** [examples/embedding_vllm.ipynb:563-700](): Pre-captures execution graphs for 51 different batch sizes (1-512) for zero-overhead execution
3. **Flash Attention** [examples/embedding_vllm.ipynb:307](): Uses `AttentionBackendEnum.FLASH_ATTN` for efficient attention computation
4. **Prefix Caching** [examples/embedding_vllm.ipynb:239](): Enabled by default to reuse KV cache for repeated prefixes
5. **Asynchronous Scheduling** [examples/embedding_vllm.ipynb:204](): Improves GPU utilization through overlapped computation

### Memory Utilization

The model consumes:
- **Model weights**: 4.4 GiB [examples/embedding_vllm.ipynb:408]()
- **KV cache**: ~65 GiB available, allocating for 610,560 tokens [examples/embedding_vllm.ipynb:492-506]()
- **CUDA graphs**: -0.76 GiB (graph capture reduces memory usage) [examples/embedding_vllm.ipynb:720]()

**Sources:** [examples/embedding_vllm.ipynb:146-735]()

## Complete Example

### Multi-Modal Embedding Generation

The following example demonstrates embedding generation for text, images, and multimodal inputs:

```mermaid
graph TB
    subgraph "Example Inputs"
        I1["Input 1: Text + Instruction"]
        I2["Input 2: Long text description"]
        I3["Input 3: Image URL only"]
        I4["Input 4: Text + Image"]
    end
    
    subgraph "Processing"
        INIT["Initialize LLM<br/>runner='pooling'"]
        CONVERT["Convert all inputs<br/>prepare_vllm_inputs()"]
        EMBED["llm.embed(vllm_inputs)"]
    end
    
    subgraph "Output Analysis"
        E1["Embedding 1<br/>2048-dim vector"]
        E2["Embedding 2<br/>2048-dim vector"]
        E3["Embedding 3<br/>2048-dim vector"]
        E4["Embedding 4<br/>2048-dim vector"]
        SIM["Similarity Matrix<br/>4x4 scores"]
    end
    
    I1 --> CONVERT
    I2 --> CONVERT
    I3 --> CONVERT
    I4 --> CONVERT
    INIT --> EMBED
    CONVERT --> EMBED
    EMBED --> E1
    EMBED --> E2
    EMBED --> E3
    EMBED --> E4
    E1 --> SIM
    E2 --> SIM
    E3 --> SIM
    E4 --> SIM
```

### Sample Code Flow

The notebook demonstrates a complete workflow [examples/embedding_vllm.ipynb:767-802]():

1. **Define inputs** with various modalities:
   - Text with custom instruction
   - Pure text description
   - Image from URL
   - Combined text and image

2. **Convert inputs** to vLLM format:
   ```python
   vllm_inputs = [prepare_vllm_inputs(inp, llm) for inp in inputs]
   ```

3. **Generate embeddings**:
   ```python
   outputs = llm.embed(vllm_inputs)
   ```

4. **Extract and analyze**:
   ```python
   embeddings_list = [output.outputs.embedding for output in outputs]
   embeddings = np.array(embeddings_list)  # Shape: (4, 2048)
   ```

5. **Compute similarities**:
   ```python
   similarity_scores = embeddings @ embeddings.T
   ```

### Similarity Results

The example produces a 4×4 similarity matrix [examples/embedding_vllm.ipynb:933-936]() showing semantic relationships between inputs:

- Diagonal values are ~1.0 (self-similarity)
- Text-text similarity: 0.78-0.79
- Text-image similarity: 0.72-0.76
- Text+image combined shows higher similarity to both modalities: 0.82-0.85

**Sources:** [examples/embedding_vllm.ipynb:1-970]()

## Related Examples

For a complete multimodal RAG pipeline using vLLM embeddings with retrieval and reranking, see the RAG notebook at [examples/Qwen3VL_Multimodal_RAG.ipynb:1-581](). This demonstrates:
- PDF document processing into images
- Embedding generation for documents and queries
- Top-k retrieval using cosine similarity
- Reranking with Qwen3-VL-Reranker
- Answer generation with Qwen3-VL model

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:1-581]()

---

# Page: vLLM Reranking

# vLLM Reranking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



This page documents how to use vLLM's high-throughput inference engine for reranking with the Qwen3-VL-Reranker model. Reranking refines initial retrieval results by computing precise relevance scores for query-document pairs using cross-attention. For embedding generation with vLLM, see [4.2.1](#4.2.1). For the standard Transformers interface for reranking, see [4.1.2](#4.1.2).

vLLM provides optimized batch processing and memory management for production deployments where throughput is critical. The reranker uses a single-tower architecture that processes query-document pairs jointly, producing yes/no probability scores indicating relevance.

## Model Initialization

The vLLM reranker requires special configuration through the `hf_overrides` parameter to properly load the sequence classification architecture:

```python
from vllm import LLM

llm = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    dtype="bfloat16",
    trust_remote_code=True,
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True,
    },
)
```

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `runner` | `"pooling"` | Enables embedding/classification mode instead of generation |
| `dtype` | `"bfloat16"` | Uses mixed precision for memory efficiency |
| `hf_overrides.architectures` | `["Qwen3VLForSequenceClassification"]` | Specifies sequence classification architecture |
| `hf_overrides.classifier_from_token` | `["no", "yes"]` | Token IDs for binary classification |
| `hf_overrides.is_original_qwen3_reranker` | `True` | Enables reranker-specific behavior |

The `hf_overrides` dictionary is critical—it instructs vLLM to load the model with the correct architecture and classification head. Without these overrides, the model would default to the embedding architecture.

**Initialization Flow:**

```mermaid
graph TD
    LLM_INIT["LLM(model, runner='pooling')"]
    HF_OVER["hf_overrides configuration"]
    ARCH_RES["Architecture Resolution<br/>Qwen3VLForSequenceClassification"]
    MODEL_LOAD["Model Loading<br/>Load weights + classifier head"]
    CACHE_INIT["KV Cache Initialization"]
    GRAPH_CAP["CUDA Graph Capture<br/>PIECEWISE mode"]
    READY["Model Ready<br/>Supported tasks: classify, score"]
    
    LLM_INIT --> HF_OVER
    HF_OVER --> ARCH_RES
    ARCH_RES --> MODEL_LOAD
    MODEL_LOAD --> CACHE_INIT
    CACHE_INIT --> GRAPH_CAP
    GRAPH_CAP --> READY
```

Sources: [examples/reranker_vllm.ipynb:148-183]()

## Input Formatting

The reranker processes query-document pairs formatted using a Jinja2 template. Each pair combines both query and document content, including multimodal data.

### Template Structure

The reranking template defines the prompt structure:

```jinja
<|im_start|>system
Judge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>
<|im_start|>user
<Instruct>: {{ instruction }}<Query>:{{ query_content }}
<Document>:{{ doc_content }}<|im_end|>
<|im_start|>assistant
{{ "" }}
```

The template places the instruction, query, and document in a structured format that guides the model to produce binary relevance judgments.

### Input Preparation Pipeline

```mermaid
graph LR
    QUERY_DICT["query_dict<br/>{text, image}"]
    DOC_DICT["doc_dict<br/>{text, image}"]
    PARSE["parse_input_dict()<br/>Extract content + multimodal data"]
    TEMPLATE["Jinja2 Template<br/>reranker_template.jinja"]
    FORMAT["format_vllm_input()<br/>Combine query + doc"]
    PROMPT["Final Prompt<br/>with multi_modal_data"]
    
    QUERY_DICT --> PARSE
    DOC_DICT --> PARSE
    PARSE --> FORMAT
    TEMPLATE --> FORMAT
    FORMAT --> PROMPT
```

### Multimodal Content Parsing

The `parse_input_dict` function handles both text and image inputs:

```python
def parse_input_dict(input_dict: Dict[str, Any]):
    image = input_dict.get('image')
    text = input_dict.get('text')
    
    mm_data = {'image': []}
    content = ''
    
    if image:
        content += '<|vision_start|><|image_pad|><|vision_end|>'
        # Handle URL or local file path
        if isinstance(image, str):
            if image.startswith(('http://', 'https://')):
                image_obj = fetch_image(image)
                mm_data['image'].append(image_obj)
            else:
                abs_image_path = os.path.abspath(image)
                image_obj = Image.open(abs_image_path)
                mm_data['image'].append(image_obj)
        else:
            mm_data['image'].append(image)
    
    if text:
        content += text
    
    return content, mm_data
```

This function:
1. Prepends vision tokens (`<|vision_start|><|image_pad|><|vision_end|>`) for images
2. Fetches images from URLs or loads from local paths
3. Combines text and image content into a single string
4. Returns multimodal data separately for vLLM processing

**Input Dictionary Format:**

```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {
        "text": "A woman playing with her dog on a beach at sunset."
    },
    "documents": [
        {"text": "A woman shares a joyful moment with her golden retriever..."},
        {"image": "https://example.com/image.jpeg"},
        {"text": "...", "image": "https://example.com/image.jpeg"}
    ]
}
```

Sources: [examples/reranker_vllm.ipynb:46-106]()

## Scoring with llm.classify()

The `llm.classify()` method computes relevance scores by extracting the probability of the "yes" token:

```mermaid
graph TB
    INPUT["inputs = {query, documents}"]
    GET_SCORES["get_rank_scores(llm, inputs)"]
    TEMPLATE_RENDER["Template Rendering<br/>Apply instruction"]
    LOOP["For each document"]
    FORMAT_PAIR["format_vllm_input()<br/>query + document"]
    PROMPTS["List of prompts"]
    CLASSIFY["llm.classify(prompts)"]
    EXTRACT["Extract probs[0]<br/>yes token probability"]
    SCORES["List of relevance scores"]
    
    INPUT --> GET_SCORES
    GET_SCORES --> TEMPLATE_RENDER
    TEMPLATE_RENDER --> LOOP
    LOOP --> FORMAT_PAIR
    FORMAT_PAIR --> PROMPTS
    PROMPTS --> CLASSIFY
    CLASSIFY --> EXTRACT
    EXTRACT --> SCORES
```

### Complete Scoring Function

The `get_rank_scores` function orchestrates the entire reranking process:

```python
def get_rank_scores(
    llm,
    inputs: Dict[str, Any],
    default_instruction: str = "Given a search query, retrieve relevant candidates that answer the query.",
    template_path: str = "reranker_template.jinja"
):
    query_dict = inputs['query']
    doc_dicts = inputs['documents']
    instruction = inputs.get('instruction') or default_instruction
    
    # Load and render template with instruction
    chat_template = Template(Path(template_path).read_text())
    chat_template = chat_template.render(instruction=instruction)
    
    # Create prompts for each query-document pair
    prompts = []
    for doc_dict in doc_dicts:
        prompt = format_vllm_input(query_dict, doc_dict, chat_template)
        prompts.append(prompt)
    
    # Classify all prompts in batch
    outputs = llm.classify(prompts=prompts)
    
    # Extract yes token probability as relevance score
    scores = [output.outputs.probs[0] for output in outputs]
    return scores
```

**Key Steps:**

1. **Template Rendering:** The instruction is injected into the template once
2. **Prompt Generation:** Each document is paired with the query using `format_vllm_input()`
3. **Batch Classification:** All prompts are classified in a single `llm.classify()` call
4. **Score Extraction:** The probability of `probs[0]` (yes token) serves as the relevance score

### Output Format

The `llm.classify()` method returns `ClassificationOutput` objects with the following structure:

```python
outputs = llm.classify(prompts)
# outputs[i].outputs.probs[0] = probability of "yes" token (relevance score)
# outputs[i].outputs.probs[1] = probability of "no" token

scores = [output.outputs.probs[0] for output in outputs]
# Example: [0.8600, 0.7232, 0.8189]
```

Higher scores indicate greater relevance. Typical usage involves sorting documents by these scores and selecting the top-k results.

**Example Output:**

```
Relevance Scores:
Document 1: 0.8600  # Text-only document
Document 2: 0.7232  # Image-only document
Document 3: 0.8189  # Text + image document
```

Sources: [examples/reranker_vllm.ipynb:108-138](), [examples/reranker_vllm.ipynb:844-943]()

## Multimodal Support

The reranker handles queries and documents with mixed modalities:

| Query Type | Document Type | Supported | Example Use Case |
|------------|---------------|-----------|------------------|
| Text | Text | ✓ | Traditional text retrieval |
| Text | Image | ✓ | Text-to-image search |
| Image | Text | ✓ | Image-to-text search |
| Image | Image | ✓ | Visual similarity |
| Text + Image | Text + Image | ✓ | Rich multimodal reranking |

### Multimodal Data Handling

```mermaid
graph TB
    QUERY["Query Content"]
    DOC["Document Content"]
    Q_PARSE["parse_input_dict(query)"]
    D_PARSE["parse_input_dict(doc)"]
    Q_MM["query_mm_data<br/>{image: [...]}"]
    D_MM["doc_mm_data<br/>{image: [...]}"]
    COMBINE["Combine MM Data<br/>mm_data.image.extend()"]
    MERGED["merged_mm_data<br/>{image: [q_img, d_img]}"]
    VLLM["vLLM Multimodal Processing"]
    
    QUERY --> Q_PARSE
    DOC --> D_PARSE
    Q_PARSE --> Q_MM
    D_PARSE --> D_MM
    Q_MM --> COMBINE
    D_MM --> COMBINE
    COMBINE --> MERGED
    MERGED --> VLLM
```

When both query and document contain images, the multimodal data is concatenated:

```python
def format_vllm_input(query_dict, doc_dict, chat_template):
    query_content, query_mm_data = parse_input_dict(query_dict)
    doc_content, doc_mm_data = parse_input_dict(doc_dict)
    
    # Merge multimodal data
    mm_data = {'image': []}
    mm_data['image'].extend(query_mm_data['image'])
    mm_data['image'].extend(doc_mm_data['image'])
    
    prompt = Template(chat_template).render(
        query_content=query_content,
        doc_content=doc_content,
    )
    
    return {
        'prompt': prompt,
        'multi_modal_data': mm_data
    }
```

The vision encoder processes all images in the order they appear in the prompt (query images first, then document images).

Sources: [examples/reranker_vllm.ipynb:46-106](), [examples/reranker_template.jinja:1-7]()

## Distributed Evaluation

For large-scale evaluation on MMEB-V2 benchmarks, the `eval_reranker.sh` script supports distributed multi-node execution:

### Distributed Architecture

```mermaid
graph TB
    subgraph "Master Node (rank=0)"
        MASTER["eval_reranker.sh<br/>RANK=0"]
        TORCHRUN_M["torchrun<br/>--nproc_per_node=8"]
        EVAL_M["eval_reranker.py<br/>8 GPU processes"]
        GATHER["gather_results.py<br/>Aggregate metrics"]
    end
    
    subgraph "Worker Node (rank=1)"
        WORKER["eval_reranker.sh<br/>RANK=1"]
        TORCHRUN_W["torchrun<br/>--nproc_per_node=8"]
        EVAL_W["eval_reranker.py<br/>8 GPU processes"]
    end
    
    COORD["Coordination<br/>MASTER_ADDR:MASTER_PORT"]
    EMBED["Embedding Outputs<br/>encode_output_path"]
    RESULTS["Reranking Results<br/>rerank_output_path"]
    
    MASTER --> TORCHRUN_M
    TORCHRUN_M --> EVAL_M
    WORKER --> TORCHRUN_W
    TORCHRUN_W --> EVAL_W
    
    COORD -.->|sync| EVAL_M
    COORD -.->|sync| EVAL_W
    
    EMBED --> EVAL_M
    EMBED --> EVAL_W
    
    EVAL_M --> RESULTS
    EVAL_W --> RESULTS
    RESULTS --> GATHER
```

### Multi-Node Configuration

The script uses environment variables for distributed coordination:

| Variable | Default | Description |
|----------|---------|-------------|
| `MASTER_ADDR` | `localhost` | IP address of master node |
| `MASTER_PORT` | `2277` | Port for inter-node communication |
| `RANK` | `0` | Rank of current node (0 = master) |
| `WORLD_SIZE` | `1` | Total number of nodes |
| `CUDA_VISIBLE_DEVICES` | Auto-detect | GPUs to use on this node |

**Usage Example:**

```bash
# On master node (192.168.1.100)
MASTER_ADDR=192.168.1.100 MASTER_PORT=2277 RANK=0 WORLD_SIZE=2 \
  ./scripts/evaluation/mmeb_v2/eval_reranker.sh \
  Qwen/Qwen3-VL-Reranker-2B \
  results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B

# On worker node
MASTER_ADDR=192.168.1.100 MASTER_PORT=2277 RANK=1 WORLD_SIZE=2 \
  ./scripts/evaluation/mmeb_v2/eval_reranker.sh \
  Qwen/Qwen3-VL-Reranker-2B \
  results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

### Execution Flow

```mermaid
graph TB
    START["Start Script"]
    ENV["Load Environment Variables<br/>MASTER_ADDR, RANK, WORLD_SIZE"]
    GPU["Detect GPU Count<br/>CUDA_VISIBLE_DEVICES"]
    LOOP["For each modality<br/>(image, video, visdoc)"]
    MKDIR["Create output dir<br/>(master only)"]
    SYNC["Wait for master<br/>sleep 2"]
    TORCHRUN["Launch torchrun<br/>--nnodes=$WORLD_SIZE<br/>--node_rank=$RANK"]
    EVAL["Execute eval_reranker.py<br/>--encode_output_path<br/>--rerank_output_path"]
    CHECK["Check exit status"]
    NEXT["Next modality"]
    GATHER["Gather results<br/>(master only)"]
    END["Complete"]
    
    START --> ENV
    ENV --> GPU
    GPU --> LOOP
    LOOP --> MKDIR
    MKDIR --> SYNC
    SYNC --> TORCHRUN
    TORCHRUN --> EVAL
    EVAL --> CHECK
    CHECK -->|success| NEXT
    CHECK -->|failure| END
    NEXT --> LOOP
    LOOP -->|done| GATHER
    GATHER --> END
```

### Key Script Parameters

The `eval_reranker.sh` script configures the following parameters:

```bash
TOPK=100                           # Rerank top-100 candidates
BATCH_SIZE=16                      # Documents per batch
MODALITIES=("image" "video" "visdoc")  # Modalities to evaluate
DATA_BASEDIR=data/evaluation/mmeb_v2   # Dataset location
```

The script reads pre-computed embeddings from `encode_output_path` and generates reranked results in `rerank_output_path`. This two-stage design allows:
1. Computing embeddings once (fast, dual-tower)
2. Reranking multiple times with different models (slower, single-tower)

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]()

## Performance Considerations

### Batch Processing

vLLM automatically batches query-document pairs for efficient GPU utilization:

```python
# Process 10 documents at once
prompts = [format_vllm_input(query, doc, template) for doc in documents]
outputs = llm.classify(prompts)  # Single batched call
```

Larger batches improve throughput but increase memory usage. The evaluation script uses `BATCH_SIZE=16` by default.

### Memory Management

The vLLM reranker uses:
- **PIECEWISE CUDA Graph Mode:** Optimizes for variable-length inputs common in reranking
- **PagedAttention:** Efficiently manages KV cache for long documents
- **Chunked Prefill:** Handles long contexts up to 262,144 tokens

These optimizations enable processing multiple long query-document pairs simultaneously without OOM errors.

### Throughput vs. Latency

The vLLM interface prioritizes throughput over latency:
- **Best for:** Reranking 100+ documents, offline evaluation, batch processing
- **Alternatives:** For low-latency single-query reranking, use the Transformers interface ([4.1.2](#4.1.2))

Sources: [examples/reranker_vllm.ipynb:148-783](), [scripts/evaluation/mmeb_v2/eval_reranker.sh:69-132]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page documents advanced configuration parameters for fine-tuning the behavior of Qwen3-VL-Embedding and Qwen3-VL-Reranker models. These parameters control memory usage, computational performance, visual input processing, and video frame sampling.

For basic model usage and input format specifications, see [Usage Guide](#4). For evaluation-specific configurations, see [Running Evaluations](#5.4).

---

## Configuration Overview

The Qwen3-VL models expose configuration parameters at two levels: **model initialization** (applied at load time) and **inference-time settings** (applied per-request). The following diagram illustrates how these configurations flow through the system:

```mermaid
graph TB
    subgraph InitTime["Model Initialization (Load Time)"]
        InitParams["Qwen3VLEmbedder() / Qwen3VLReranker()"]
        TorchDtype["torch_dtype"]
        AttnImpl["attn_implementation"]
        MaxLen["max_length"]
        DefaultVid["Default Video Settings:<br/>fps, num_frames, max_frames"]
        DefaultImg["Default Image Settings:<br/>min_pixels, max_pixels, total_pixels"]
    end
    
    subgraph Runtime["Inference Time (Per-Request)"]
        ProcessCall["model.process()"]
        RuntimeFPS["fps (override)"]
        RuntimeFrames["max_frames (override)"]
        Instruction["instruction"]
        MultimodalObj["Multimodal Objects"]
    end
    
    subgraph Processing["Internal Processing"]
        Processor["Qwen3-VL Processor"]
        Tokenizer["Text Tokenization"]
        ImgProc["Image Processor:<br/>min_pixels to max_pixels"]
        VidProc["Video Sampler:<br/>fps * max_frames constraint"]
        ModelForward["Model Forward Pass:<br/>attn_implementation, torch_dtype"]
    end
    
    InitParams --> TorchDtype
    InitParams --> AttnImpl
    InitParams --> MaxLen
    InitParams --> DefaultVid
    InitParams --> DefaultImg
    
    ProcessCall --> RuntimeFPS
    ProcessCall --> RuntimeFrames
    ProcessCall --> Instruction
    ProcessCall --> MultimodalObj
    
    TorchDtype --> ModelForward
    AttnImpl --> ModelForward
    DefaultImg --> ImgProc
    DefaultVid --> VidProc
    RuntimeFPS --> VidProc
    RuntimeFrames --> VidProc
    
    MultimodalObj --> Processor
    Processor --> Tokenizer
    Processor --> ImgProc
    Processor --> VidProc
    
    Tokenizer --> ModelForward
    ImgProc --> ModelForward
    VidProc --> ModelForward
```

**Sources:** [README.md:341-355](), [README.md:158-162](), [README.md:234-239]()

---

## Model Initialization Parameters

Parameters specified during `Qwen3VLEmbedder` or `Qwen3VLReranker` instantiation control model-level behavior. These settings persist for the model's lifetime and cannot be changed without reloading the model.

### Complete Parameter Specification

The following table lists all initialization parameters with their default values and constraints:

| Parameter | Type | Default | Description | Valid Range |
|-----------|------|---------|-------------|-------------|
| `model_name_or_path` | `str` | *Required* | Path to model checkpoint or Hugging Face model ID | - |
| `max_length` | `int` | `8192` | Maximum sequence length for tokenization | `1` to `32768` |
| `min_pixels` | `int` | `4096` | Minimum pixel count for input images | `≥ 256` |
| `max_pixels` | `int` | `1843200` | Maximum pixel count for input images (≈1280×1440) | `≥ min_pixels` |
| `total_pixels` | `int` | `7864320` | Maximum total pixels for video frames (multiplied by 2 internally) | `≥ max_pixels` |
| `fps` | `float` | `1.0` | Default frame sampling rate for video files (frames/second) | `> 0.0` |
| `num_frames` | `int` | `64` | Default frame count when video input is a frame sequence | `≥ 1` |
| `max_frames` | `int` | `64` | Maximum number of frames to sample from video | `≥ 1` |
| `torch_dtype` | `torch.dtype` | `torch.float32` | Precision for model weights and computations | `float32`, `float16`, `bfloat16` |
| `attn_implementation` | `str` | `"eager"` | Attention mechanism implementation | `"eager"`, `"flash_attention_2"`, `"sdpa"` |

**Sources:** [README.md:341-355]()

### Usage Example

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder
import torch

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    max_length=8192,
    min_pixels=4096,
    max_pixels=1843200,
    total_pixels=7864320,
    fps=1.0,
    num_frames=64,
    max_frames=64,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

**Sources:** [README.md:341-355]()

---

## Visual Input Configuration

Visual input parameters control how images and videos are processed before being fed to the model. These parameters balance quality against memory consumption and computational cost.

### Image Processing Parameters

```mermaid
graph LR
    subgraph Input["Image Input"]
        RawImg["Raw Image:<br/>any resolution"]
    end
    
    subgraph Constraints["Pixel Constraints"]
        MinPx["min_pixels = 4096<br/>(minimum 64×64)"]
        MaxPx["max_pixels = 1843200<br/>(maximum ~1280×1440)"]
    end
    
    subgraph Processing["Image Processor"]
        Resize["Dynamic Resize"]
        Decision{"Total pixels<br/>in range?"}
    end
    
    subgraph Output["Processed Image"]
        ValidImg["Resized Image:<br/>min_pixels ≤ pixels ≤ max_pixels"]
    end
    
    RawImg --> Resize
    MinPx --> Decision
    MaxPx --> Decision
    Resize --> Decision
    Decision -->|Yes| ValidImg
    Decision -->|No, too small| Resize
    Decision -->|No, too large| Resize
```

**Key Configuration Guidelines:**

- **`min_pixels=4096`**: Ensures images are at least 64×64 pixels. Lower values reduce quality but save memory.
- **`max_pixels=1843200`**: Caps images at approximately 1280×1440 resolution. Higher values enable processing larger images but exponentially increase memory usage.
- The processor dynamically resizes images to fit within these bounds while preserving aspect ratio.

**Sources:** [README.md:345-347]()

### Video Processing Parameters

Video processing involves two constraints: per-frame pixel budget and total frame count. The relationship between these parameters determines video quality and memory usage:

```mermaid
graph TB
    subgraph Input["Video Input"]
        VidFile["Video File Path/URL"]
        VidFrames["Frame Sequence"]
    end
    
    subgraph Config["Configuration"]
        TotalPx["total_pixels = 7864320<br/>(×2 internally = 15.7M)"]
        FPS["fps = 1.0<br/>(frames per second)"]
        MaxF["max_frames = 64"]
    end
    
    subgraph Sampling["Frame Sampling Logic"]
        FileCheck{"Input<br/>type?"}
        FileSample["Sample at fps rate:<br/>min(duration×fps, max_frames)"]
        SeqSample["Use num_frames setting:<br/>min(len(frames), max_frames)"]
        FrameBudget["Per-frame pixel budget:<br/>total_pixels ÷ num_sampled_frames"]
    end
    
    subgraph Output["Processed Video"]
        Frames["Sampled Frames:<br/>each ≤ per-frame budget"]
        Example["Example: 16 frames<br/>→ 983,040 pixels/frame<br/>(~1280×768 each)"]
    end
    
    VidFile --> FileCheck
    VidFrames --> FileCheck
    FileCheck -->|"File"| FileSample
    FileCheck -->|"Sequence"| SeqSample
    
    TotalPx --> FrameBudget
    FPS --> FileSample
    MaxF --> FileSample
    MaxF --> SeqSample
    
    FileSample --> FrameBudget
    SeqSample --> FrameBudget
    FrameBudget --> Frames
    Frames --> Example
```

**Configuration Trade-offs:**

| Configuration | Frames | Pixels/Frame | Use Case |
|---------------|--------|--------------|----------|
| High frame count, low resolution | 64 | ~245,760 (640×384) | Action-heavy videos requiring temporal detail |
| Medium frame count, medium resolution | 16 | ~983,040 (1280×768) | Balanced approach (default effective setting) |
| Low frame count, high resolution | 8 | ~1,966,080 (1920×1024) | Static or slow-moving videos with fine visual details |

**Sources:** [README.md:348-352](), [README.md:318-321]()

---

## Performance Optimization

Performance optimization parameters control computational efficiency and memory usage during inference.

### Attention Implementation

The `attn_implementation` parameter selects the attention mechanism backend:

| Implementation | Memory Usage | Speed | Requirements | Recommended For |
|----------------|--------------|-------|--------------|-----------------|
| `"eager"` | High | Baseline | None (default PyTorch) | Development, debugging |
| `"sdpa"` | Medium | ~1.5× faster | PyTorch ≥2.0 | General-purpose production |
| `"flash_attention_2"` | Low | ~2-3× faster | `flash-attn` package, GPU with compute capability ≥8.0 | High-throughput production |

**Configuration Examples:**

```python
# Development/debugging configuration
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    attn_implementation="eager"
)

# Production configuration with Flash Attention 2
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

**Sources:** [README.md:160-162](), [README.md:237-239](), [README.md:353]()

### Memory-Speed Trade-off Diagram

```mermaid
graph TD
    subgraph Configurations["Common Configurations"]
        DevConfig["Development:<br/>eager + float32"]
        ProdConfig["Production:<br/>flash_attention_2 + bfloat16"]
        BalancedConfig["Balanced:<br/>sdpa + float16"]
    end
    
    subgraph Metrics["Performance Characteristics"]
        Memory["Memory Usage"]
        Speed["Inference Speed"]
        Precision["Numerical Precision"]
    end
    
    DevConfig -->|"Highest"| Memory
    DevConfig -->|"Slowest"| Speed
    DevConfig -->|"Highest"| Precision
    
    BalancedConfig -->|"Medium"| Memory
    BalancedConfig -->|"Medium"| Speed
    BalancedConfig -->|"Medium"| Precision
    
    ProdConfig -->|"Lowest"| Memory
    ProdConfig -->|"Fastest"| Speed
    ProdConfig -->|"Acceptable"| Precision
```

**Sources:** [README.md:160-162](), [README.md:237-239]()

---

## Precision and Memory Management

The `torch_dtype` parameter controls the floating-point precision used for model weights and activations.

### Precision Options

| Dtype | Bits | Memory per Parameter | Numerical Range | Typical Use Case |
|-------|------|---------------------|-----------------|------------------|
| `torch.float32` | 32 | 4 bytes | ±3.4×10³⁸ | Maximum precision, research |
| `torch.float16` | 16 | 2 bytes | ±6.5×10⁴ | 50% memory reduction, may have stability issues |
| `torch.bfloat16` | 16 | 2 bytes | ±3.4×10³⁸ (lower precision) | 50% memory reduction, better stability than float16 |

### Model Size Impact

For Qwen3-VL models:

| Model | Parameters | float32 Size | bfloat16 Size | Memory Savings |
|-------|------------|--------------|---------------|----------------|
| Qwen3-VL-Embedding-2B | 2B | ~8 GB | ~4 GB | 50% |
| Qwen3-VL-Embedding-8B | 8B | ~32 GB | ~16 GB | 50% |
| Qwen3-VL-Reranker-2B | 2B | ~8 GB | ~4 GB | 50% |
| Qwen3-VL-Reranker-8B | 8B | ~32 GB | ~16 GB | 50% |

**Recommended Configuration:**

```python
import torch

# Recommended for most use cases
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16,  # Balance of precision and memory
    attn_implementation="flash_attention_2"  # Additional memory savings
)
```

**Sources:** [README.md:160-162](), [README.md:237-239](), [README.md:352]()

---

## Quantization

Quantization reduces model memory footprint by representing weights with fewer bits, enabling deployment on resource-constrained hardware. Qwen3-VL-Embedding models support quantization through `bitsandbytes` integration.

### Quantization Support Matrix

| Model | int8 Support | int4 Support | Typical Memory Reduction |
|-------|--------------|--------------|--------------------------|
| Qwen3-VL-Embedding-2B | ✅ | ✅ | 75% (8GB → 2GB) |
| Qwen3-VL-Embedding-8B | ✅ | ✅ | 75% (32GB → 8GB) |
| Qwen3-VL-Reranker-2B | - | - | Not supported |
| Qwen3-VL-Reranker-8B | - | - | Not supported |

**Note:** Reranker models do not support quantization as they require higher precision for accurate relevance scoring.

**Sources:** [README.md:63-68](), [README.md:54]()

### Quantization Configuration

```mermaid
graph TB
    subgraph Loading["Model Loading with Quantization"]
        LoadCall["Qwen3VLEmbedder()"]
        BNBConfig["BitsAndBytesConfig"]
        LoadBits["load_in_8bit or load_in_4bit"]
    end
    
    subgraph Memory["Memory Impact"]
        FP16["bfloat16: 4GB"]
        INT8["int8: 2GB (50% savings)"]
        INT4["int4: 1GB (75% savings)"]
    end
    
    subgraph Performance["Performance Trade-offs"]
        Speed["Inference Speed"]
        Quality["Embedding Quality"]
        Throughput["Throughput"]
    end
    
    LoadCall --> BNBConfig
    BNBConfig --> LoadBits
    
    LoadBits -->|"8-bit"| INT8
    LoadBits -->|"4-bit"| INT4
    LoadBits -->|"no quantization"| FP16
    
    INT8 -->|"~5-10% slower"| Speed
    INT4 -->|"~10-15% slower"| Speed
    FP16 -->|"baseline"| Speed
    
    INT8 -->|"minimal degradation"| Quality
    INT4 -->|"acceptable for most tasks"| Quality
    FP16 -->|"full precision"| Quality
```

**Quantization Configuration with bitsandbytes**

Diagram: Quantization Loading Flow using BitsAndBytesConfig and Qwen3VLEmbedder

```mermaid
graph LR
    subgraph Setup["Installation"]
        Install["pip install bitsandbytes"]
    end
    
    subgraph Config["BitsAndBytesConfig Setup"]
        BNB8["BitsAndBytesConfig<br/>load_in_8bit=True"]
        BNB4["BitsAndBytesConfig<br/>load_in_4bit=True<br/>bnb_4bit_compute_dtype=bfloat16"]
    end
    
    subgraph Model["Qwen3VLEmbedder"]
        Load["Qwen3VLEmbedder()<br/>quantization_config=bnb_config"]
        Process["model.process()"]
    end
    
    Install --> BNB8
    Install --> BNB4
    BNB8 --> Load
    BNB4 --> Load
    Load --> Process
```

**8-bit Quantization Example:**

```python
import torch
from transformers import BitsAndBytesConfig
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

# Configure 8-bit quantization
bnb_config = BitsAndBytesConfig(
    load_in_8bit=True,
    llm_int8_threshold=6.0,
)

# Load model with quantization
model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    quantization_config=bnb_config,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)

# Use normally
embeddings = model.process([{"text": "example query"}])
```

**4-bit Quantization Example:**

```python
# Configure 4-bit quantization for maximum memory savings
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
)

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-8B",
    quantization_config=bnb_config,
    attn_implementation="flash_attention_2"
)
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:46](), [README.md:54]()

### Quantization Performance Characteristics

| Configuration | Memory (2B model) | Relative Speed | Embedding Quality | Best For |
|---------------|-------------------|----------------|-------------------|----------|
| bfloat16 (no quant) | 4 GB | 1.0× | 100% | Development, highest quality |
| int8 | 2 GB | 0.9-0.95× | 99-99.5% | Production with quality priority |
| int4 | 1 GB | 0.85-0.9× | 97-99% | Resource-constrained deployment |

**Quantization Guidelines:**

1. **Use int8** when you need near-original quality but want to halve memory usage
2. **Use int4** when memory is critically constrained (e.g., edge devices, large batch sizes)
3. **Avoid quantization for reranker models** - they require full precision for accurate scoring
4. **Test embedding quality** on your specific use case before deploying quantized models

**Sources:** [README.md:54](), [README.md:63-68]()

---

## Matryoshka Representation Learning (MRL)

MRL enables the embedding models to produce vectors that remain semantically meaningful at multiple dimensions, allowing runtime flexibility in balancing quality versus efficiency.

### MRL Dimension Support

Qwen3-VL-Embedding models support MRL with the following dimension configurations:

| Model | Full Dimension | MRL Supported Dimensions | Use Case Examples |
|-------|----------------|--------------------------|-------------------|
| Qwen3-VL-Embedding-2B | 2048 | 256, 512, 768, 1024, 2048 | Adaptive quality/speed trade-off |
| Qwen3-VL-Embedding-8B | 4096 | 512, 1024, 2048, 3072, 4096 | Large-scale retrieval with flexibility |

**MRL Dimension Selection Strategy**

Diagram: MRL Dimension Trade-offs

```mermaid
graph TB
    subgraph Dimensions["MRL Dimension Options"]
        D256["256-dim:<br/>~8x faster search"]
        D512["512-dim:<br/>~4x faster search"]
        D1024["1024-dim:<br/>~2x faster search"]
        D2048["2048-dim:<br/>baseline search"]
        D4096["4096-dim:<br/>highest quality<br/>(8B model only)"]
    end
    
    subgraph Quality["Retrieval Quality"]
        Low["Lower<br/>(90-95% of full)"]
        Medium["Medium<br/>(95-98% of full)"]
        High["High<br/>(98-99% of full)"]
        Full["Full<br/>(100%)"]
    end
    
    subgraph UseCases["Example Use Cases"]
        FirstStage["First-stage retrieval<br/>(millions of docs)"]
        SecondStage["Second-stage ranking<br/>(thousands of docs)"]
        Reranking["Pre-reranking filter<br/>(hundreds of docs)"]
        FinalRank["Final ranking input"]
    end
    
    D256 --> Low
    D512 --> Medium
    D1024 --> High
    D2048 --> Full
    D4096 --> Full
    
    Low --> FirstStage
    Medium --> SecondStage
    High --> Reranking
    Full --> FinalRank
```

**Sources:** [README.md:53](), [README.md:65-66]()

### Using MRL Dimensions

MRL dimensions are obtained by truncating the full embedding vector. The implementation preserves semantic information across all supported dimensions through specialized training.

**Truncation Example:**

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder
import torch

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16,
)

# Generate full embeddings
inputs = [{"text": "sample query"}]
full_embeddings = model.process(inputs)  # Shape: [1, 2048]

# Truncate to different MRL dimensions
embedding_256 = full_embeddings[:, :256]    # Shape: [1, 256]
embedding_512 = full_embeddings[:, :512]    # Shape: [1, 512]
embedding_1024 = full_embeddings[:, :1024]  # Shape: [1, 1024]

# Use truncated embeddings for faster similarity search
# Similarity scores remain meaningful at all dimensions
```

**Multi-Stage Retrieval with MRL**

Diagram: MRL Multi-Stage Pipeline using MMEBEmbeddingModel.encode_input

```mermaid
graph TB
    subgraph Stage1["Stage 1: Coarse Filtering (256-dim)"]
        S1Input["1M documents"]
        S1Embed["embedding[:, :256]"]
        S1Search["Fast approximate search"]
        S1Output["Top 10K candidates"]
    end
    
    subgraph Stage2["Stage 2: Refined Filtering (1024-dim)"]
        S2Embed["embedding[:, :1024]"]
        S2Search["Better similarity estimation"]
        S2Output["Top 100 candidates"]
    end
    
    subgraph Stage3["Stage 3: Final Ranking (2048-dim)"]
        S3Full["Full embedding (2048-dim)"]
        S3Rerank["Qwen3VLReranker"]
        S3Output["Top 10 results"]
    end
    
    S1Input --> S1Embed
    S1Embed --> S1Search
    S1Search --> S1Output
    
    S1Output --> S2Embed
    S2Embed --> S2Search
    S2Search --> S2Output
    
    S2Output --> S3Full
    S3Full --> S3Rerank
    S3Rerank --> S3Output
```

**Implementation Example:**

```python
# Stage 1: Coarse filtering with 256-dim embeddings
query_embedding_256 = query_embedding[:, :256]
corpus_embeddings_256 = corpus_embeddings[:, :256]
top_10k_indices = fast_search(query_embedding_256, corpus_embeddings_256, k=10000)

# Stage 2: Refine with 1024-dim embeddings
query_embedding_1024 = query_embedding[:, :1024]
corpus_embeddings_1024 = corpus_embeddings[top_10k_indices, :1024]
top_100_indices = refined_search(query_embedding_1024, corpus_embeddings_1024, k=100)

# Stage 3: Final ranking with full embeddings + reranker
final_candidates = corpus_embeddings[top_100_indices]
reranker_scores = reranker.process({
    "query": query,
    "documents": [corpus[i] for i in top_100_indices]
})
```

**Sources:** [examples/embedding.ipynb:148-156](), [README.md:53]()

### MRL Dimension Selection Guidelines

| Corpus Size | First Stage Dim | Second Stage Dim | Final Stage | Expected Quality |
|-------------|-----------------|------------------|-------------|------------------|
| < 10K docs | - | - | 2048-dim | 100% |
| 10K - 100K | 512 | 1024 | 2048 + reranker | 99% |
| 100K - 1M | 256 | 1024 | 2048 + reranker | 98% |
| > 1M docs | 256 | 512 | 1024 + reranker | 97% |

**Key Benefits:**

1. **No Model Reloading:** Compute full embeddings once, truncate as needed
2. **Storage Flexibility:** Store full embeddings, serve truncated versions for speed
3. **Quality-Speed Trade-off:** Dynamically adjust dimension based on latency requirements
4. **Training-Free:** Truncation works out-of-the-box without additional fine-tuning

**Sources:** [README.md:53](), [README.md:65-66]()

---

## Runtime Video Sampling Configuration

Video sampling parameters can be overridden at inference time to handle different video types without reloading the model.

### Parameter Override Mechanism

```mermaid
graph TB
    subgraph Init["Initialization Defaults"]
        InitFPS["fps = 1.0"]
        InitMaxFrames["max_frames = 64"]
    end
    
    subgraph Request1["Request 1: Short Clip"]
        R1Input["Process call with<br/>fps=2.0, max_frames=32"]
        R1Override["Override: fps=2.0, max_frames=32"]
        R1Sample["Sample ~32 frames<br/>at 2 fps"]
    end
    
    subgraph Request2["Request 2: Long Video"]
        R2Input["Process call with<br/>fps=0.5, max_frames=64"]
        R2Override["Override: fps=0.5, max_frames=64"]
        R2Sample["Sample ~64 frames<br/>at 0.5 fps"]
    end
    
    subgraph Request3["Request 3: Default"]
        R3Input["Process call with<br/>no overrides"]
        R3Default["Use initialization defaults"]
        R3Sample["Sample frames using<br/>fps=1.0, max_frames=64"]
    end
    
    InitFPS -.->|"default for"| R3Default
    InitMaxFrames -.->|"default for"| R3Default
    
    R1Input --> R1Override
    R1Override --> R1Sample
    
    R2Input --> R2Override
    R2Override --> R2Sample
    
    R3Input --> R3Default
    R3Default --> R3Sample
```

**Sources:** [README.md:318-321](), [README.md:349-351]()

### Configuration Strategy by Video Type

| Video Type | Duration | Recommended fps | Recommended max_frames | Rationale |
|------------|----------|-----------------|------------------------|-----------|
| Short clips | < 10s | 2.0 - 5.0 | 16 - 32 | Capture all key moments |
| Medium videos | 10s - 60s | 1.0 - 2.0 | 32 - 64 | Balance coverage and detail |
| Long videos | > 60s | 0.5 - 1.0 | 64 | Sparse sampling for overview |
| Action sequences | Any | 3.0 - 5.0 | 32 - 64 | High temporal resolution |
| Static scenes | Any | 0.5 - 1.0 | 8 - 16 | Minimal frame redundancy |

### Usage Example

```python
# Handle different video types in the same session
inputs_short_clip = [{
    "video": "short_action_clip.mp4",
    "fps": 3.0,
    "max_frames": 24
}]

inputs_long_documentary = [{
    "video": "long_documentary.mp4", 
    "fps": 0.5,
    "max_frames": 64
}]

inputs_static_scene = [{
    "video": "slow_panning_shot.mp4",
    "fps": 0.25,
    "max_frames": 8
}]

# Each call uses its specified parameters
embeddings1 = model.process(inputs_short_clip)
embeddings2 = model.process(inputs_long_documentary)
embeddings3 = model.process(inputs_static_scene)
```

**Sources:** [README.md:250-252](), [README.md:318-321]()

---

## Reranker-Specific Configuration

The `Qwen3VLReranker` class accepts the same initialization parameters as `Qwen3VLEmbedder`, but applies them differently due to its single-tower architecture.

### vLLM Reranker Configuration

When using vLLM for reranking, additional configuration through `hf_overrides` is required:

```python
from vllm import LLM

model = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True,
    },
)
```

**Configuration Parameters:**

| Key | Value | Purpose |
|-----|-------|---------|
| `architectures` | `["Qwen3VLForSequenceClassification"]` | Specifies the model class for sequence classification |
| `classifier_from_token` | `["no", "yes"]` | Token labels for relevance scoring |
| `is_original_qwen3_reranker` | `True` | Enables Qwen3-specific reranker behavior |
| `runner` | `"pooling"` | Uses pooling runner for embedding/scoring tasks |

**Sources:** [README.md:264-272]()

### Configuration Comparison

```mermaid
graph LR
    subgraph Transformers["Transformers Interface"]
        TFReranker["Qwen3VLReranker()"]
        TFParams["Standard init params:<br/>torch_dtype, attn_implementation,<br/>fps, max_frames, etc."]
        TFProcess["model.process()"]
    end
    
    subgraph vLLM["vLLM Interface"]
        VLLMInit["LLM()"]
        VLLMRunner["runner='pooling'"]
        VLLMOverrides["hf_overrides dict:<br/>architectures,<br/>classifier_from_token,<br/>is_original_qwen3_reranker"]
        VLLMScore["model.score()"]
    end
    
    TFReranker --> TFParams
    TFParams --> TFProcess
    
    VLLMInit --> VLLMRunner
    VLLMInit --> VLLMOverrides
    VLLMRunner --> VLLMScore
    VLLMOverrides --> VLLMScore
```

**Sources:** [README.md:230-256](), [README.md:260-299]()

---

## Configuration Best Practices

### Production Deployment Checklist

1. **Enable Flash Attention 2** if hardware supports it:
   ```python
   attn_implementation="flash_attention_2"
   ```

2. **Use bfloat16 precision** for memory efficiency:
   ```python
   torch_dtype=torch.bfloat16
   ```

3. **Set appropriate pixel budgets** based on expected input quality:
   - Standard images: `max_pixels=1843200` (default)
   - High-resolution documents: `max_pixels=3686400` (2×)
   - Thumbnail-quality inputs: `max_pixels=921600` (0.5×)

4. **Configure video sampling** per use case:
   - Video retrieval: `fps=1.0, max_frames=64`
   - Video moment retrieval: `fps=2.0, max_frames=64`
   - Video classification: `fps=0.5, max_frames=16`

5. **Monitor memory usage** and adjust `max_length` if needed:
   - Default `max_length=8192` handles most inputs
   - Increase for long-form documents or many video frames
   - Decrease for memory-constrained environments

**Sources:** [README.md:341-355](), [README.md:160-162](), [README.md:237-239]()

---

# Page: Input Format Specifications

# Input Format Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This document provides detailed specifications for constructing input data structures for the Qwen3-VL-Embedding and Qwen3-VL-Reranker models. Both models accept multimodal inputs through structured dictionary objects that can contain text, images, videos, or combinations thereof. For information about using these input formats with the API methods, see [Transformers Interface](#4.1) and [vLLM Interface](#4.2). For parameter configuration, see [Advanced Configuration](#4.3).

---

## Multimodal Object Structure

The fundamental input unit for both embedding and reranking models is the **multimodal object**, a Python dictionary that encapsulates content across one or more modalities. The models process these objects through the Qwen3-VL processor to create unified token sequences.

### Supported Keys and Value Types

| Key | Value Type | Description | Required |
|-----|-----------|-------------|----------|
| `text` | `str` | Plain text content or natural language query | No |
| `image` | `str` or `PIL.Image.Image` | Image content as file path, URL, or PIL object | No |
| `video` | `str` or `List[PIL.Image.Image]` | Video content as file path, URL, or frame sequence | No |
| `instruction` | `str` | Task-specific instruction for the model | No |
| `fps` | `float` | Frame sampling rate for video files (frames per second) | No |
| `max_frames` | `int` | Maximum number of frames to sample from video | No |

**Constraints:**
- At least one of `text`, `image`, or `video` must be present in each multimodal object
- Multiple modalities can be combined in a single object for mixed-modal inputs
- `fps` and `max_frames` only apply when `video` is a file path or URL

### Multimodal Object Type Diagram

```mermaid
graph TD
    MultimodalObj["Multimodal Object<br/>(Python dict)"]
    
    TextKey["'text': str<br/>Plain text content"]
    ImageKey["'image': str | PIL.Image.Image<br/>Image file path, URL, or PIL object"]
    VideoKey["'video': str | List[PIL.Image.Image]<br/>Video file path, URL, or frames"]
    
    InstructionKey["'instruction': str<br/>(Optional) Task instruction"]
    FPSKey["'fps': float<br/>(Optional) Frame sampling rate"]
    MaxFramesKey["'max_frames': int<br/>(Optional) Max frames to sample"]
    
    subgraph Content["Content Keys (At least one required)"]
        TextKey
        ImageKey
        VideoKey
    end
    
    subgraph Metadata["Metadata Keys (All optional)"]
        InstructionKey
        FPSKey
        MaxFramesKey
    end
    
    MultimodalObj --> Content
    MultimodalObj --> Metadata
```

**Sources:** [README.md:304-314]()

### Image Input Formats

The `image` key accepts three distinct formats:

| Format | Example | Use Case |
|--------|---------|----------|
| Local file path | `"path/to/image.jpg"` | Pre-downloaded images on disk |
| Remote URL | `"https://example.com/image.jpg"` | Images hosted on web servers |
| PIL Image object | `PIL.Image.Image` instance | Images loaded in memory |

```python
# Local file path
{"image": "./data/sample_image.png"}

# Remote URL
{"image": "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen-VL/assets/demo.jpeg"}

# PIL Image object
from PIL import Image
img = Image.open("sample.jpg").convert("RGB")
{"image": img}
```

**Sources:** [README.md:306-309]()

### Video Input Formats

The `video` key accepts two distinct formats:

| Format | Example | Use Case |
|--------|---------|----------|
| Video file (path or URL) | `"path/to/video.mp4"` or `"https://..."` | Complete video files requiring frame sampling |
| Frame sequence | `[PIL.Image.Image, ...]` | Pre-extracted video frames |

When using video files, the `fps` and `max_frames` parameters control frame sampling:
- `fps`: Controls temporal sampling density (frames extracted per second)
- `max_frames`: Sets upper limit on total frames extracted

When using frame sequences, these parameters are ignored and the provided frames are used directly.

**Sources:** [README.md:310-313]()

---

## Embedding Model Input Format

The embedding model processes inputs differently depending on the interface used. Both interfaces accept multimodal objects but with different wrapping structures.

### Transformers Interface Format

The Transformers interface expects a **list of multimodal objects**, where each object may optionally include `instruction`, `fps`, and `max_frames` keys alongside content keys.

```mermaid
graph LR
    Input["Qwen3VLEmbedder.process()<br/>input parameter"]
    
    List["List[Dict]<br/>List of multimodal objects"]
    
    Obj1["Dict 1<br/>'text': str<br/>'instruction': str (optional)"]
    Obj2["Dict 2<br/>'image': str<br/>'fps': float (optional)"]
    Obj3["Dict 3<br/>'text': str<br/>'image': str<br/>'video': str"]
    Obj4["Dict N<br/>Any combination of keys"]
    
    Input --> List
    List --> Obj1
    List --> Obj2
    List --> Obj3
    List --> Obj4
```

**Input Structure:**
```python
inputs: List[Dict[str, Any]]
```

**Example:**
```python
inputs = [
    {
        "text": "A woman playing with her dog on a beach at sunset.",
        "instruction": "Retrieve images or text relevant to the user's query."
    },
    {
        "text": "A woman shares a joyful moment with her golden retriever..."
    },
    {
        "image": "https://example.com/demo.jpeg"
    },
    {
        "text": "Caption for the image",
        "image": "https://example.com/demo.jpeg"
    }
]

embeddings = model.process(inputs)
```

**Sources:** [README.md:164-178]()

### vLLM Interface Format

The vLLM interface requires a different structure where visual content is separated into a `multi_modal_data` field, and text content uses special vision tokens as placeholders.

```mermaid
graph LR
    Input["LLM.embed()<br/>input parameter"]
    
    List["List[Dict]<br/>List of input objects"]
    
    TextOnly["Text-only Input<br/>'prompt': str"]
    ImageInput["Image Input<br/>'prompt': vision tokens<br/>'multi_modal_data': {'image': PIL.Image}"]
    MixedInput["Mixed Input<br/>'prompt': tokens + text<br/>'multi_modal_data': {'image': PIL.Image}"]
    
    Input --> List
    List --> TextOnly
    List --> ImageInput
    List --> MixedInput
```

**Input Structure:**
```python
inputs: List[Dict[str, Any]]
# Each dict contains:
# - "prompt": str (with vision tokens for images)
# - "multi_modal_data": Dict (optional, for images/videos)
```

**Vision Tokens:**
- `<|vision_start|>`: Marks beginning of visual content
- `<|image_pad|>`: Placeholder for image data
- `<|vision_end|>`: Marks end of visual content
- Combined: `"<|vision_start|><|image_pad|><|vision_end|>"`

**Example:**
```python
from PIL import Image
import requests
from io import BytesIO

def get_image_from_url(url):
    response = requests.get(url)
    return Image.open(BytesIO(response.content)).convert("RGB")

image = get_image_from_url("https://example.com/demo.jpeg")
image_placeholder = "<|vision_start|><|image_pad|><|vision_end|>"

inputs = [
    {
        "prompt": "A woman playing with her dog on a beach at sunset."
    },
    {
        "prompt": image_placeholder,
        "multi_modal_data": {"image": image}
    },
    {
        "prompt": f"{image_placeholder}\nA caption describing the image.",
        "multi_modal_data": {"image": image}
    }
]

outputs = model.embed(inputs)
```

**Sources:** [README.md:182-224]()

---

## Reranker Model Input Format

The reranker model accepts query-document pairs rather than individual items. The input structure specifies a single query and multiple documents to be scored against it.

### Transformers Interface Format

The Transformers interface for reranking expects a single dictionary containing `query`, `documents`, and optional metadata fields.

```mermaid
graph TD
    Input["Qwen3VLReranker.process()<br/>input parameter"]
    
    Dict["Dict<br/>Reranker input structure"]
    
    Query["'query': Dict<br/>Multimodal object representing the query"]
    Docs["'documents': List[Dict]<br/>List of multimodal objects to score"]
    Instruction["'instruction': str<br/>(Optional) Task description"]
    FPS["'fps': float<br/>(Optional) Video frame rate"]
    MaxFrames["'max_frames': int<br/>(Optional) Max video frames"]
    
    Input --> Dict
    Dict --> Query
    Dict --> Docs
    Dict --> Instruction
    Dict --> FPS
    Dict --> MaxFrames
    
    Query --> QueryObj["Multimodal object<br/>e.g., {'text': '...'}"]
    Docs --> Doc1["Document 1<br/>{'text': '...'}"]
    Docs --> Doc2["Document 2<br/>{'image': '...'}"]
    Docs --> Doc3["Document 3<br/>{'text': '...', 'image': '...'}"]
```

**Input Structure:**
```python
inputs: Dict[str, Any]
# Required keys:
# - "query": Dict (multimodal object)
# - "documents": List[Dict] (list of multimodal objects)
# Optional keys:
# - "instruction": str
# - "fps": float
# - "max_frames": int
```

**Example:**
```python
inputs = {
    "instruction": "Retrieve images or text relevant to the user's query.",
    "query": {
        "text": "A woman playing with her dog on a beach at sunset."
    },
    "documents": [
        {
            "text": "A woman shares a joyful moment with her golden retriever..."
        },
        {
            "image": "https://example.com/demo.jpeg"
        },
        {
            "text": "Caption text",
            "image": "https://example.com/demo.jpeg"
        }
    ],
    "fps": 1.0,
    "max_frames": 64
}

scores = model.process(inputs)
```

**Sources:** [README.md:241-256]()

### vLLM Interface Format

The vLLM interface for reranking uses a fundamentally different structure based on the OpenAI-style message format. The query is a string, and documents are specified using a content array with typed objects.

```mermaid
graph TD
    ScoreMethod["LLM.score()<br/>method"]
    
    Query["query: str<br/>Plain text query"]
    Documents["documents: Dict<br/>Document structure"]
    
    Content["'content': List[Dict]<br/>Array of content objects"]
    
    TextObj["Text Object<br/>'type': 'text'<br/>'text': str"]
    ImageObj["Image Object<br/>'type': 'image_url'<br/>'image_url': {'url': str}"]
    VideoObj["Video Object<br/>'type': 'video_url'<br/>'video_url': {'url': str}"]
    
    ScoreMethod --> Query
    ScoreMethod --> Documents
    Documents --> Content
    Content --> TextObj
    Content --> ImageObj
    Content --> VideoObj
```

**Input Structure:**
```python
query: str
documents: Dict[str, List[Dict]]
# documents structure:
# {
#     "content": [
#         {"type": "text", "text": str},
#         {"type": "image_url", "image_url": {"url": str}},
#         {"type": "video_url", "video_url": {"url": str}}
#     ]
# }
```

**Content Object Types:**

| Type | Structure | Description |
|------|-----------|-------------|
| `text` | `{"type": "text", "text": str}` | Text content |
| `image_url` | `{"type": "image_url", "image_url": {"url": str}}` | Image from URL |
| `video_url` | `{"type": "video_url", "video_url": {"url": str}}` | Video from URL |

**Example:**
```python
query = "A woman playing with her dog on a beach at sunset."

documents = {
    "content": [
        {
            "type": "text",
            "text": "A woman shares a joyful moment with her golden retriever..."
        },
        {
            "type": "image_url",
            "image_url": {
                "url": "https://example.com/demo.jpeg"
            }
        },
        {
            "type": "video_url",
            "video_url": {
                "url": "https://example.com/demo.mp4"
            }
        }
    ]
}

outputs = model.score(query, documents)
```

**Sources:** [README.md:260-299]()

---

## Optional Parameters

### Instruction Field

The `instruction` parameter provides task-specific context to guide the model's semantic representation. It is supported in both embedding and reranking workflows.

**Default Value:** `"Represent the user's input"`

**Common Instruction Patterns:**

| Task Type | Example Instruction |
|-----------|-------------------|
| Retrieval | `"Retrieve images or text relevant to the user's query."` |
| Classification | `"Classify the content into appropriate categories."` |
| Question Answering | `"Find the answer to the user's question."` |
| Semantic Search | `"Find semantically similar content."` |

**Usage:**
- **Embedding (Transformers):** Include `instruction` key in each multimodal object
- **Reranking (Transformers):** Include `instruction` key at top level of input dict
- **vLLM:** Instructions are not directly supported in the current interface

**Sources:** [README.md:316]()

### Video Sampling Parameters

When processing video files (as opposed to pre-extracted frame sequences), two parameters control frame sampling behavior:

#### Frame Rate (`fps`)

Controls the temporal sampling density by specifying how many frames to extract per second of video.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fps` | `float` | `1.0` | Frames extracted per second |

**Example:**
- Video duration: 10 seconds
- `fps=2.0`: Extracts 20 frames (2 per second)
- `fps=0.5`: Extracts 5 frames (1 every 2 seconds)

#### Maximum Frames (`max_frames`)

Sets an upper bound on the total number of frames extracted, regardless of video length or `fps` setting.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_frames` | `int` | `64` | Maximum frames to extract |

**Interaction:**
1. Frames are initially sampled according to `fps`
2. If the result exceeds `max_frames`, frames are uniformly downsampled
3. Final frame count: `min(fps * video_duration, max_frames)`

**Sources:** [README.md:319-321](), [README.md:349-351]()

### Pixel Constraints

The Qwen3-VL processor enforces pixel constraints on images and videos to balance quality and computational cost. These parameters are configured during model initialization.

#### Image Pixel Constraints

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min_pixels` | `int` | `4096` | Minimum pixels for input images (e.g., 64×64) |
| `max_pixels` | `int` | `1843200` | Maximum pixels for input images (e.g., 1280×1440) |

Images outside this range are automatically resized while preserving aspect ratio.

#### Video Pixel Constraints

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `total_pixels` | `int` | `7864320` | Maximum total pixels across all video frames (multiplied by 2 internally) |

For a 16-frame video, each frame can have up to `7864320 / 16 = 491520` pixels (approximately 768×640 resolution). The actual implementation multiplies this by 2, allowing up to 983040 pixels per frame (approximately 1280×768).

**Sources:** [README.md:345-348]()

---

## Input Format Comparison Table

This table summarizes the key differences between Transformers and vLLM interfaces for both models:

| Aspect | Transformers (Embedding) | vLLM (Embedding) | Transformers (Reranker) | vLLM (Reranker) |
|--------|-------------------------|------------------|------------------------|-----------------|
| **Input Type** | `List[Dict]` | `List[Dict]` | `Dict` | `str` and `Dict` |
| **Text Key** | `"text"` | `"prompt"` | `"text"` (in query/docs) | `"text"` (in content array) |
| **Image Key** | `"image"` | `"multi_modal_data"` | `"image"` (in query/docs) | `"image_url"` (in content array) |
| **Video Key** | `"video"` | `"multi_modal_data"` | `"video"` (in query/docs) | `"video_url"` (in content array) |
| **Vision Tokens** | Not required | Required (`<\|vision_start\|>` etc.) | Not required | Not required |
| **PIL Images** | Supported directly | Supported in `multi_modal_data` | Supported directly | Not supported (URLs only) |
| **Instruction** | Per-object key | Not supported | Top-level key | Not supported |
| **Query/Docs Structure** | N/A | N/A | `query` and `documents` keys | Separate parameters |

**Sources:** [README.md:153-299]()

---

## Complete Input Examples

### Embedding Model: Mixed-Modal Input (Transformers)

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder
import torch
from PIL import Image

model = Qwen3VLEmbedder(
    model_name_or_path="./models/Qwen3-VL-Embedding-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)

# Load image
image = Image.open("example.jpg").convert("RGB")

inputs = [
    # Text-only with instruction
    {
        "text": "Search query text",
        "instruction": "Retrieve relevant documents."
    },
    # Image-only
    {
        "image": image
    },
    # Text + Image
    {
        "text": "Caption describing the image",
        "image": "https://example.com/image.jpg"
    },
    # Video with sampling parameters
    {
        "video": "path/to/video.mp4",
        "fps": 2.0,
        "max_frames": 32
    }
]

embeddings = model.process(inputs)
```

**Sources:** [README.md:153-178]()

### Reranker Model: Query-Document Pairs (Transformers)

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker
import torch

model = Qwen3VLReranker(
    model_name_or_path="./models/Qwen3-VL-Reranker-2B",
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)

inputs = {
    "instruction": "Determine relevance of documents to the query.",
    "query": {
        "text": "What is the capital of France?",
        "image": "query_image.jpg"  # Optional image context
    },
    "documents": [
        {
            "text": "Paris is the capital and most populous city of France."
        },
        {
            "text": "London is the capital of the United Kingdom.",
            "image": "london.jpg"
        },
        {
            "video": "paris_tour.mp4"
        }
    ],
    "fps": 1.0,
    "max_frames": 64
}

scores = model.process(inputs)
```

**Sources:** [README.md:230-256]()

---

## Input Validation Rules

The following validation rules are enforced by the model processors:

### Required Content Rules

```mermaid
graph TD
    Validate["Input Validation"]
    
    HasContent{"Has at least one of:<br/>text, image, video?"}
    ValidImage{"Image format valid?<br/>(str or PIL.Image)"}
    ValidVideo{"Video format valid?<br/>(str or List[PIL.Image])"}
    
    Pass["✓ Valid Input"]
    Fail["✗ Invalid Input"]
    
    Validate --> HasContent
    HasContent -->|No| Fail
    HasContent -->|Yes| ValidImage
    ValidImage -->|No| Fail
    ValidImage -->|Yes| ValidVideo
    ValidVideo -->|No| Fail
    ValidVideo -->|Yes| Pass
```

1. **Multimodal Object Must Have Content:** At least one of `text`, `image`, or `video` must be present
2. **Image Format:** Must be `str` (file path or URL) or `PIL.Image.Image`
3. **Video Format:** Must be `str` (file path or URL) or `List[PIL.Image.Image]`
4. **Embedding Input:** Must be a non-empty list of multimodal objects
5. **Reranker Input:** Must contain both `query` (dict) and `documents` (list of dicts)
6. **Frame Parameters:** `fps` must be positive, `max_frames` must be positive integer

### Interface-Specific Rules

**vLLM Embedding:**
- Image inputs require vision tokens in `prompt`
- Vision tokens format: `"<|vision_start|><|image_pad|><|vision_end|>"`
- PIL images must be placed in `multi_modal_data` dict

**vLLM Reranker:**
- Query must be plain string (not dict)
- Documents use `content` array with typed objects
- Images/videos specified via URLs only (no PIL objects)

**Sources:** [README.md:301-336]()

---

# Page: Evaluation and Benchmarks

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This document describes the comprehensive evaluation framework used to assess the performance of Qwen3-VL-Embedding and Qwen3-VL-Reranker models. It covers the benchmark datasets, task categories, performance metrics, and provides instructions for reproducing evaluation results. The page focuses on the technical aspects of the evaluation infrastructure and interpreting benchmark scores.

For information about the model architectures being evaluated, see [Model Architecture](#3). For usage examples and integration patterns, see [Usage Guide](#4).

---

## 5.1 Benchmark Overview

The Qwen3-VL-Embedding and Qwen3-VL-Reranker models are evaluated across multiple comprehensive benchmarks that span text, image, video, and visual document understanding tasks. The evaluation framework consists of four primary benchmark suites, each targeting specific modalities and capabilities.

### Benchmark Suite Composition

```mermaid
graph TB
    subgraph Benchmarks["Evaluation Benchmark Suite"]
        MMEBV2["MMEB-V2<br/>78 Datasets<br/>Primary Multimodal"]
        MMTEB["MMTEB<br/>9 Task Categories<br/>Text-Focused"]
        JinaVDR["JinaVDR<br/>Visual Document Retrieval"]
        ViDoRe["ViDoRe v3<br/>Visual Document Retrieval"]
    end
    
    subgraph Models["Model Variants"]
        E2B["Qwen3-VL-Embedding-2B"]
        E8B["Qwen3-VL-Embedding-8B"]
        R2B["Qwen3-VL-Reranker-2B"]
        R8B["Qwen3-VL-Reranker-8B"]
    end
    
    subgraph Infrastructure["Evaluation Infrastructure"]
        DownloadScript["data/evaluation/mmeb_v2/<br/>download_data.sh"]
        EvalScript["scripts/evaluation/mmeb_v2/<br/>eval_embedding.sh"]
    end
    
    MMEBV2 -.->|evaluates| E2B
    MMEBV2 -.->|evaluates| E8B
    MMEBV2 -.->|evaluates| R2B
    MMEBV2 -.->|evaluates| R8B
    
    MMTEB -.->|evaluates| E2B
    MMTEB -.->|evaluates| E8B
    MMTEB -.->|"retrieval tasks only"| R2B
    MMTEB -.->|"retrieval tasks only"| R8B
    
    JinaVDR -.->|"reranking only"| R2B
    JinaVDR -.->|"reranking only"| R8B
    
    ViDoRe -.->|"reranking only"| R2B
    ViDoRe -.->|"reranking only"| R8B
    
    DownloadScript -.->|provisions| MMEBV2
    EvalScript -.->|automates| MMEBV2
```

**Sources:** [README.md:387-436](), [README.md:437-456]()

### Benchmark Characteristics

| Benchmark | Dataset Count | Modalities | Task Types | Primary Use |
|-----------|--------------|------------|------------|-------------|
| **MMEB-V2** | 78 | Image, Video, VisDoc | CLS, QA, RET, GD, MRET | Primary multimodal evaluation |
| **MMTEB** | 9 categories | Text | Bitxt Mining, Class., Clust., Inst. Retri., Multi. Class., Pair. Class., Rerank, Retri., STS | Text understanding baseline |
| **JinaVDR** | Multiple | Visual Documents | Document Retrieval | Visual document reranking |
| **ViDoRe v3** | Multiple | Visual Documents | Document Retrieval | Visual document reranking |

**Sources:** [README.md:387-436]()

The evaluation strategy employs different benchmark combinations for embedding and reranker models. Embedding models are evaluated on the full MMEB-V2 suite and MMTEB, while reranker models focus on retrieval subtasks from MMEB-V2 and MMTEB, plus specialized visual document retrieval benchmarks.

---

## 5.2 MMEB-V2 Evaluation

MMEB-V2 (Multimodal Embedding Benchmark Version 2) serves as the primary evaluation framework, providing comprehensive coverage across 78 datasets organized into three major modality categories: Image (36 datasets), Video (18 datasets), and Visual Documents (24 datasets).

### Task Category Breakdown

```mermaid
graph TB
    MMEBV2["MMEB-V2<br/>78 Total Datasets"]
    
    subgraph ImageTasks["Image Tasks - 36 Datasets"]
        ImgCLS["Classification (CLS)<br/>10 datasets<br/>Category recognition"]
        ImgQA["Question Answering (QA)<br/>10 datasets<br/>Visual reasoning"]
        ImgRET["Retrieval (RET)<br/>12 datasets<br/>Cross-modal search"]
        ImgGD["Grounding (GD)<br/>4 datasets<br/>Spatial understanding"]
    end
    
    subgraph VideoTasks["Video Tasks - 18 Datasets"]
        VidCLS["Classification (CLS)<br/>5 datasets<br/>Action/event recognition"]
        VidQA["Question Answering (QA)<br/>5 datasets<br/>Temporal reasoning"]
        VidRET["Retrieval (RET)<br/>5 datasets<br/>Video-text matching"]
        VidMRET["Moment Retrieval (MRET)<br/>3 datasets<br/>Temporal localization"]
    end
    
    subgraph DocTasks["VisDoc Tasks - 24 Datasets"]
        DocVDRv1["ViDoRe v1<br/>10 datasets<br/>Document retrieval"]
        DocVDRv2["ViDoRe v2<br/>4 datasets<br/>Enhanced retrieval"]
        DocVR["VisRAG (VR)<br/>6 datasets<br/>Visual RAG tasks"]
        DocOOD["Out-of-Distribution (OOD)<br/>4 datasets<br/>Generalization"]
    end
    
    MMEBV2 --> ImageTasks
    MMEBV2 --> VideoTasks
    MMEBV2 --> DocTasks
```

**Sources:** [README.md:389-404]()

### Evaluation Metrics

MMEB-V2 reports performance metrics aggregated at multiple granularity levels:

1. **Task-Level Metrics**: Individual scores for each of the 78 datasets
2. **Category-Level Metrics**: Average scores within each task type (CLS, QA, RET, GD, MRET)
3. **Modality-Level Metrics**: Overall scores for Image, Video, and VisDoc domains
4. **Global Average**: Single aggregate score across all 78 datasets

The benchmark evaluates embedding models using cosine similarity for retrieval tasks and classification accuracy for classification tasks. For question answering, metrics vary by dataset (e.g., accuracy, F1 score, or exact match).

**Sources:** [README.md:389-404]()

### MMTEB Task Categories

MMTEB (Massive Text Embedding Benchmark) complements MMEB-V2 by providing text-focused evaluation across 9 task categories:

| Task Category | Description | Number of Datasets |
|---------------|-------------|-------------------|
| **Bitext Mining** | Cross-lingual sentence alignment | Multiple |
| **Classification** | Text categorization | Multiple |
| **Clustering** | Unsupervised grouping | Multiple |
| **Instructed Retrieval** | Task-specific retrieval | Multiple |
| **Multi-label Classification** | Multiple category assignment | Multiple |
| **Pair Classification** | Sentence pair relationships | Multiple |
| **Reranking** | Relevance re-scoring | Multiple |
| **Retrieval** | Information retrieval | Multiple |
| **Semantic Textual Similarity (STS)** | Similarity scoring | Multiple |

**Sources:** [README.md:405-425]()

---

## 5.3 Performance Results

This section presents comprehensive performance metrics for all model variants across the evaluation benchmarks. The results demonstrate consistent scaling behavior from 2B to 8B parameters and validate the two-stage retrieval architecture.

### Embedding Model Performance on MMEB-V2

The table below shows detailed results for Qwen3-VL-Embedding models compared to baseline systems. The Qwen3-VL-Embedding-8B achieves the highest overall score (77.8) among all evaluated models.

```mermaid
graph LR
    subgraph Scores["MMEB-V2 Overall Scores"]
        Q2B["Qwen3-VL-Embedding-2B<br/>73.2"]
        Q8B["Qwen3-VL-Embedding-8B<br/>77.8 (Best)"]
        IFM["IFM-TTE<br/>74.1"]
        Rzen["RzenEmbed<br/>72.9"]
        Seed["Seed-1.6<br/>76.9"]
    end
    
    subgraph Breakdown["Performance Breakdown (8B)"]
        ImageScore["Image Overall<br/>80.1"]
        VideoScore["Video Overall<br/>67.1"]
        DocScore["VisDoc Overall<br/>82.4"]
    end
    
    Q8B --> ImageScore
    Q8B --> VideoScore
    Q8B --> DocScore
```

**Sources:** [README.md:391-404]()

#### Detailed MMEB-V2 Results

| Model | Size | Image Overall | Video Overall | VisDoc Overall | All |
|-------|------|--------------|--------------|----------------|-----|
| VLM2Vec-V2 | 2B | 64.9 | 34.6 | 69.2 | 59.2 |
| GME-7B | 7B | 56.0 | 38.4 | 79.3 | 59.1 |
| Ops-MM-embedding-v1 | 8B | 72.7 | 53.8 | 74.4 | 68.9 |
| IFM-TTE | 8B | 77.9 | 59.2 | 79.5 | 74.1 |
| RzenEmbed | 8B | 75.9 | 55.7 | 81.3 | 72.9 |
| Seed-1.6-embedding-1215 | unknown | 78.0 | 67.7 | 82.2 | 76.9 |
| **Qwen3-VL-Embedding-2B** | 2B | 75.0 | 61.9 | 79.2 | 73.2 |
| **Qwen3-VL-Embedding-8B** | 8B | 80.1 | 67.1 | 82.4 | **77.8** |

**Key Observations:**
- The 8B model improves upon the 2B model by 4.6 points overall (73.2 → 77.8)
- Strongest performance in Image tasks (80.1) and VisDoc tasks (82.4)
- Significant improvement in Video tasks (61.9 → 67.1) demonstrates enhanced temporal understanding

**Sources:** [README.md:391-404]()

#### Granular Task Performance (8B Model)

| Task Category | Image CLS | Image QA | Image RET | Image GD | Video CLS | Video QA | Video RET | Video MRET |
|--------------|----------|---------|-----------|----------|----------|---------|-----------|------------|
| **# Datasets** | 10 | 10 | 12 | 4 | 5 | 5 | 5 | 3 |
| **Score** | 74.2 | 81.1 | 80.0 | 92.2 | 78.4 | 71.0 | 58.7 | 56.1 |

| VisDoc VDRv1 | VisDoc VDRv2 | VisDoc VR | VisDoc OOD |
|--------------|--------------|-----------|-----------|
| 10 datasets | 4 datasets | 6 datasets | 4 datasets |
| 87.2 | 69.9 | 88.7 | 73.3 |

**Sources:** [README.md:391-404]()

### Embedding Model Performance on MMTEB

The MMTEB benchmark evaluates text-focused capabilities. While the multimodal Qwen3-VL-Embedding models score below the text-only Qwen3-Embedding models (as expected), they maintain strong performance across diverse text tasks.

| Model | Size | Mean (Task) | Retrieval | STS | Classification | Clustering |
|-------|------|------------|-----------|-----|----------------|-----------|
| Qwen3-Embedding-8B | 8B | 70.58 | 70.88 | 81.08 | 74.00 | 57.65 |
| Qwen3-Embedding-4B | 4B | 69.45 | 69.60 | 80.86 | 72.33 | 57.15 |
| Gemini Embedding | - | 68.37 | 67.71 | 79.40 | 71.82 | 54.59 |
| **Qwen3-VL-Embedding-8B** | 8B | 67.88 | 69.41 | 75.41 | 71.95 | 55.82 |
| **Qwen3-VL-Embedding-2B** | 2B | 63.87 | 67.12 | 74.29 | 65.86 | 52.50 |

**Sources:** [README.md:405-425]()

### Reranker Model Performance

The reranker models demonstrate consistent improvement over the base embedding models across all retrieval tasks, validating the two-stage architecture design. The cross-attention mechanism in the single-tower architecture enables more precise relevance judgments.

```mermaid
graph TB
    subgraph Comparison["Model Comparison - MMEB-v2 Retrieval"]
        E2B["Qwen3-VL-Embedding-2B<br/>73.4"]
        R2B["Qwen3-VL-Reranker-2B<br/>75.1<br/>(+1.7 improvement)"]
        R8B["Qwen3-VL-Reranker-8B<br/>79.2<br/>(+5.8 improvement)"]
        JinaBase["jina-reranker-m0<br/>Baseline"]
    end
    
    subgraph Tasks["Task Breakdown - Reranker 8B"]
        ImageRet["Image Retrieval<br/>80.7"]
        VideoRet["Video Retrieval<br/>55.8"]
        DocRet["VisDoc Retrieval<br/>86.3"]
    end
    
    R8B --> ImageRet
    R8B --> VideoRet
    R8B --> DocRet
```

**Sources:** [README.md:426-436]()

#### Comprehensive Reranker Results

| Model | Size | MMEB-v2 (Retrieval) Avg | Image | Video | VisDoc | MMTEB (Retrieval) | JinaVDR | ViDoRe (v3) |
|-------|------|-------------------------|-------|-------|---------|-------------------|---------|-------------|
| Qwen3-VL-Embedding-2B | 2B | 73.4 | 74.8 | 53.6 | 79.2 | 68.1 | 71.0 | 52.9 |
| jina-reranker-m0 | 2B | - | 68.2 | - | 85.2 | - | 82.2 | 57.8 |
| **Qwen3-VL-Reranker-2B** | 2B | 75.1 | 73.8 | 52.1 | 83.4 | 70.0 | 80.9 | 60.8 |
| **Qwen3-VL-Reranker-8B** | 8B | 79.2 | 80.7 | 55.8 | 86.3 | 74.9 | 83.6 | 66.7 |

**Key Findings:**
- Reranker-8B achieves 79.2 on MMEB-v2 retrieval tasks, surpassing the Embedding-8B overall score of 77.8
- Consistent improvement across all modalities: Image (+5.9), Video (+2.2), VisDoc (+7.1) from Embedding-2B
- Strong performance on specialized visual document benchmarks (JinaVDR: 83.6, ViDoRe: 66.7)
- The 2B to 8B scaling provides +4.1 points improvement for rerankers

**Sources:** [README.md:426-436]()

### Performance Scaling Analysis

| Model Type | 2B Score | 8B Score | Improvement |
|------------|----------|----------|-------------|
| Embedding (MMEB-V2) | 73.2 | 77.8 | +4.6 |
| Reranker (MMEB-V2 RET) | 75.1 | 79.2 | +4.1 |
| Embedding (MMTEB) | 63.87 | 67.88 | +4.01 |

The consistent ~4 point improvement from 2B to 8B models demonstrates reliable scaling laws across both embedding and reranking architectures.

**Sources:** [README.md:391-436]()

---

## 5.4 Running Evaluations

This section provides step-by-step instructions for reproducing the evaluation results using the provided infrastructure scripts. The evaluation framework is based on the VLM2Vec codebase and is currently available for MMEB-V2 embedding model evaluation.

### Evaluation Infrastructure Overview

```mermaid
graph LR
    subgraph Scripts["Evaluation Scripts"]
        DownloadData["data/evaluation/mmeb_v2/<br/>download_data.sh<br/>(Data provisioning)"]
        EvalScript["scripts/evaluation/mmeb_v2/<br/>eval_embedding.sh<br/>(Run evaluation)"]
    end
    
    subgraph Data["Evaluation Data"]
        ImageData["Image Datasets<br/>36 datasets"]
        VideoData["Video Datasets<br/>18 datasets"]
        DocData["VisDoc Datasets<br/>24 datasets"]
    end
    
    subgraph Models["Model Checkpoints"]
        LocalModel["./models/Qwen3-VL-Embedding-*"]
    end
    
    subgraph Output["Evaluation Results"]
        TaskResults["Task-level scores"]
        AggResults["Aggregated metrics"]
        Summary["Summary report"]
    end
    
    DownloadData -->|provisions| ImageData
    DownloadData -->|provisions| VideoData
    DownloadData -->|provisions| DocData
    
    EvalScript -->|reads| ImageData
    EvalScript -->|reads| VideoData
    EvalScript -->|reads| DocData
    EvalScript -->|loads| LocalModel
    
    EvalScript -->|generates| TaskResults
    EvalScript -->|generates| AggResults
    EvalScript -->|generates| Summary
```

**Sources:** [README.md:437-456]()

### Reproducing Embedding Model Evaluation

The evaluation process consists of two main steps: downloading the evaluation datasets and running the evaluation script.

#### Step 1: Download Evaluation Data

```bash
bash data/evaluation/mmeb_v2/download_data.sh
```

This script downloads the complete MMEB-V2 benchmark suite, including all 78 datasets organized by modality and task type. The download process may take considerable time depending on network speed and dataset sizes.

**Sources:** [README.md:443-446]()

#### Step 2: Run Evaluation

```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh
```

Running the script without arguments displays the required parameters. The script will:
1. Load the specified model checkpoint
2. Process each dataset sequentially
3. Compute task-level metrics
4. Aggregate results by category and modality
5. Generate a summary report

The evaluation framework automatically handles:
- Multimodal input processing (text, images, videos)
- Batch processing for efficiency
- Metric computation for different task types
- Result aggregation across hierarchical levels

**Sources:** [README.md:448-452]()

### Reranker Model Evaluation

Evaluation infrastructure for reranker models is currently under development. The documentation will be updated when the evaluation scripts become available.

**Sources:** [README.md:454-456]()

---

## 5.4.1 Evaluation Data Setup

The `download_data.sh` script automates the process of fetching and organizing the MMEB-V2 benchmark datasets. Understanding the data structure and download process is essential for troubleshooting and custom evaluation setups.

### Data Download Process

The script performs the following operations:

1. **Dataset Fetching**: Downloads 78 individual datasets from their respective sources
2. **Directory Organization**: Creates a structured hierarchy by modality and task type
3. **Metadata Extraction**: Processes dataset manifests and evaluation configurations
4. **Validation**: Verifies dataset integrity and completeness

**Sources:** [README.md:443-446]()

### Expected Directory Structure

After successful execution, the evaluation data is organized as follows:

```
data/evaluation/mmeb_v2/
├── image/
│   ├── classification/     # 10 datasets
│   ├── question_answering/ # 10 datasets
│   ├── retrieval/          # 12 datasets
│   └── grounding/          # 4 datasets
├── video/
│   ├── classification/     # 5 datasets
│   ├── question_answering/ # 5 datasets
│   ├── retrieval/          # 5 datasets
│   └── moment_retrieval/   # 3 datasets
└── visdoc/
    ├── vidore_v1/          # 10 datasets
    ├── vidore_v2/          # 4 datasets
    ├── visrag/             # 6 datasets
    └── ood/                # 4 datasets
```

Each dataset directory contains:
- Input files (images, videos, or visual documents)
- Query and document text files
- Ground truth annotations
- Evaluation configuration files

**Sources:** [README.md:389-404](), [README.md:443-446]()

### Troubleshooting Data Download

Common issues and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| **Incomplete downloads** | Network interruption | Re-run the script; it will skip completed datasets |
| **Permission errors** | Insufficient write access | Ensure write permissions for `data/evaluation/` directory |
| **Disk space** | Large dataset sizes | Ensure sufficient disk space (multiple GB required) |
| **Connectivity failures** | Source unavailable | Check network connection and retry later |

The evaluation framework is designed to gracefully handle partial downloads, allowing you to resume interrupted data provisioning without re-downloading completed datasets.

**Sources:** [README.md:443-446]()

### Data Requirements

| Modality | Dataset Count | Approximate Size | Required For |
|----------|--------------|------------------|--------------|
| Image | 36 | Varies by dataset | Image task evaluation |
| Video | 18 | Larger datasets | Video task evaluation |
| VisDoc | 24 | Varies by dataset | Visual document evaluation |
| **Total** | **78** | **Multiple GB** | **Complete MMEB-V2** |

Ensure adequate storage and bandwidth before initiating the download process. For partial evaluation, individual datasets can be downloaded selectively by modifying the download script.

**Sources:** [README.md:389-404](), [README.md:443-446]()

---

# Page: Benchmark Overview

# Benchmark Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the evaluation benchmarks used to assess the performance of Qwen3-VL-Embedding and Qwen3-VL-Reranker models. It introduces the four primary benchmark suites—MMEB-V2, MMTEB, JinaVDR, and ViDoRe—detailing their composition, task categories, and dataset counts. For detailed evaluation procedures and scripts, see [Running Evaluations](#5.4). For performance metrics and comparative results, see [Performance Results](#5.3).

## Benchmark Ecosystem

The evaluation framework encompasses multiple complementary benchmarks that assess different aspects of multimodal retrieval and ranking capabilities. Together, these benchmarks provide comprehensive coverage across modalities (text, images, videos, documents), task types (classification, retrieval, question answering), and domains.

```mermaid
graph TB
    subgraph Benchmarks["Evaluation Benchmarks"]
        MMEBV2["MMEB-V2<br/>78 datasets<br/>Multimodal Focus"]
        MMTEB["MMTEB<br/>9 task categories<br/>Text Focus"]
        JinaVDR["JinaVDR<br/>Visual Document Retrieval"]
        ViDoRe["ViDoRe v3<br/>Visual Document Retrieval"]
    end
    
    subgraph Models["Evaluated Models"]
        Embed2B["Qwen3-VL-Embedding-2B"]
        Embed8B["Qwen3-VL-Embedding-8B"]
        Rerank2B["Qwen3-VL-Reranker-2B"]
        Rerank8B["Qwen3-VL-Reranker-8B"]
    end
    
    subgraph Infrastructure["Evaluation Infrastructure"]
        DownloadScript["data/evaluation/mmeb_v2/download_data.sh"]
        EvalScript["scripts/evaluation/mmeb_v2/eval_embedding.sh"]
    end
    
    MMEBV2 -.->|"evaluates"| Embed2B
    MMEBV2 -.->|"evaluates"| Embed8B
    MMEBV2 -.->|"evaluates retrieval"| Rerank2B
    MMEBV2 -.->|"evaluates retrieval"| Rerank8B
    
    MMTEB -.->|"evaluates"| Embed2B
    MMTEB -.->|"evaluates"| Embed8B
    
    JinaVDR -.->|"evaluates"| Rerank2B
    JinaVDR -.->|"evaluates"| Rerank8B
    
    ViDoRe -.->|"evaluates"| Rerank2B
    ViDoRe -.->|"evaluates"| Rerank8B
    
    DownloadScript -.->|"provisions"| MMEBV2
    EvalScript -.->|"runs"| MMEBV2
```

**Sources:** [README.md:387-436]()

## MMEB-V2: Multimodal Embedding Benchmark

MMEB-V2 (Multimodal Embedding Benchmark Version 2) is the primary evaluation framework for assessing multimodal embedding quality. It comprises **78 datasets** organized across three modality categories: image tasks, video tasks, and visual document tasks.

### Dataset Composition

```mermaid
graph TB
    MMEBV2["MMEB-V2<br/>78 Total Datasets"]
    
    subgraph ImageTasks["Image Tasks: 36 Datasets"]
        ImgCLS["Classification<br/>10 datasets"]
        ImgQA["Question Answering<br/>10 datasets"]
        ImgRET["Retrieval<br/>12 datasets"]
        ImgGD["Grounding<br/>4 datasets"]
    end
    
    subgraph VideoTasks["Video Tasks: 18 Datasets"]
        VidCLS["Classification<br/>5 datasets"]
        VidQA["Question Answering<br/>5 datasets"]
        VidRET["Retrieval<br/>5 datasets"]
        VidMRET["Moment Retrieval<br/>3 datasets"]
    end
    
    subgraph VisDocTasks["Visual Document Tasks: 24 Datasets"]
        VDRv1["ViDoRe v1<br/>10 datasets"]
        VDRv2["ViDoRe v2<br/>4 datasets"]
        VR["VisRAG<br/>6 datasets"]
        OOD["Out-of-Distribution<br/>4 datasets"]
    end
    
    MMEBV2 --> ImageTasks
    MMEBV2 --> VideoTasks
    MMEBV2 --> VisDocTasks
    
    ImageTasks --> ImgCLS
    ImageTasks --> ImgQA
    ImageTasks --> ImgRET
    ImageTasks --> ImgGD
    
    VideoTasks --> VidCLS
    VideoTasks --> VidQA
    VideoTasks --> VidRET
    VideoTasks --> VidMRET
    
    VisDocTasks --> VDRv1
    VisDocTasks --> VDRv2
    VisDocTasks --> VR
    VisDocTasks --> OOD
```

**Sources:** [README.md:387-404]()

### Task Type Distribution

| Modality Category | Task Types | Dataset Count | Description |
|-------------------|------------|---------------|-------------|
| **Image** | Classification (CLS) | 10 | Image categorization tasks |
| | Question Answering (QA) | 10 | Visual question answering on images |
| | Retrieval (RET) | 12 | Image-text and image-image retrieval |
| | Grounding (GD) | 4 | Visual grounding and localization |
| | **Subtotal** | **36** | |
| **Video** | Classification (CLS) | 5 | Video categorization tasks |
| | Question Answering (QA) | 5 | Visual question answering on videos |
| | Retrieval (RET) | 5 | Video-text retrieval |
| | Moment Retrieval (MRET) | 3 | Temporal moment localization |
| | **Subtotal** | **18** | |
| **Visual Document** | ViDoRe v1 (VDRv1) | 10 | Visual document retrieval v1 |
| | ViDoRe v2 (VDRv2) | 4 | Visual document retrieval v2 |
| | VisRAG (VR) | 6 | Visual retrieval-augmented generation |
| | Out-of-Distribution (OOD) | 4 | Generalization assessment |
| | **Subtotal** | **24** | |
| **Total** | | **78** | |

MMEB-V2 evaluates both embedding models across all tasks and reranker models specifically on retrieval tasks. The benchmark provides comprehensive coverage of multimodal understanding capabilities across diverse scenarios.

**Sources:** [README.md:387-404]()

## MMTEB: Massive Multilingual Text Embedding Benchmark

MMTEB (Massive Multilingual Text Embedding Benchmark) focuses on text-centric embedding evaluation across **9 task categories**. While primarily text-oriented, it provides crucial baseline assessment of the models' textual understanding capabilities, which are essential for multimodal retrieval systems.

### Task Categories

| Task Category | Abbreviation | Description |
|---------------|--------------|-------------|
| **Bitext Mining** | BitxtMining | Cross-lingual sentence alignment and retrieval |
| **Classification** | Class. | Text categorization tasks |
| **Clustering** | Clust. | Unsupervised grouping of semantically similar texts |
| **Instruction Retrieval** | Inst. Retri. | Retrieving instructions based on task descriptions |
| **Multiple Classification** | Multi. Class. | Multi-label and multi-class categorization |
| **Pair Classification** | Pair. Class. | Binary classification of text pairs (e.g., entailment) |
| **Reranking** | Rerank | Reordering candidate documents by relevance |
| **Retrieval** | Retri. | Information retrieval tasks |
| **Semantic Textual Similarity** | STS | Computing similarity scores between text pairs |

MMTEB results provide insight into how well the multimodal models retain strong text embedding capabilities compared to text-only models like Qwen3-Embedding.

**Sources:** [README.md:406-424]()

## Visual Document Retrieval Benchmarks

Two specialized benchmarks focus exclusively on visual document understanding and retrieval:

### JinaVDR

JinaVDR (Jina Visual Document Retrieval) is a benchmark suite specifically designed for evaluating retrieval performance on visual documents such as PDFs, scanned documents, and structured layouts. This benchmark assesses the models' ability to understand document structure, layout, and content.

### ViDoRe v3

ViDoRe v3 (Visual Document Retrieval version 3) represents the latest iteration of visual document retrieval benchmarks. It emphasizes challenging retrieval scenarios with complex document layouts, multi-page documents, and diverse document types.

Both benchmarks are used primarily for evaluating reranker models, as precise document relevance scoring is critical for document retrieval applications.

**Sources:** [README.md:428-436]()

## Benchmark Usage Matrix

The following table summarizes which models are evaluated on which benchmarks:

| Benchmark | Embedding 2B | Embedding 8B | Reranker 2B | Reranker 8B | Model Type Evaluated |
|-----------|--------------|--------------|-------------|-------------|----------------------|
| **MMEB-V2** (All Tasks) | ✅ | ✅ | ❌ | ❌ | Embedding models only |
| **MMEB-V2** (Retrieval Tasks) | ✅ | ✅ | ✅ | ✅ | Both embedding and reranking |
| **MMTEB** | ✅ | ✅ | ❌ | ❌ | Embedding models only |
| **JinaVDR** | ✅ (baseline) | ✅ (baseline) | ✅ | ✅ | Primarily reranking models |
| **ViDoRe v3** | ✅ (baseline) | ✅ (baseline) | ✅ | ✅ | Primarily reranking models |

**Note:** Embedding models serve as baselines for visual document retrieval benchmarks, while reranker models are the primary focus of evaluation on JinaVDR and ViDoRe v3.

**Sources:** [README.md:387-436]()

## Evaluation Infrastructure

The repository provides automated infrastructure for benchmark evaluation:

```mermaid
graph LR
    subgraph DataAcquisition["Data Acquisition"]
        DownloadScript["data/evaluation/mmeb_v2/<br/>download_data.sh"]
        DataDir["data/evaluation/mmeb_v2/<br/>downloaded datasets"]
    end
    
    subgraph EvaluationExecution["Evaluation Execution"]
        EvalScript["scripts/evaluation/mmeb_v2/<br/>eval_embedding.sh"]
        ResultsCollection["Automated results<br/>collection and aggregation"]
    end
    
    subgraph Models["Model Checkpoints"]
        LocalModels["./models/<br/>Qwen3-VL-Embedding-*"]
    end
    
    DownloadScript -->|"provisions"| DataDir
    DataDir -->|"provides"| EvalScript
    LocalModels -->|"loads"| EvalScript
    EvalScript -->|"generates"| ResultsCollection
```

### Key Infrastructure Components

- **`data/evaluation/mmeb_v2/download_data.sh`**: Automated script to download all 78 MMEB-V2 datasets
- **`scripts/evaluation/mmeb_v2/eval_embedding.sh`**: Evaluation script for running MMEB-V2 benchmark on embedding models

The evaluation infrastructure is based on the [VLM2Vec](https://github.com/TIGER-AI-Lab/VLM2Vec) framework, ensuring reproducibility and compatibility with the broader multimodal evaluation ecosystem.

**Sources:** [README.md:441-452]()

## Benchmark Comparison Summary

| Benchmark | Total Datasets/Categories | Primary Focus | Modalities Covered | Target Models |
|-----------|---------------------------|---------------|--------------------|---------------|
| **MMEB-V2** | 78 datasets | Comprehensive multimodal evaluation | Images, Videos, Visual Documents | Embedding, Reranker (retrieval only) |
| **MMTEB** | 9 task categories | Text embedding quality | Text only | Embedding only |
| **JinaVDR** | Multiple datasets | Visual document retrieval | Visual Documents | Reranker (primary), Embedding (baseline) |
| **ViDoRe v3** | Multiple datasets | Visual document retrieval | Visual Documents | Reranker (primary), Embedding (baseline) |

Together, these benchmarks provide comprehensive evaluation coverage spanning **87+ distinct evaluation scenarios** across text, images, videos, and documents.

**Sources:** [README.md:387-436]()

---

# Page: MMEB-V2 Evaluation Framework

# MMEB-V2 Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [scripts/evaluation/mmeb_v2/eval_embedding.sh](scripts/evaluation/mmeb_v2/eval_embedding.sh)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)
- [src/evaluation/mmeb_v2/models.py](src/evaluation/mmeb_v2/models.py)

</details>



## Overview

This page documents the architecture and design of the MMEB-V2 evaluation system, a distributed evaluation framework for benchmarking multimodal embedding models. The framework evaluates models across 78 datasets spanning image, video, and visual document modalities using PyTorch Distributed Data Parallel (DDP) for efficient multi-GPU and multi-node processing.

The evaluation system is built on the VLM2Vec framework and provides automated pipeline execution, result caching, and metric aggregation. It supports both single-node and multi-node distributed evaluation with automatic dataset partitioning and result gathering.

For benchmark dataset details, see [Dataset Loaders](#5.2.2). For performance results, see [Performance Results](#5.3). For execution instructions, see [Running Evaluations](#5.4).

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:1-12](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:1-152](), [README.md:378-393]()

---
</thinking>

## System Architecture

The MMEB-V2 evaluation framework consists of distributed orchestration scripts, a Python evaluation module with DDP support, pluggable dataset loaders, and metric calculation utilities.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Orchestration Layer"
        EvalShell["eval_embedding.sh<br/>Multi-node launcher"]
        TorchRun["torchrun<br/>Process spawning"]
    end
    
    subgraph "Evaluation Module"
        MainFunc["main()<br/>eval_embedding.py"]
        EncodeFunc["encode_embeddings()<br/>DDP-aware encoding"]
        ModelWrapper["MMEBEmbeddingModel<br/>Model interface"]
    end
    
    subgraph "Data Pipeline"
        DatasetRegistry["AutoEvalPairDataset<br/>Registry pattern"]
        Collator["MultimodalEvalDataCollator<br/>Batch preparation"]
        DataLoader["PyTorch DataLoader<br/>Multi-worker loading"]
    end
    
    subgraph "Distributed Processing"
        DDPBarrier["dist.barrier()<br/>Synchronization"]
        AllGather["dist.all_gather()<br/>Result collection"]
        SplitDataset["split_dataset_by_node()<br/>Data partitioning"]
    end
    
    subgraph "Storage & Metrics"
        EmbedCache["Embeddings<br/>pickle files"]
        ScoreCache["Scores<br/>JSON files"]
        MetricsCalc["RankingMetrics<br/>NDCG, MAP, MRR"]
    end
    
    EvalShell --> TorchRun
    TorchRun --> MainFunc
    MainFunc --> ModelWrapper
    MainFunc --> DatasetRegistry
    
    DatasetRegistry --> Collator
    Collator --> DataLoader
    DataLoader --> EncodeFunc
    
    EncodeFunc --> DDPBarrier
    EncodeFunc --> AllGather
    MainFunc --> SplitDataset
    
    ModelWrapper --> EncodeFunc
    EncodeFunc --> EmbedCache
    EmbedCache --> MetricsCalc
    MetricsCalc --> ScoreCache
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-389](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:101-127]()

---

## Distributed Evaluation Architecture

The framework uses PyTorch DDP with NCCL backend for distributed evaluation across multiple GPUs and nodes. The shell script orchestrates torchrun, while the Python module handles DDP initialization and synchronization.

### Multi-Node Configuration

The evaluation script supports distributed execution through environment variables:

| Variable | Purpose | Default | Configuration Location |
|----------|---------|---------|------------------------|
| `MASTER_ADDR` | Address of master node | `localhost` | [scripts/evaluation/mmeb_v2/eval_embedding.sh:16]() |
| `MASTER_PORT` | Communication port | `2277` | [scripts/evaluation/mmeb_v2/eval_embedding.sh:17]() |
| `RANK` | Node rank (0 for master) | `0` | [scripts/evaluation/mmeb_v2/eval_embedding.sh:18]() |
| `WORLD_SIZE` | Total number of nodes | `1` | [scripts/evaluation/mmeb_v2/eval_embedding.sh:19]() |
| `LOCAL_RANK` | GPU rank within node | Set by torchrun | [src/evaluation/mmeb_v2/eval_embedding.py:51]() |

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:14-26](), [src/evaluation/mmeb_v2/eval_embedding.py:108-120]()

### DDP Initialization Flow

```mermaid
graph TB
    subgraph "Shell Script Orchestration"
        ParseEnv["Parse Environment<br/>MASTER_ADDR, MASTER_PORT<br/>RANK, WORLD_SIZE"]
        DetectGPU["Detect GPUs<br/>CUDA_VISIBLE_DEVICES"]
        LaunchTorch["Launch torchrun<br/>--nproc_per_node<br/>--nnodes<br/>--node_rank"]
    end
    
    subgraph "Python Module Initialization"
        SetDevice["Set CUDA device<br/>torch.cuda.set_device(local_rank)"]
        InitDDP["Initialize DDP<br/>dist.init_process_group<br/>backend='nccl'"]
        GetRankInfo["Get rank info<br/>dist.get_rank()<br/>dist.get_world_size()"]
    end
    
    subgraph "Model Loading Strategy"
        Rank0Load["Rank 0: Load model<br/>Download if needed"]
        Barrier1["dist.barrier()<br/>Wait for download"]
        OtherRankLoad["Other ranks: Load from cache<br/>Staggered timing"]
    end
    
    ParseEnv --> DetectGPU
    DetectGPU --> LaunchTorch
    LaunchTorch --> SetDevice
    SetDevice --> InitDDP
    InitDDP --> GetRankInfo
    
    GetRankInfo --> Rank0Load
    Rank0Load --> Barrier1
    Barrier1 --> OtherRankLoad
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:101-117](), [src/evaluation/mmeb_v2/eval_embedding.py:108-158]()

### Dataset Partitioning

The framework pads datasets to be evenly divisible by world size before splitting to ensure balanced workload:

```mermaid
graph LR
    FullDataset["Full Dataset<br/>N samples"]
    
    subgraph "Padding Logic"
        CheckDiv["Check divisibility<br/>N % world_size == 0?"]
        CalcPad["Calculate padding<br/>world_size - (N % world_size)"]
        PadDataset["Pad with duplicates<br/>padding_data = dataset.select()"]
    end
    
    subgraph "Distribution"
        SplitByNode["split_dataset_by_node()<br/>Partition by rank"]
        LocalDataset["Local Dataset Shard<br/>Per-rank subset"]
    end
    
    FullDataset --> CheckDiv
    CheckDiv -->|"No"| CalcPad
    CalcPad --> PadDataset
    CheckDiv -->|"Yes"| SplitByNode
    PadDataset --> SplitByNode
    SplitByNode --> LocalDataset
```

**Code Implementation:**
- Padding function: [src/evaluation/mmeb_v2/eval_embedding.py:26-36]()
- Application: [src/evaluation/mmeb_v2/eval_embedding.py:190-196]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:26-36](), [src/evaluation/mmeb_v2/eval_embedding.py:190-196]()

---

## Core Components

### MMEBEmbeddingModel Wrapper

The `MMEBEmbeddingModel` class provides a unified interface for embedding generation during evaluation. It wraps the underlying model and provides standardized methods for encoding and similarity computation.

**Key Methods:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `load()` | Static method to instantiate model with configuration | `MMEBEmbeddingModel` |
| `encode_input()` | Generate embeddings for batch inputs | `torch.Tensor [Batch, Dim]` |
| `compute_similarity()` | Calculate similarity between query and candidate embeddings | `torch.Tensor [Nq, Nc]` |

**Usage in evaluation:**
- Model loading: [src/evaluation/mmeb_v2/eval_embedding.py:133-155]()
- Encoding: [src/evaluation/mmeb_v2/eval_embedding.py:70]()
- Similarity computation: [src/evaluation/mmeb_v2/eval_embedding.py:317]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:22](), [src/evaluation/mmeb_v2/eval_embedding.py:133-155]()

### Data Loading Pipeline

The data pipeline uses a registry pattern for dataset instantiation and a custom collator for multimodal batching:

```mermaid
graph LR
    subgraph "Dataset Instantiation"
        Config["YAML Config<br/>dataset_config"]
        Registry["AutoEvalPairDataset<br/>instantiate()"]
        QryDataset["Query Dataset<br/>full_eval_qry_dataset"]
        CandDataset["Candidate Dataset<br/>generate_cand_dataset()"]
    end
    
    subgraph "Collation"
        Collator["MultimodalEvalDataCollator<br/>encode_side='qry'/'cand'"]
        BatchInputs["Batched Inputs<br/>+ Metadata"]
    end
    
    subgraph "Loading"
        DataLoader["PyTorch DataLoader<br/>num_workers<br/>pin_memory"]
        BatchIterator["Batch Iterator<br/>for training loop"]
    end
    
    Config --> Registry
    Registry --> QryDataset
    QryDataset --> CandDataset
    
    QryDataset --> Collator
    CandDataset --> Collator
    
    Collator --> DataLoader
    DataLoader --> BatchIterator
```

**Code References:**
- Dataset instantiation: [src/evaluation/mmeb_v2/eval_embedding.py:183-186]()
- Collator creation: [src/evaluation/mmeb_v2/eval_embedding.py:207](), [src/evaluation/mmeb_v2/eval_embedding.py:243]()
- DataLoader setup: [src/evaluation/mmeb_v2/eval_embedding.py:208-215](), [src/evaluation/mmeb_v2/eval_embedding.py:244-251]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:23-24](), [src/evaluation/mmeb_v2/eval_embedding.py:183-215]()

### Metrics Calculation

The `RankingMetrics` class computes standard information retrieval metrics:

**Supported Metrics:**

| Metric | Abbreviation | Description |
|--------|--------------|-------------|
| Hit Rate | `hit` | Presence of relevant items in top-K |
| Normalized DCG | `ndcg` | Discounted cumulative gain normalized by ideal ranking |
| Precision | `precision` | Fraction of retrieved items that are relevant |
| Recall | `recall` | Fraction of relevant items that are retrieved |
| F1 Score | `f1` | Harmonic mean of precision and recall |
| Mean Average Precision | `map` | Mean of average precision across queries |
| Mean Reciprocal Rank | `mrr` | Average of reciprocal ranks of first relevant item |

**Configuration and Usage:**
- Metric specification: [src/evaluation/mmeb_v2/eval_embedding.py:367]()
- Evaluation: [src/evaluation/mmeb_v2/eval_embedding.py:368-369]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:21](), [src/evaluation/mmeb_v2/eval_embedding.py:367-369]()

---

## Evaluation Pipeline

The evaluation process consists of three main stages: query encoding, candidate encoding, and similarity-based ranking with metric computation.

### End-to-End Evaluation Flow

```mermaid
graph TB
    subgraph "Stage 1: Query Encoding"
        LoadQry["Load Query Dataset<br/>AutoEvalPairDataset"]
        PartitionQry["Partition by rank<br/>split_dataset_by_node()"]
        EncodeQry["Encode queries<br/>encode_embeddings()"]
        GatherQry["Gather results<br/>dist.all_gather()"]
        CacheQry["Cache embeddings<br/>pickle.dump()"]
    end
    
    subgraph "Stage 2: Candidate Encoding"
        GenCand["Generate candidates<br/>generate_cand_dataset()"]
        PartitionCand["Partition by rank<br/>split_dataset_by_node()"]
        EncodeCand["Encode candidates<br/>encode_embeddings()"]
        GatherCand["Gather results<br/>dist.all_gather()"]
        CacheCand["Cache as dict<br/>{'{'}cand_id: embed{'}'}"]
    end
    
    subgraph "Stage 3: Ranking & Metrics"
        LoadCache["Load cached embeddings<br/>pickle.load()"]
        ComputeSim["Compute similarity<br/>model.compute_similarity()"]
        RankResults["Sort by score<br/>torch.sort(descending=True)"]
        CalcMetrics["Calculate metrics<br/>RankingMetrics.evaluate()"]
        SaveResults["Save scores & predictions<br/>JSON + JSONL"]
    end
    
    LoadQry --> PartitionQry
    PartitionQry --> EncodeQry
    EncodeQry --> GatherQry
    GatherQry --> CacheQry
    
    GenCand --> PartitionCand
    PartitionCand --> EncodeCand
    EncodeCand --> GatherCand
    GatherCand --> CacheCand
    
    CacheQry --> LoadCache
    CacheCand --> LoadCache
    LoadCache --> ComputeSim
    ComputeSim --> RankResults
    RankResults --> CalcMetrics
    CalcMetrics --> SaveResults
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:162-385]()

### Encoding Function with DDP Support

The `encode_embeddings()` function handles distributed embedding generation with automatic gathering:

**Function Signature:**
```python
@torch.no_grad()
def encode_embeddings(
    model: MMEBEmbeddingModel,
    loader: DataLoader,
    encode_side: str,  # 'qry' or 'cand'
    full_dataset_len: int,
    description: str = "Encoding"
) -> tuple[np.ndarray, list]
```

**Processing Steps:**

1. **Local encoding** - Each rank processes its data shard ([src/evaluation/mmeb_v2/eval_embedding.py:68-79]())
2. **Gather tensors** - Collect embeddings from all ranks ([src/evaluation/mmeb_v2/eval_embedding.py:88-90]())
3. **Gather metadata** - Collect ground truth info ([src/evaluation/mmeb_v2/eval_embedding.py:92-94]())
4. **Truncate padding** - Remove padding to match original dataset size ([src/evaluation/mmeb_v2/eval_embedding.py:101]())
5. **Return on rank 0** - Only master rank returns results ([src/evaluation/mmeb_v2/eval_embedding.py:96-103]())

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-106]()

### Similarity Computation Modes

The framework supports two ranking modes based on task type:

#### Global Retrieval Mode

For tasks with large corpora where all queries rank against all candidates:

```mermaid
graph LR
    QueryEmbed["Query Embeddings<br/>Tensor [Nq, D]"]
    CandEmbed["Candidate Embeddings<br/>Tensor [Nc, D]"]
    
    subgraph "Matrix Multiplication"
        SimMatrix["Similarity Matrix<br/>model.compute_similarity()<br/>[Nq, Nc]"]
        SortAll["Sort all candidates<br/>torch.sort(dim=1)"]
    end
    
    RankedList["Ranked Candidate List<br/>Per query"]
    
    QueryEmbed --> SimMatrix
    CandEmbed --> SimMatrix
    SimMatrix --> SortAll
    SortAll --> RankedList
```

**Configuration:** Set `eval_type: "global"` in dataset YAML

**Code:** [src/evaluation/mmeb_v2/eval_embedding.py:308-337]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:308-337]()

#### Local Ranking Mode

For tasks with per-query candidate sets (e.g., multiple choice):

```mermaid
graph LR
    SingleQry["Single Query<br/>Tensor [1, D]"]
    QryCands["Query-specific Candidates<br/>Tensor [K, D]"]
    
    subgraph "Per-Query Processing"
        SimVec["Similarity Vector<br/>[1, K]"]
        SortLocal["Sort local candidates<br/>torch.sort()"]
    end
    
    LocalRank["Local Ranked List<br/>K items"]
    
    SingleQry --> SimVec
    QryCands --> SimVec
    SimVec --> SortLocal
    SortLocal --> LocalRank
```

**Configuration:** Set `eval_type: "local"` or omit (default)

**Code:** [src/evaluation/mmeb_v2/eval_embedding.py:339-364]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:339-364]()

---

## Caching and Result Management

The framework implements a comprehensive caching system to avoid redundant computation and enable incremental evaluation.

### Cache Structure

```mermaid
graph TB
    OutputDir["Output Directory<br/>encode_output_path"]
    
    subgraph "Per-Dataset Caches"
        QryEmbed["Query Embeddings<br/>{dataset_name}_qry<br/>pickle: np.ndarray"]
        CandEmbed["Candidate Embeddings<br/>{dataset_name}_tgt<br/>pickle: dict{'{'}id: embed{'}'}"]
        DataInfo["Dataset Info<br/>{dataset_name}_info.jsonl<br/>JSON Lines: metadata"]
        Scores["Evaluation Scores<br/>{dataset_name}_score.json<br/>JSON: metrics"]
        Preds["Predictions<br/>{dataset_name}_pred.jsonl<br/>JSON Lines: rankings"]
    end
    
    OutputDir --> QryEmbed
    OutputDir --> CandEmbed
    OutputDir --> DataInfo
    OutputDir --> Scores
    OutputDir --> Preds
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:169-172](), [src/evaluation/mmeb_v2/eval_embedding.py:276-277]()

### Cache File Formats

| File Type | Format | Content | Purpose |
|-----------|--------|---------|---------|
| `*_qry` | Pickle (binary) | `np.ndarray [Nq, D]` | Query embeddings for fast loading |
| `*_tgt` | Pickle (binary) | `dict {id: np.ndarray [D]}` | Candidate embeddings indexed by ID |
| `*_info.jsonl` | JSON Lines (UTF-8) | Ground truth labels and metadata | Query-level annotations |
| `*_score.json` | JSON | Metric values and counts | Aggregated evaluation results |
| `*_pred.jsonl` | JSON Lines (UTF-8) | Ranked candidate lists | Detailed predictions per query |

**Key Implementation Details:**

- **Query embeddings** stored as numpy arrays for direct similarity computation ([src/evaluation/mmeb_v2/eval_embedding.py:227-228]())
- **Candidate embeddings** stored as dictionary for efficient lookup by ID ([src/evaluation/mmeb_v2/eval_embedding.py:264-268]())
- **UTF-8 encoding** explicitly specified for JSONL files to handle non-ASCII characters ([src/evaluation/mmeb_v2/eval_embedding.py:231-233](), [src/evaluation/mmeb_v2/eval_embedding.py:300]())

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:224-270](), [src/evaluation/mmeb_v2/eval_embedding.py:276-382]()

### Cache Validation and Recomputation

The framework checks cache validity before recomputing results:

```mermaid
graph TB
    CheckQry["Check query cache<br/>os.path.exists(*_qry)"]
    CheckCand["Check candidate cache<br/>os.path.exists(*_tgt)"]
    CheckScore["Check score cache<br/>os.path.exists(*_score.json)"]
    
    subgraph "Validation"
        LoadScore["Load score file<br/>json.load()"]
        CheckKey["Check 'num_pred' key<br/>Validity indicator"]
    end
    
    subgraph "Decision"
        UseCache["Use cached results<br/>Skip computation"]
        Recompute["Recompute<br/>Cache corrupted or missing"]
    end
    
    CheckQry --> |"Missing"| Recompute
    CheckCand --> |"Missing"| Recompute
    CheckScore --> |"Missing"| Recompute
    CheckScore --> |"Exists"| LoadScore
    LoadScore --> CheckKey
    CheckKey --> |"Valid"| UseCache
    CheckKey --> |"Invalid"| Recompute
```

**Code:** [src/evaluation/mmeb_v2/eval_embedding.py:280-292]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:173-174](), [src/evaluation/mmeb_v2/eval_embedding.py:280-292]()

---

## Multi-Modality Support

The evaluation framework processes image, video, and visual document modalities through a unified pipeline with modality-specific dataset configurations.

### Modality Processing Architecture

```mermaid
graph TB
    subgraph "Shell Script Loop"
        ModalityList["MODALITIES array<br/>['image', 'video', 'visdoc']"]
        IterateModal["Iterate modalities<br/>for MODALITY in MODALITIES"]
    end
    
    subgraph "Per-Modality Execution"
        LoadConfig["Load YAML Config<br/>scripts/evaluation/mmeb_v2/<br/>{modality}.yaml"]
        SetOutput["Set output path<br/>results/evaluation/mmeb_v2/<br/>{model}/{modality}/"]
        RunEval["Execute torchrun<br/>eval_embedding.py"]
    end
    
    subgraph "Python Evaluation"
        ParseYAML["Parse dataset configs<br/>yaml.safe_load()"]
        DatasetLoop["Iterate datasets<br/>for dataset_name, config"]
        EvalDataset["Evaluate dataset<br/>encode + rank + metrics"]
    end
    
    ModalityList --> IterateModal
    IterateModal --> LoadConfig
    LoadConfig --> SetOutput
    SetOutput --> RunEval
    
    RunEval --> ParseYAML
    ParseYAML --> DatasetLoop
    DatasetLoop --> EvalDataset
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:69-127](), [src/evaluation/mmeb_v2/eval_embedding.py:159-203]()

### Dataset Configuration Structure

Each modality has a separate YAML configuration file specifying dataset paths and parameters:

**Configuration Files:**
- Image tasks: `scripts/evaluation/mmeb_v2/image.yaml`
- Video tasks: `scripts/evaluation/mmeb_v2/video.yaml`
- Visual document tasks: `scripts/evaluation/mmeb_v2/visdoc.yaml`

**YAML Structure:**
```yaml
dataset_name:
  image_root: path/to/images  # Optional: image data directory
  video_root: path/to/videos  # Optional: video data directory
  frame_root: path/to/frames  # Optional: pre-extracted frames
  data_path: path/to/annotations  # Required: annotation file
  eval_type: global  # or local: ranking mode
  metrics:  # List of metrics to compute
    - hit
    - ndcg
    - precision
    - recall
```

**Path Resolution:** If `data_basedir` is provided, all relative paths are joined with the base directory ([src/evaluation/mmeb_v2/eval_embedding.py:177-180]())

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:86-87](), [src/evaluation/mmeb_v2/eval_embedding.py:159-180]()

### Result Aggregation

After completing all modality evaluations, the master node aggregates results:

```mermaid
graph LR
    subgraph "Individual Results"
        ImageScores["Image Scores<br/>image/ directory"]
        VideoScores["Video Scores<br/>video/ directory"]
        VisdocScores["VisDoc Scores<br/>visdoc/ directory"]
    end
    
    subgraph "Aggregation"
        GatherScript["gather_results.py<br/>Python module"]
        ParseAll["Parse all *_score.json<br/>Collect metrics"]
    end
    
    subgraph "Output"
        Combined["Combined Results<br/>Modality averages<br/>Overall score"]
    end
    
    ImageScores --> GatherScript
    VideoScores --> GatherScript
    VisdocScores --> GatherScript
    
    GatherScript --> ParseAll
    ParseAll --> Combined
```

**Execution:** Only runs on rank 0 (master node)

**Command:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:140-142]()

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:129-149]()

---

## Configuration Parameters

The evaluation framework accepts multiple argument classes for configuration:

### ModelArguments

Controls model loading and inference behavior:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `model_name_or_path` | str | Model checkpoint path or HF identifier | Required |
| `normalize` | bool | L2-normalize embeddings | `true` |
| `instruction` | str | Task instruction for embedding | `None` |

**Usage:** [src/evaluation/mmeb_v2/eval_embedding.py:133-139]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:19](), [src/evaluation/mmeb_v2/eval_embedding.py:122-126]()

### DataArguments

Specifies dataset paths and configuration:

| Parameter | Type | Purpose | Usage |
|-----------|------|---------|-------|
| `dataset_config` | str | Path to YAML configuration | [src/evaluation/mmeb_v2/eval_embedding.py:159]() |
| `encode_output_path` | str | Directory for cached embeddings | [src/evaluation/mmeb_v2/eval_embedding.py:127]() |
| `data_basedir` | str | Base directory for relative paths | [src/evaluation/mmeb_v2/eval_embedding.py:177]() |

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:19](), [src/evaluation/mmeb_v2/eval_embedding.py:122-126]()

### EvalArguments

Controls evaluation execution parameters:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `per_device_eval_batch_size` | int | Batch size per GPU | Set via CLI |
| `dataloader_num_workers` | int | DataLoader worker processes | System default |
| `device` | str | Computation device | `cuda` or `cpu` |

**Usage:** [src/evaluation/mmeb_v2/eval_embedding.py:158](), [src/evaluation/mmeb_v2/eval_embedding.py:210]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:19](), [src/evaluation/mmeb_v2/eval_embedding.py:122-126]()

---

## Performance Optimizations

The framework implements several optimizations for efficient distributed evaluation:

### Computation Optimizations

| Optimization | Implementation | Benefit |
|--------------|----------------|---------|
| **Mixed Precision** | `torch.autocast(dtype=torch.bfloat16)` | Reduced memory and faster computation |
| **GPU Acceleration** | Similarity computation on GPU | 10-100× faster than CPU |
| **Batch Processing** | DataLoader with configurable batch size | Amortized model overhead |
| **Pin Memory** | `pin_memory=True` in DataLoader | Faster CPU→GPU transfer |

**Code References:**
- Autocast: [src/evaluation/mmeb_v2/eval_embedding.py:69]()
- GPU similarity: [src/evaluation/mmeb_v2/eval_embedding.py:306-323]()
- DataLoader config: [src/evaluation/mmeb_v2/eval_embedding.py:208-215]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:69](), [src/evaluation/mmeb_v2/eval_embedding.py:208-215](), [src/evaluation/mmeb_v2/eval_embedding.py:306-323]()

### Distributed Optimizations

| Optimization | Implementation | Benefit |
|--------------|----------------|---------|
| **NCCL Backend** | `backend="nccl"` | Optimized GPU-to-GPU communication |
| **Staggered Loading** | `time.sleep(random.randint(2*rank, 3*rank))` | Avoid thundering herd on shared storage |
| **Dataset Padding** | Pad to divisible by world_size | Balanced workload distribution |
| **Result Caching** | Pickle embeddings, skip if exists | Avoid redundant computation |

**Code References:**
- NCCL: [src/evaluation/mmeb_v2/eval_embedding.py:112]()
- Staggered loading: [src/evaluation/mmeb_v2/eval_embedding.py:148]()
- Padding: [src/evaluation/mmeb_v2/eval_embedding.py:26-36]()
- Caching: [src/evaluation/mmeb_v2/eval_embedding.py:173-174]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:26-36](), [src/evaluation/mmeb_v2/eval_embedding.py:112](), [src/evaluation/mmeb_v2/eval_embedding.py:148](), [src/evaluation/mmeb_v2/eval_embedding.py:173-174]()

---

## Error Handling and Resilience

The framework includes robust error handling for production deployment:

### Failure Recovery Mechanisms

```mermaid
graph TB
    subgraph "Dataset Loading"
        TryLoad["Try load dataset<br/>AutoEvalPairDataset.instantiate()"]
        CatchError["Catch Exception<br/>traceback.print_exc()"]
        LogError["Log error message<br/>print_master()"]
        RaiseError["Re-raise exception<br/>Fail evaluation"]
    end
    
    subgraph "Cache Validation"
        CheckCache["Check cache files<br/>os.path.exists()"]
        TryParse["Try parse JSON<br/>json.load()"]
        CatchCorrupt["Catch Exception<br/>Cache corrupted"]
        Recompute["Recompute results<br/>Fresh evaluation"]
    end
    
    subgraph "Process Synchronization"
        Barrier["DDP Barriers<br/>dist.barrier()"]
        Timeout["NCCL timeout<br/>60 minutes"]
        RestartPolicy["torchrun restart<br/>--max_restarts=0"]
    end
    
    TryLoad --> |"Success"| Continue["Continue evaluation"]
    TryLoad --> |"Error"| CatchError
    CatchError --> LogError
    LogError --> RaiseError
    
    CheckCache --> |"Exists"| TryParse
    TryParse --> |"Success"| Use["Use cache"]
    TryParse --> |"Error"| CatchCorrupt
    CatchCorrupt --> Recompute
    
    Barrier --> |"Timeout"| Timeout
    Timeout --> RestartPolicy
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:197-202](), [src/evaluation/mmeb_v2/eval_embedding.py:280-292](), [src/evaluation/mmeb_v2/eval_embedding.py:112](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:107]()

### Synchronization Points

The framework uses barriers to ensure consistent state across ranks:

| Barrier Location | Purpose | Code Reference |
|------------------|---------|----------------|
| After model loading | Ensure all ranks have model before proceeding | [src/evaluation/mmeb_v2/eval_embedding.py:142-143]() |
| Before dataset loading | Synchronize before dataset access | [src/evaluation/mmeb_v2/eval_embedding.py:165-166]() |
| After query encoding | Wait for all ranks to finish query embeddings | [src/evaluation/mmeb_v2/eval_embedding.py:237-238]() |
| After candidate encoding | Wait for all ranks to finish candidate embeddings | [src/evaluation/mmeb_v2/eval_embedding.py:271-272]() |
| Before cleanup | Synchronize before destroying process group | [src/evaluation/mmeb_v2/eval_embedding.py:386-387]() |

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:142-143](), [src/evaluation/mmeb_v2/eval_embedding.py:165-166](), [src/evaluation/mmeb_v2/eval_embedding.py:237-238](), [src/evaluation/mmeb_v2/eval_embedding.py:271-272](), [src/evaluation/mmeb_v2/eval_embedding.py:386-387]()

---


## Dataset Composition

MMEB-V2 comprises 78 datasets distributed across three primary modalities: images, videos, and visual documents. The benchmark evaluates multimodal retrieval capabilities through diverse task types including classification, question answering, retrieval, grounding, and moment retrieval.

### Modality Distribution

```mermaid
graph TB
    MMEBV2["MMEB-V2<br/>78 Total Datasets"]
    
    subgraph Image["Image Modality<br/>36 Datasets"]
        ImgCLS["Classification<br/>10 datasets"]
        ImgQA["Question Answering<br/>10 datasets"]
        ImgRET["Retrieval<br/>12 datasets"]
        ImgGD["Grounding<br/>4 datasets"]
    end
    
    subgraph Video["Video Modality<br/>18 Datasets"]
        VidCLS["Classification<br/>5 datasets"]
        VidQA["Question Answering<br/>5 datasets"]
        VidRET["Retrieval<br/>5 datasets"]
        VidMRET["Moment Retrieval<br/>3 datasets"]
    end
    
    subgraph VisDoc["Visual Document Modality<br/>24 Datasets"]
        VDRv1["ViDoRe v1<br/>10 datasets"]
        VDRv2["ViDoRe v2<br/>4 datasets"]
        VR["VisRAG<br/>6 datasets"]
        OOD["Out-of-Distribution<br/>4 datasets"]
    end
    
    MMEBV2 --> Image
    MMEBV2 --> Video
    MMEBV2 --> VisDoc
    
    Image --> ImgCLS
    Image --> ImgQA
    Image --> ImgRET
    Image --> ImgGD
    
    Video --> VidCLS
    Video --> VidQA
    Video --> VidRET
    Video --> VidMRET
    
    VisDoc --> VDRv1
    VisDoc --> VDRv2
    VisDoc --> VR
    VisDoc --> OOD
```

**Sources:** [README.md:391-393]()

### Dataset Count Summary

| Modality | Task Categories | Total Datasets | Percentage |
|----------|----------------|----------------|------------|
| **Image** | CLS (10), QA (10), RET (12), GD (4) | 36 | 46.2% |
| **Video** | CLS (5), QA (5), RET (5), MRET (3) | 18 | 23.1% |
| **Visual Document** | VDRv1 (10), VDRv2 (4), VR (6), OOD (4) | 24 | 30.7% |
| **Total** | | **78** | 100% |

**Sources:** [README.md:391-393]()

---

## Task Type Definitions

MMEB-V2 evaluates models across five primary task types, each measuring different aspects of multimodal understanding and retrieval capabilities.

### Task Type Overview

```mermaid
graph LR
    subgraph Tasks["MMEB-V2 Task Types"]
        CLS["CLS<br/>Classification<br/>Category prediction"]
        QA["QA<br/>Question Answering<br/>Content understanding"]
        RET["RET<br/>Retrieval<br/>Similarity matching"]
        GD["GD<br/>Grounding<br/>Spatial localization"]
        MRET["MRET<br/>Moment Retrieval<br/>Temporal localization"]
    end
    
    subgraph Applications["Evaluation Focus"]
        Semantic["Semantic<br/>Understanding"]
        Spatial["Spatial<br/>Reasoning"]
        Temporal["Temporal<br/>Reasoning"]
        CrossModal["Cross-Modal<br/>Matching"]
    end
    
    CLS --> Semantic
    QA --> Semantic
    RET --> CrossModal
    GD --> Spatial
    MRET --> Temporal
```

**Sources:** [README.md:391-393]()

| Task Type | Abbreviation | Description | Modalities |
|-----------|--------------|-------------|------------|
| **Classification** | CLS | Categorize content into predefined classes | Image, Video |
| **Question Answering** | QA | Answer questions about visual content | Image, Video |
| **Retrieval** | RET | Find relevant content matching a query | Image, Video |
| **Grounding** | GD | Locate specific objects or regions in images | Image |
| **Moment Retrieval** | MRET | Identify temporal segments in videos matching a query | Video |

**Sources:** [README.md:391-393]()

---

## Image Tasks (36 Datasets)

The image modality comprises 36 datasets across four task types, evaluating models on static visual understanding and cross-modal retrieval.

### Image Task Distribution

```mermaid
graph TB
    ImageOverall["Image Tasks<br/>36 datasets<br/>Overall Score"]
    
    subgraph ImageBreakdown["Task Breakdown"]
        CLS10["Classification<br/>10 datasets<br/>Category assignment"]
        QA10["Question Answering<br/>10 datasets<br/>Visual reasoning"]
        RET12["Retrieval<br/>12 datasets<br/>Image-text matching"]
        GD4["Grounding<br/>4 datasets<br/>Object localization"]
    end
    
    ImageOverall --> CLS10
    ImageOverall --> QA10
    ImageOverall --> RET12
    ImageOverall --> GD4
    
    CLS10 -.->|Example| CIFAR["CIFAR-10<br/>Object categories"]
    QA10 -.->|Example| VQA["VQAv2<br/>Visual questions"]
    RET12 -.->|Example| COCO["MS COCO<br/>Image-text pairs"]
```

### Task Characteristics

| Task Type | Dataset Count | Evaluation Metric | Model Output |
|-----------|---------------|-------------------|--------------|
| **Classification** | 10 | Accuracy | Category label via embedding similarity |
| **Question Answering** | 10 | Accuracy | Answer via embedding similarity |
| **Retrieval** | 12 | Recall@K, nDCG | Ranked list via cosine similarity |
| **Grounding** | 4 | IoU, Accuracy | Spatial coordinates via embeddings |

**Sources:** [README.md:391-403](), [README.md:363-376]()

### Evaluation Process for Image Tasks

```mermaid
graph LR
    Input["Image Input<br/>+ Query/Label"]
    
    subgraph Embedding["Qwen3VLEmbedder"]
        Process["process()"]
        Extract["Extract [EOS]<br/>from last layer"]
    end
    
    subgraph Evaluation["Metric Calculation"]
        CLS_Metric["Classification:<br/>Cosine similarity<br/>to class prototypes"]
        QA_Metric["QA:<br/>Similarity to<br/>answer candidates"]
        RET_Metric["Retrieval:<br/>Recall@K, nDCG<br/>on ranked results"]
        GD_Metric["Grounding:<br/>IoU with<br/>ground truth"]
    end
    
    Output["Task-specific<br/>scores"]
    
    Input --> Process
    Process --> Extract
    Extract --> CLS_Metric
    Extract --> QA_Metric
    Extract --> RET_Metric
    Extract --> GD_Metric
    
    CLS_Metric --> Output
    QA_Metric --> Output
    RET_Metric --> Output
    GD_Metric --> Output
```

**Sources:** [README.md:149-178](), [README.md:363-376]()

---

## Video Tasks (18 Datasets)

The video modality comprises 18 datasets across four task types, evaluating temporal understanding and video-text cross-modal retrieval.

### Video Task Distribution

```mermaid
graph TB
    VideoOverall["Video Tasks<br/>18 datasets<br/>Overall Score"]
    
    subgraph VideoBreakdown["Task Breakdown"]
        VCLS5["Classification<br/>5 datasets<br/>Action/event recognition"]
        VQA5["Question Answering<br/>5 datasets<br/>Temporal reasoning"]
        VRET5["Retrieval<br/>5 datasets<br/>Video-text matching"]
        MRET3["Moment Retrieval<br/>3 datasets<br/>Temporal grounding"]
    end
    
    VideoOverall --> VCLS5
    VideoOverall --> VQA5
    VideoOverall --> VRET5
    VideoOverall --> MRET3
```

### Video Processing Configuration

Video inputs require specialized processing parameters to handle temporal information:

| Parameter | Purpose | Default Value | Configuration Location |
|-----------|---------|---------------|------------------------|
| `fps` | Frame sampling rate (frames per second) | 1.0 | [README.md:319-321](), [README.md:349]() |
| `max_frames` | Maximum frames to extract | 64 | [README.md:321](), [README.md:351]() |
| `total_pixels` | Maximum total pixels for video | 7,864,320 | [README.md:347]() |
| `num_frames` | Default frames for frame sequences | 64 | [README.md:350]() |

**Formula:** For a 16-frame video at 1280×768, each frame uses 983,040 pixels, staying within the `total_pixels` budget (multiplied by 2 in model).

**Sources:** [README.md:319-321](), [README.md:345-354]()

### Video Input Processing Flow

```mermaid
graph TB
    VideoInput["Video Input"]
    
    subgraph InputTypes["Input Type"]
        FilePath["File Path<br/>or URL"]
        FrameSeq["Frame<br/>Sequence"]
    end
    
    subgraph Processing["Qwen3-VL Processor"]
        VidSample["Video Sampling<br/>fps, max_frames<br/>total_pixels"]
        FrameProc["Frame Processing<br/>min_pixels: 4096<br/>max_pixels: 1843200"]
        VisionTokens["Vision Tokens<br/>&lt;|vision_start|&gt;<br/>&lt;|image_pad|&gt;<br/>&lt;|vision_end|&gt;"]
    end
    
    subgraph Model["Qwen3VLEmbedder"]
        Encode["encode()"]
        EOS["Extract [EOS]<br/>from last layer"]
        Embed["Video Embedding<br/>2048d or 4096d"]
    end
    
    VideoInput --> InputTypes
    FilePath --> VidSample
    FrameSeq --> FrameProc
    
    VidSample --> VisionTokens
    FrameProc --> VisionTokens
    
    VisionTokens --> Encode
    Encode --> EOS
    EOS --> Embed
```

**Sources:** [README.md:310-321](), [README.md:345-354]()

### Task Characteristics

| Task Type | Dataset Count | Evaluation Focus | Temporal Component |
|-----------|---------------|------------------|-------------------|
| **Classification** | 5 | Action/event categorization | Full video |
| **Question Answering** | 5 | Temporal reasoning about events | Contextual |
| **Retrieval** | 5 | Video-text cross-modal matching | Full video |
| **Moment Retrieval** | 3 | Temporal segment localization | Precise timestamps |

**Sources:** [README.md:391-393]()

---

## Visual Document Tasks (24 Datasets)

The visual document modality comprises 24 datasets evaluating document understanding, OCR-free retrieval, and information extraction from structured visual documents.

### Visual Document Task Structure

```mermaid
graph TB
    VisDocOverall["Visual Document Tasks<br/>24 datasets<br/>Overall Score"]
    
    subgraph VisDocBreakdown["Dataset Categories"]
        VDRv1["ViDoRe v1<br/>10 datasets<br/>Document retrieval<br/>baseline split"]
        VDRv2["ViDoRe v2<br/>4 datasets<br/>Document retrieval<br/>updated split"]
        VR["VisRAG<br/>6 datasets<br/>Visual RAG tasks<br/>document QA"]
        OOD["Out-of-Distribution<br/>4 datasets<br/>Generalization<br/>unseen domains"]
    end
    
    VisDocOverall --> VDRv1
    VisDocOverall --> VDRv2
    VisDocOverall --> VR
    VisDocOverall --> OOD
    
    VDRv1 -.->|Type| DocRet["Document<br/>Retrieval"]
    VDRv2 -.->|Type| DocRet
    VR -.->|Type| DocQA["Document<br/>QA"]
    OOD -.->|Type| Transfer["Domain<br/>Transfer"]
```

**Sources:** [README.md:391-393]()

### Visual Document Dataset Categories

| Category | Dataset Count | Purpose | Evaluation Focus |
|----------|---------------|---------|------------------|
| **ViDoRe v1** | 10 | Original document retrieval benchmark | Baseline document understanding |
| **ViDoRe v2** | 4 | Updated split with improved evaluation | Enhanced document retrieval |
| **VisRAG** | 6 | Visual retrieval-augmented generation | Document-based question answering |
| **Out-of-Distribution** | 4 | Generalization testing | Cross-domain robustness |

**Note:** All models in the benchmark have been re-evaluated on the updated VisDoc OOD split for fair comparison.

**Sources:** [README.md:389](), [README.md:391-393]()

### Visual Document Processing

Visual documents require special handling due to their structured nature (tables, charts, diagrams, text layouts):

```mermaid
graph LR
    DocInput["Visual Document<br/>Input"]
    
    subgraph DocTypes["Document Types"]
        PDF["PDFs<br/>Multi-page"]
        Screenshot["Screenshots<br/>Single page"]
        Chart["Charts/Tables<br/>Structured data"]
    end
    
    subgraph Processing["Image Processing"]
        Resize["Resize<br/>min_pixels: 4096<br/>max_pixels: 1843200"]
        Tokenize["Vision Tokenization<br/>Preserve structure"]
    end
    
    subgraph Tasks["Task Types"]
        Retrieval["Document Retrieval<br/>Find relevant pages"]
        QA["Document QA<br/>Extract information"]
        Transfer["OOD Testing<br/>New domains"]
    end
    
    DocInput --> DocTypes
    DocTypes --> Resize
    Resize --> Tokenize
    Tokenize --> Tasks
```

**Sources:** [README.md:345-347]()

---

## Evaluation Metrics

MMEB-V2 employs task-specific metrics to assess model performance across different capabilities.

### Metric Summary by Task Type

```mermaid
graph TB
    subgraph Metrics["Evaluation Metrics"]
        direction TB
        
        subgraph Classification["Classification Tasks<br/>CLS"]
            CLSAcc["Accuracy<br/>Correct predictions / Total"]
        end
        
        subgraph QATasks["Question Answering<br/>QA"]
            QAAcc["Accuracy<br/>Correct answers / Total"]
        end
        
        subgraph RetrievalTasks["Retrieval Tasks<br/>RET"]
            RecallK["Recall@K<br/>Relevant in top-K"]
            NDCG["nDCG<br/>Normalized DCG"]
        end
        
        subgraph GroundingTasks["Grounding Tasks<br/>GD"]
            IoU["IoU<br/>Intersection over Union"]
            GDAcc["Accuracy<br/>Localization precision"]
        end
        
        subgraph MomentTasks["Moment Retrieval<br/>MRET"]
            TIoU["Temporal IoU<br/>Segment overlap"]
            RecallTempK["Recall@K<br/>at IoU threshold"]
        end
    end
    
    subgraph Aggregation["Score Aggregation"]
        TaskAvg["Task-level Average<br/>Mean across datasets"]
        ModalityAvg["Modality-level Average<br/>Image, Video, VisDoc"]
        OverallAvg["Overall Average<br/>All 78 datasets"]
    end
    
    Classification --> TaskAvg
    QATasks --> TaskAvg
    RetrievalTasks --> TaskAvg
    GroundingTasks --> TaskAvg
    MomentTasks --> TaskAvg
    
    TaskAvg --> ModalityAvg
    ModalityAvg --> OverallAvg
```

**Sources:** [README.md:387-403]()

### Metric Definitions

| Metric | Formula | Task Types | Description |
|--------|---------|------------|-------------|
| **Accuracy** | Correct / Total | CLS, QA, GD | Percentage of correct predictions |
| **Recall@K** | Relevant in top-K / Total relevant | RET, MRET | Proportion of relevant items in top-K results |
| **nDCG** | DCG / Ideal DCG | RET | Normalized discounted cumulative gain |
| **IoU** | Intersection / Union | GD, MRET | Overlap between prediction and ground truth |

**Sources:** [README.md:387-403]()

---

## Evaluation Infrastructure

The evaluation infrastructure consists of data acquisition scripts and evaluation execution scripts that automate the benchmarking process.

### Code Organization for Evaluation

```mermaid
graph TB
    subgraph DataAcquisition["Data Acquisition"]
        DownloadScript["download_data.sh<br/>data/evaluation/mmeb_v2/"]
        DataStorage["Data Storage<br/>78 dataset downloads"]
    end
    
    subgraph EvalScripts["Evaluation Scripts"]
        EvalShell["eval_embedding.sh<br/>scripts/evaluation/mmeb_v2/"]
        EvalCode["VLM2Vec-based<br/>evaluation code"]
    end
    
    subgraph ModelInterface["Model Interface"]
        Qwen3VLEmbedder["src.models.qwen3_vl_embedding<br/>Qwen3VLEmbedder"]
        ProcessMethod["process()<br/>Generate embeddings"]
    end
    
    subgraph Results["Result Collection"]
        TaskResults["Task-level results<br/>Per dataset scores"]
        ModalityResults["Modality results<br/>Image/Video/VisDoc"]
        OverallScore["Overall MMEB-V2<br/>Mean across 78 datasets"]
    end
    
    DownloadScript --> DataStorage
    DataStorage --> EvalShell
    EvalShell --> EvalCode
    EvalCode --> Qwen3VLEmbedder
    Qwen3VLEmbedder --> ProcessMethod
    ProcessMethod --> TaskResults
    TaskResults --> ModalityResults
    ModalityResults --> OverallScore
```

**Sources:** [README.md:441-452](), [README.md:149-178]()

### Data Download Process

The `download_data.sh` script provisions all 78 datasets required for MMEB-V2 evaluation:

| Component | Location | Function |
|-----------|----------|----------|
| **Download Script** | `data/evaluation/mmeb_v2/download_data.sh` | Fetches all 78 datasets |
| **Data Directory** | `data/evaluation/mmeb_v2/` | Stores downloaded datasets |
| **Organization** | Subdirectories by modality | Image, Video, VisDoc splits |

**Command:**
```bash
bash data/evaluation/mmeb_v2/download_data.sh
```

**Sources:** [README.md:443-446]()

### Evaluation Execution

The evaluation script provides automated execution of the full benchmark:

| Component | Location | Function |
|-----------|----------|----------|
| **Evaluation Script** | `scripts/evaluation/mmeb_v2/eval_embedding.sh` | Runs evaluation pipeline |
| **Base Code** | VLM2Vec framework | Evaluation harness |
| **Model Integration** | `src.models.qwen3_vl_embedding.Qwen3VLEmbedder` | Model inference interface |

**Command:**
```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh
```

The script automatically:
1. Loads the specified model checkpoint
2. Iterates through all 78 datasets
3. Generates embeddings using `Qwen3VLEmbedder.process()`
4. Computes task-specific metrics
5. Aggregates results by modality and overall

**Sources:** [README.md:448-452]()

### Evaluation Output Structure

```mermaid
graph LR
    subgraph Input["Model & Data"]
        Model["Model Checkpoint<br/>2B or 8B variant"]
        Datasets["78 MMEB-V2<br/>Datasets"]
    end
    
    subgraph Process["Evaluation Process"]
        Embed["Generate<br/>Embeddings"]
        Compute["Compute<br/>Metrics"]
    end
    
    subgraph Output["Result Structure"]
        direction TB
        ImgScores["Image Scores<br/>CLS, QA, RET, GD<br/>36 datasets"]
        VidScores["Video Scores<br/>CLS, QA, RET, MRET<br/>18 datasets"]
        DocScores["VisDoc Scores<br/>VDRv1, VDRv2, VR, OOD<br/>24 datasets"]
        Overall["Overall Score<br/>Mean of 78 datasets"]
        
        ImgScores --> Overall
        VidScores --> Overall
        DocScores --> Overall
    end
    
    Model --> Embed
    Datasets --> Embed
    Embed --> Compute
    Compute --> ImgScores
    Compute --> VidScores
    Compute --> DocScores
```

**Sources:** [README.md:391-403](), [README.md:441-452]()

---

## Result Interpretation

The MMEB-V2 benchmark produces hierarchical scores that enable fine-grained analysis of model capabilities.

### Score Hierarchy

| Level | Component | Count | Interpretation |
|-------|-----------|-------|----------------|
| **Dataset** | Individual dataset scores | 78 | Performance on specific task instances |
| **Task Type** | Average across task types | 9 types | Capability in specific task categories |
| **Modality** | Average across modalities | 3 modalities | Image/Video/VisDoc proficiency |
| **Overall** | Average across all datasets | 1 score | General multimodal retrieval capability |

### Example Score Breakdown

Using Qwen3-VL-Embedding-8B as reference (from [README.md:403]()):

| Metric | Score | Dataset Count | Interpretation |
|--------|-------|---------------|----------------|
| Image CLS | 74.2 | 10 | Strong image classification |
| Image QA | 81.1 | 10 | Excellent visual question answering |
| Image RET | 80.0 | 12 | Strong image-text retrieval |
| Image GD | 92.2 | 4 | Outstanding object grounding |
| **Image Overall** | **80.1** | **36** | **Strong image understanding** |
| Video CLS | 78.4 | 5 | Good video classification |
| Video QA | 71.0 | 5 | Good temporal reasoning |
| Video RET | 58.7 | 5 | Moderate video-text matching |
| Video MRET | 56.1 | 3 | Moderate moment retrieval |
| **Video Overall** | **67.1** | **18** | **Good video understanding** |
| VisDoc VDRv1 | 87.2 | 10 | Excellent document retrieval |
| VisDoc VDRv2 | 69.9 | 4 | Good updated split performance |
| VisDoc VR | 88.7 | 6 | Excellent visual RAG |
| VisDoc OOD | 73.3 | 4 | Good generalization |
| **VisDoc Overall** | **82.4** | **24** | **Strong document understanding** |
| **All** | **77.8** | **78** | **State-of-the-art multimodal** |

**Sources:** [README.md:403]()

---

# Page: Evaluation Framework Architecture

# Evaluation Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)
- [src/evaluation/mmeb_v2/models.py](src/evaluation/mmeb_v2/models.py)

</details>



## Purpose and Scope

This document describes the technical architecture of the MMEB-V2 evaluation framework, which provides distributed infrastructure for benchmarking embedding and reranking models across 78 multimodal datasets. The framework implements a PyTorch Distributed Data Parallel (DDP) pipeline that orchestrates model loading, embedding generation, similarity computation, and metric calculation.

For information about individual dataset loaders, see [Dataset Loaders](#5.2.2). For instructions on running evaluations, see [Running Evaluations](#5.4).

## Core Architecture Overview

The evaluation framework consists of five primary layers that transform dataset inputs into ranked predictions and computed metrics:

```mermaid
graph TB
    subgraph "Orchestration Layer"
        SHELL["eval_embedding.sh<br/>eval_reranker.sh"]
    end
    
    subgraph "Execution Layer"
        TORCHRUN["torchrun<br/>DDP Launcher"]
        EVAL_MAIN["eval_embedding.py:main()"]
    end
    
    subgraph "Model Layer"
        MMEB["MMEBEmbeddingModel"]
        ENCODER["Qwen3VLEmbedder"]
        MMEB --> ENCODER
    end
    
    subgraph "Data Layer"
        REGISTRY["AutoEvalPairDataset"]
        COLLATOR["MultimodalEvalDataCollator"]
        LOADER["DataLoader"]
        REGISTRY --> COLLATOR
        COLLATOR --> LOADER
    end
    
    subgraph "Computation Layer"
        ENCODE["encode_embeddings()"]
        SIMILARITY["compute_similarity()"]
        METRICS["RankingMetrics"]
        ENCODE --> SIMILARITY
        SIMILARITY --> METRICS
    end
    
    SHELL --> TORCHRUN
    TORCHRUN --> EVAL_MAIN
    EVAL_MAIN --> MMEB
    EVAL_MAIN --> REGISTRY
    LOADER --> ENCODE
    MMEB --> ENCODE
    
    style EVAL_MAIN fill:#f9f9f9
    style MMEB fill:#f9f9f9
    style ENCODE fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:1-391](), [src/evaluation/mmeb_v2/models.py:1-155]()

## Distributed Processing Pipeline

The framework uses PyTorch DDP to parallelize embedding generation across multiple GPUs and nodes. The following diagram shows the data flow through the distributed pipeline:

```mermaid
graph LR
    subgraph "Initialization"
        INIT_ENV["Environment Setup<br/>LOCAL_RANK, RANK, WORLD_SIZE"]
        INIT_DIST["dist.init_process_group()"]
        INIT_ENV --> INIT_DIST
    end
    
    subgraph "Model Loading"
        RANK0_LOAD["Rank 0: Load Model<br/>MMEBEmbeddingModel.load()"]
        BARRIER1["dist.barrier()"]
        OTHER_LOAD["Rank N: Load from Cache"]
        RANK0_LOAD --> BARRIER1
        BARRIER1 --> OTHER_LOAD
    end
    
    subgraph "Dataset Sharding"
        PAD["pad_dataset_to_divisible()"]
        SPLIT["split_dataset_by_node()"]
        PAD --> SPLIT
    end
    
    subgraph "Encoding Phase"
        LOCAL_ENCODE["Local Process:<br/>encode_embeddings()"]
        GATHER_EMB["dist.all_gather()<br/>embeddings"]
        GATHER_INFO["dist.all_gather_object()<br/>metadata"]
        LOCAL_ENCODE --> GATHER_EMB
        LOCAL_ENCODE --> GATHER_INFO
    end
    
    subgraph "Result Aggregation"
        RANK0_COMPUTE["Rank 0 Only:<br/>Compute Similarities<br/>Calculate Metrics"]
        SAVE["Save Embeddings<br/>Save Scores<br/>Save Predictions"]
        RANK0_COMPUTE --> SAVE
    end
    
    INIT_DIST --> RANK0_LOAD
    OTHER_LOAD --> SPLIT
    SPLIT --> LOCAL_ENCODE
    GATHER_EMB --> RANK0_COMPUTE
    GATHER_INFO --> RANK0_COMPUTE
    
    style LOCAL_ENCODE fill:#f9f9f9
    style RANK0_COMPUTE fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-158](), [src/evaluation/mmeb_v2/eval_embedding.py:26-36](), [src/evaluation/mmeb_v2/eval_embedding.py:86-105]()

### DDP Initialization

The framework initializes the distributed environment at process startup:

```python
# Environment variables set by torchrun
local_rank = int(os.environ.get("LOCAL_RANK", 0))
rank = dist.get_rank() if dist.is_initialized() else 0
world_size = dist.get_world_size() if dist.is_initialized() else 1
```

The `dist.init_process_group()` call establishes communication between processes using NCCL backend with a 60-minute timeout [src/evaluation/mmeb_v2/eval_embedding.py:112]().

### DDP-Safe Model Loading

To prevent multiple processes from simultaneously downloading models, the framework implements a three-step loading protocol [src/evaluation/mmeb_v2/eval_embedding.py:129-155]():

1. **Rank 0 Download**: Only the master process (rank 0) downloads the model from Hugging Face Hub
2. **Synchronization Barrier**: All processes wait at `dist.barrier()` until rank 0 completes
3. **Cache Loading**: Non-master processes load from the local HuggingFace cache with randomized delays to avoid I/O contention

This pattern prevents race conditions and reduces bandwidth usage.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:129-156]()

## Encoding Pipeline

The `encode_embeddings()` function implements the core embedding generation logic with DDP support:

```mermaid
graph TB
    subgraph "Input"
        LOADER["DataLoader<br/>batch_size, num_workers"]
    end
    
    subgraph "Local Processing"
        BATCH["Iterate Batches<br/>batch_inputs, dataset_info"]
        AUTOCAST["torch.autocast<br/>bfloat16"]
        MODEL_ENCODE["model.encode_input()<br/>Returns [Batch, Dim]"]
        DETACH["reps.detach()"]
        APPEND["Append to local_embeds"]
        
        BATCH --> AUTOCAST
        AUTOCAST --> MODEL_ENCODE
        MODEL_ENCODE --> DETACH
        DETACH --> APPEND
    end
    
    subgraph "Metadata Processing"
        CHECK_SIDE{"encode_side?"}
        QRY_META["Extract dataset_info<br/>label_name, cand_names"]
        CAND_META["Extract cand_name<br/>from dataset_info"]
        
        CHECK_SIDE -->|"qry"| QRY_META
        CHECK_SIDE -->|"cand"| CAND_META
    end
    
    subgraph "DDP Synchronization"
        CAT["torch.cat(local_embeds)"]
        ALL_GATHER_EMB["dist.all_gather()<br/>Gather embeddings"]
        ALL_GATHER_INFO["dist.all_gather_object()<br/>Gather metadata"]
        TRUNCATE["Truncate to original length<br/>Remove padding"]
        
        CAT --> ALL_GATHER_EMB
        CAT --> ALL_GATHER_INFO
        ALL_GATHER_EMB --> TRUNCATE
        ALL_GATHER_INFO --> TRUNCATE
    end
    
    subgraph "Output"
        RETURN["Return embeddings, metadata<br/>Rank 0 only"]
    end
    
    LOADER --> BATCH
    APPEND --> CHECK_SIDE
    QRY_META --> CAT
    CAND_META --> CAT
    TRUNCATE --> RETURN
    
    style MODEL_ENCODE fill:#f9f9f9
    style ALL_GATHER_EMB fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-105]()

### Batch Processing Loop

The function processes batches with automatic mixed precision (AMP) using `torch.autocast` with `bfloat16` dtype [src/evaluation/mmeb_v2/eval_embedding.py:69-70](). Each batch returns embeddings of shape `[Batch, Dim]` where `Dim` is typically 2048 or 4096 depending on the `output_dimension` parameter.

Progress tracking is shown only on the local rank 0 process to avoid cluttered logs [src/evaluation/mmeb_v2/eval_embedding.py:61-66]().

### Metadata Handling

The framework distinguishes between query-side and candidate-side encoding [src/evaluation/mmeb_v2/eval_embedding.py:76-79]():

- **Query side** (`encode_side="qry"`): Preserves full `dataset_info` dictionaries containing `label_name`, `cand_names`, and `rel_scores`
- **Candidate side** (`encode_side="cand"`): Extracts only `cand_name` strings for efficient storage

### DDP Gathering

After local encoding completes, `dist.all_gather()` collects embeddings from all processes [src/evaluation/mmeb_v2/eval_embedding.py:88-90](). The gathered tensors are concatenated and truncated to the original dataset length to remove padding added by `pad_dataset_to_divisible()` [src/evaluation/mmeb_v2/eval_embedding.py:100-101]().

Only rank 0 returns the aggregated results; other ranks return `None` to save memory [src/evaluation/mmeb_v2/eval_embedding.py:96-103]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-105]()

## Evaluation Workflow

The `main()` function orchestrates the complete evaluation pipeline for each dataset:

```mermaid
graph TB
    subgraph "Dataset Loop"
        LOAD_CONFIG["Load dataset_config YAML<br/>Parse task configurations"]
        CHECK_CACHE{"Embeddings<br/>exist?"}
        
        LOAD_CONFIG --> CHECK_CACHE
    end
    
    subgraph "Dataset Loading"
        INSTANTIATE["AutoEvalPairDataset.instantiate()<br/>Returns qry_dataset, corpus"]
        GEN_CAND["generate_cand_dataset()<br/>Create candidate dataset"]
        PAD_SPLIT["pad_dataset_to_divisible()<br/>split_dataset_by_node()"]
        
        INSTANTIATE --> GEN_CAND
        GEN_CAND --> PAD_SPLIT
    end
    
    subgraph "Query Encoding"
        QRY_COLLATOR["MultimodalEvalDataCollator<br/>encode_side='qry'"]
        QRY_LOADER["DataLoader<br/>batch_size, num_workers"]
        ENCODE_QRY["encode_embeddings()<br/>Generate query embeddings"]
        SAVE_QRY["Rank 0: Save to<br/>{dataset}_qry.pkl<br/>{dataset}_info.jsonl"]
        
        QRY_COLLATOR --> QRY_LOADER
        QRY_LOADER --> ENCODE_QRY
        ENCODE_QRY --> SAVE_QRY
    end
    
    subgraph "Candidate Encoding"
        CAND_COLLATOR["MultimodalEvalDataCollator<br/>encode_side='cand'"]
        CAND_LOADER["DataLoader<br/>batch_size, num_workers"]
        ENCODE_CAND["encode_embeddings()<br/>Generate candidate embeddings"]
        MAP_DICT["Create dict:<br/>{cand_id: embedding}"]
        SAVE_CAND["Rank 0: Save to<br/>{dataset}_tgt.pkl"]
        
        CAND_COLLATOR --> CAND_LOADER
        CAND_LOADER --> ENCODE_CAND
        ENCODE_CAND --> MAP_DICT
        MAP_DICT --> SAVE_CAND
    end
    
    subgraph "Scoring Rank 0 Only"
        LOAD_EMB["Load embeddings<br/>from disk"]
        COMPUTE_SIM["compute_similarity()<br/>torch.matmul(qry, cand.T)"]
        RANK_RESULTS["Sort by similarity<br/>Generate predictions"]
        CALC_METRICS["RankingMetrics.evaluate()<br/>hit, ndcg, precision, recall"]
        SAVE_RESULTS["Save scores.json<br/>Save predictions.jsonl"]
        
        LOAD_EMB --> COMPUTE_SIM
        COMPUTE_SIM --> RANK_RESULTS
        RANK_RESULTS --> CALC_METRICS
        CALC_METRICS --> SAVE_RESULTS
    end
    
    CHECK_CACHE -->|"No"| INSTANTIATE
    CHECK_CACHE -->|"Yes"| LOAD_EMB
    PAD_SPLIT --> QRY_COLLATOR
    PAD_SPLIT --> CAND_COLLATOR
    SAVE_QRY --> LOAD_EMB
    SAVE_CAND --> LOAD_EMB
    
    style ENCODE_QRY fill:#f9f9f9
    style ENCODE_CAND fill:#f9f9f9
    style COMPUTE_SIM fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-389]()

### Configuration Loading

Each dataset configuration is loaded from YAML files (e.g., `image.yaml`, `video.yaml`) that specify dataset paths, metrics to compute, and evaluation type [src/evaluation/mmeb_v2/eval_embedding.py:159-160]().

If `data_basedir` is provided, the framework prepends it to relative paths in the configuration [src/evaluation/mmeb_v2/eval_embedding.py:177-180]().

### Caching Strategy

The framework implements three-level caching [src/evaluation/mmeb_v2/eval_embedding.py:169-175]():

| Cache File | Content | Purpose |
|------------|---------|---------|
| `{dataset}_qry` | Query embeddings (pickle) | Reuse query encodings |
| `{dataset}_tgt` | Candidate embeddings dict (pickle) | Reuse candidate encodings |
| `{dataset}_info.jsonl` | Query metadata (JSONL) | Ground truth labels |
| `{dataset}_score.json` | Computed metrics | Skip re-evaluation |
| `{dataset}_pred.jsonl` | Full rankings | Analysis and debugging |

Files are checked before processing, enabling incremental evaluation when adding new datasets [src/evaluation/mmeb_v2/eval_embedding.py:173-174]().

### Candidate Dictionary Structure

Candidate embeddings are stored as `{cand_id: embedding_vector}` dictionaries rather than arrays [src/evaluation/mmeb_v2/eval_embedding.py:264-266](). This enables efficient lookup during evaluation when `eval_type="local"` (per-query candidate sets) versus `eval_type="global"` (full corpus retrieval).

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:163-272]()

## Similarity Computation

The framework supports two evaluation modes controlled by the `eval_type` configuration parameter:

### Global Retrieval Mode

When `eval_type="global"`, all queries are ranked against the complete candidate corpus [src/evaluation/mmeb_v2/eval_embedding.py:309-337]():

1. **Construct Candidate Matrix**: Convert the `cand_embed_dict` into a stacked numpy array `[Nc, D]`
2. **GPU Transfer**: Move query and candidate tensors to GPU
3. **Batch Similarity**: Compute `scores = torch.matmul(qry_tensor, cand_tensor.T)` producing `[Nq, Nc]` matrix
4. **Ranking**: Use `torch.sort(scores, dim=1, descending=True)` to get ranked candidate indices
5. **Cleanup**: Delete candidate tensor and call `torch.cuda.empty_cache()`

This mode is memory-efficient because it computes the full similarity matrix once rather than repeatedly.

### Local Ranking Mode

When `eval_type="local"`, each query is ranked against its specific candidate set [src/evaluation/mmeb_v2/eval_embedding.py:339-363]():

1. **Per-Query Loop**: Iterate through queries with their associated `cand_names`
2. **Lookup Embeddings**: Retrieve embeddings from `cand_embed_dict` for each candidate
3. **Single-Row Similarity**: Compute `sim_scores = model.compute_similarity(qry_vec.unsqueeze(0), cand_tensor)`
4. **Ranking**: Sort similarity scores to produce ranked candidate list

This mode is used for tasks where candidates are pre-filtered (e.g., image classification with fixed label set).

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:302-364]()

## Model Wrapper Layer

The `MMEBEmbeddingModel` class wraps `Qwen3VLEmbedder` to provide additional functionality required for evaluation:

```mermaid
graph TB
    subgraph "MMEBEmbeddingModel"
        INIT["__init__()<br/>encoder: Qwen3VLEmbedder<br/>normalize: bool<br/>temperature: float"]
        
        subgraph "Core Methods"
            ENCODE_INPUT["encode_input()<br/>Handles dict/list inputs<br/>Calls encoder.process()"]
            POOLING["_pooling_last()<br/>Extract last non-pad token"]
            FORWARD["forward()<br/>Contrastive learning<br/>DDP gathering"]
            SIMILARITY["compute_similarity()<br/>torch.matmul(q_reps, p_reps.T)"]
        end
        
        subgraph "DDP Support"
            DIST_GATHER["_dist_gather()<br/>dist.all_gather()"]
            LOSS_SCALE["Loss scaling<br/>multiply by world_size"]
        end
        
        subgraph "Class Methods"
            LOAD["load()<br/>Factory method<br/>Initialize from checkpoint"]
            SAVE["save()<br/>Persist model & processor"]
        end
    end
    
    subgraph "Underlying Model"
        QWEN["Qwen3VLEmbedder<br/>model: Qwen2VLForConditionalGeneration<br/>processor: Qwen2VLProcessor"]
    end
    
    INIT --> QWEN
    ENCODE_INPUT --> QWEN
    POOLING --> ENCODE_INPUT
    FORWARD --> ENCODE_INPUT
    FORWARD --> DIST_GATHER
    FORWARD --> LOSS_SCALE
    SIMILARITY --> FORWARD
    LOAD --> INIT
    
    style ENCODE_INPUT fill:#f9f9f9
    style FORWARD fill:#f9f9f9
```

**Sources:** [src/evaluation/mmeb_v2/models.py:10-122]()

### Input Processing

The `encode_input()` method accepts two input formats [src/evaluation/mmeb_v2/models.py:57-77]():

1. **Preprocessed tensors**: When `input_ids` is present, directly forwards through the encoder and applies pooling
2. **Raw multimodal inputs**: Delegates to `embedder.process()` for tokenization and encoding

This dual-mode design supports both evaluation pipelines (using DataCollator) and direct inference.

### Pooling Strategy

The `_pooling_last()` method implements last-token pooling [src/evaluation/mmeb_v2/models.py:79-84]():

```python
last_pos = attention_mask.flip(dims=[1]).argmax(dim=1)
col = attention_mask.shape[1] - last_pos - 1
row = torch.arange(hidden_state.shape[0], device=hidden_state.device)
return hidden_state[row, col]
```

This extracts the final non-padded token's hidden state, which serves as the sentence embedding.

### Contrastive Training Support

The `forward()` method implements in-batch contrastive learning [src/evaluation/mmeb_v2/models.py:86-109]():

1. **Encode Query and Target**: Generate embeddings for both sides
2. **DDP Gathering**: Collect representations from all processes via `_dist_gather()`
3. **Similarity Matrix**: Compute `scores = torch.matmul(all_qry, all_tgt.T) / temperature`
4. **Target Generation**: Create labels assuming positive pairs are diagonal
5. **Loss Computation**: Apply cross-entropy loss, scaled by world_size for DDP

This enables fine-tuning on retrieval tasks with proper gradient accumulation across devices.

**Sources:** [src/evaluation/mmeb_v2/models.py:10-122]()

## Dataset Processing Integration

The evaluation framework delegates dataset-specific logic to the `AutoEvalPairDataset` registry system (documented in [Dataset Loaders](#5.2.2)). The evaluation script interacts with this layer through three operations:

### Dataset Instantiation

```python
full_eval_qry_dataset, corpus = AutoEvalPairDataset.instantiate(
    model_args=model_args, 
    data_args=data_args, 
    **task_config
)
```

This returns a HuggingFace `Dataset` object containing query samples and a separate corpus list [src/evaluation/mmeb_v2/eval_embedding.py:183-186]().

### Candidate Dataset Generation

```python
full_eval_cand_dataset = generate_cand_dataset(full_eval_qry_dataset, corpus)
```

The `generate_cand_dataset()` function creates a candidate dataset with appropriate metadata for the evaluation type [src/evaluation/mmeb_v2/eval_embedding.py:186]().

### Collation

The `MultimodalEvalDataCollator` handles tokenization and batching:

```python
eval_qry_collator = MultimodalEvalDataCollator(encode_side="qry")
```

The collator tokenizes text, processes images/videos, and creates batches with proper padding [src/evaluation/mmeb_v2/eval_embedding.py:207]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:183-215]()

## Metric Computation

After generating ranked predictions, the framework computes retrieval metrics using the `RankingMetrics` class:

| Metric | Description | Use Case |
|--------|-------------|----------|
| `hit@k` | Binary hit rate at cutoff k | Recall-oriented tasks |
| `ndcg@k` | Normalized Discounted Cumulative Gain | Ranked relevance |
| `precision@k` | Precision at cutoff k | Precision-oriented tasks |
| `recall@k` | Recall at cutoff k | Coverage measurement |
| `f1@k` | Harmonic mean of precision and recall | Balanced evaluation |
| `map` | Mean Average Precision | Overall ranking quality |
| `mrr` | Mean Reciprocal Rank | First relevant position |

Metrics are computed from prediction dictionaries containing:

```python
{
    "prediction": [cand_id_1, cand_id_2, ...],  # Complete ranking
    "label": [rel_cand_id_1, rel_cand_id_2, ...],  # Ground truth
    "rel_scores": [score_1, score_2, ...]  # Optional graded relevance
}
```

The framework saves three output files per dataset [src/evaluation/mmeb_v2/eval_embedding.py:276-384]():

1. **`{dataset}_score.json`**: Aggregate metrics dictionary
2. **`{dataset}_pred.jsonl`**: Per-query predictions for analysis
3. **Cached embeddings**: Reusable for future evaluations

All file I/O operations are performed exclusively on rank 0 to prevent write conflicts [src/evaluation/mmeb_v2/eval_embedding.py:275-276]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:366-384](), [examples/embedding.ipynb:134-147]()

## Execution Example

A complete evaluation run follows this sequence:

1. **Shell invocation**: `bash scripts/eval_embedding.sh` launches torchrun with DDP configuration
2. **Process initialization**: Each rank loads configuration and initializes distributed backend
3. **Model loading**: Rank 0 downloads, other ranks wait and load from cache
4. **Dataset iteration**: For each dataset in config YAML:
   - Check cache, skip if embeddings exist
   - Load and shard dataset across ranks
   - Encode queries and candidates in parallel
   - Rank 0 gathers embeddings and computes metrics
5. **Result persistence**: Save embeddings, scores, and predictions
6. **Cleanup**: Destroy process group and exit

The framework's distributed design enables evaluation of large-scale benchmarks (78 datasets, millions of samples) by parallelizing the computationally expensive embedding generation phase while centralizing the similarity computation and metric calculation on rank 0.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-391](), [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582]()

---

# Page: Dataset Loaders

# Dataset Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py](src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py)
- [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py](src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py)
- [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py](src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py)

</details>



## Purpose and Scope

This document details the dataset loader system used in the MMEB-V2 evaluation framework. Dataset loaders are responsible for loading, preprocessing, and formatting evaluation datasets for different modalities (images, videos, visual documents) and task types (classification, QA, retrieval). The system uses a pluggable registry pattern that allows new datasets to be easily added without modifying core evaluation code.

For information about the overall evaluation framework architecture, see [Evaluation Framework Architecture](#5.2.1). For guidance on running evaluations, see [Running Evaluations](#5.4).

## AutoEvalPairDataset Registry System

The dataset loader system is built around the `AutoEvalPairDataset` class, which implements a registration pattern for pluggable dataset loaders. Each loader is a function decorated with `@AutoEvalPairDataset.register()` that handles loading and preprocessing for a specific dataset.

### Registry Pattern Architecture

```mermaid
graph TB
    subgraph "Registry System"
        AUTO["AutoEvalPairDataset<br/>(Registry Class)"]
        REG["@AutoEvalPairDataset.register(name)"]
        LOOKUP["AutoEvalPairDataset.get_loader(name)"]
    end
    
    subgraph "Dataset Loader Functions"
        IMG_CLS["load_image_cls_dataset()"]
        IMG_QA["load_image_qa_dataset()"]
        ACT_QA["load_activitynetqa_dataset()"]
        DIDEMO["load_didemo_dataset()"]
        CUSTOM["load_custom_dataset()"]
    end
    
    subgraph "Data Preparation"
        PREP_CLS["data_prepare()<br/>image_cls"]
        PREP_QA["data_prepare()<br/>image_qa"]
        PREP_ACT["data_prepare()<br/>activitynetqa"]
        PREP_DID["data_prepare()<br/>didemo"]
        HOOK["@add_metainfo_hook<br/>decorator"]
    end
    
    subgraph "Output Format"
        DS["HuggingFace Dataset<br/>query_input, cand_input, dataset_infos"]
        CORPUS["Corpus<br/>(Optional)"]
    end
    
    REG --> IMG_CLS
    REG --> IMG_QA
    REG --> ACT_QA
    REG --> DIDEMO
    REG --> CUSTOM
    
    AUTO --> LOOKUP
    LOOKUP --> IMG_CLS
    LOOKUP --> IMG_QA
    LOOKUP --> ACT_QA
    
    IMG_CLS --> PREP_CLS
    IMG_QA --> PREP_QA
    ACT_QA --> PREP_ACT
    DIDEMO --> PREP_DID
    
    HOOK --> PREP_CLS
    HOOK --> PREP_QA
    HOOK --> PREP_ACT
    HOOK --> PREP_DID
    
    PREP_CLS --> DS
    PREP_QA --> DS
    PREP_ACT --> DS
    PREP_DID --> DS
    
    DS --> CORPUS
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/base_eval_dataset.py:1-100](), [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-73](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:42-70]()

### Registration Mechanism

Each dataset loader is registered using a decorator pattern:

```python
@AutoEvalPairDataset.register(DATASET_PARSER_NAME)
def load_<dataset>_dataset(model_args, data_args, *args, **kwargs):
    # Load dataset
    # Apply preprocessing
    # Return dataset and optional corpus
    return dataset, corpus
```

The registration allows the evaluation framework to dynamically select the appropriate loader based on the dataset name specified in configuration YAML files.

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:48-49](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:90-91]()

## Dataset Loader Structure

### Common Loader Pattern

All dataset loaders follow a consistent structure:

```mermaid
graph TB
    subgraph "Loader Function Flow"
        START["load_<dataset>_dataset()"]
        LOAD["Load from HuggingFace<br/>load_hf_dataset()"]
        SAMPLE["Sample Dataset<br/>sample_dataset()"]
        MAP["dataset.map(data_prepare)"]
        SELECT["select_columns()"]
        RETURN["Return (dataset, corpus)"]
    end
    
    subgraph "data_prepare Function"
        HOOK_START["@add_metainfo_hook"]
        BATCH["Process batch_dict"]
        QUERY["Build query_inputs[]"]
        CAND["Build cand_inputs[]"]
        INFO["Build dataset_infos[]"]
        DICT["Return dict with 3 keys"]
    end
    
    subgraph "Input Processing"
        TEXT["Text Processing"]
        IMAGE["Image Path Resolution"]
        VIDEO["Video Frame Extraction"]
        INST["Instruction Formatting"]
    end
    
    START --> LOAD
    LOAD --> SAMPLE
    SAMPLE --> MAP
    MAP --> HOOK_START
    
    HOOK_START --> BATCH
    BATCH --> TEXT
    BATCH --> IMAGE
    BATCH --> VIDEO
    BATCH --> INST
    
    TEXT --> QUERY
    IMAGE --> QUERY
    VIDEO --> QUERY
    INST --> QUERY
    
    QUERY --> CAND
    CAND --> INFO
    INFO --> DICT
    
    DICT --> SELECT
    SELECT --> RETURN
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:48-73](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:90-112]()

### Loader Function Signature

Each loader function accepts standardized arguments:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_args` | `ModelArguments` | Model configuration (model path, dtype, etc.) |
| `data_args` | `DataArguments` | Data configuration (batch size, num workers, etc.) |
| `**kwargs` | `dict` | Dataset-specific parameters (image_root, video_root, num_frames, etc.) |

**Return Value:** A tuple `(dataset, corpus)` where:
- `dataset`: HuggingFace Dataset with columns `query_input`, `cand_input`, `dataset_infos`
- `corpus`: Optional corpus for retrieval tasks (usually `None` for classification/QA)

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:46-70](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:55-72]()

## Data Preparation Functions

### The add_metainfo_hook Decorator

The `@add_metainfo_hook` decorator wraps data preparation functions to add metadata fields to the output:

```mermaid
graph LR
    subgraph "Without Hook"
        INPUT1["batch_dict"]
        PREP1["data_prepare()"]
        OUTPUT1["query_input<br/>cand_input<br/>dataset_infos"]
    end
    
    subgraph "With @add_metainfo_hook"
        INPUT2["batch_dict"]
        PREP2["data_prepare()"]
        HOOK["add_metainfo_hook<br/>decorator"]
        OUTPUT2["query_input<br/>cand_input<br/>dataset_infos<br/>+ metadata fields"]
    end
    
    INPUT1 --> PREP1 --> OUTPUT1
    INPUT2 --> PREP2 --> HOOK --> OUTPUT2
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/base_eval_dataset.py:1-50](), [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:8-9]()

### data_prepare Function Structure

The `data_prepare` function transforms raw dataset batches into the format required by the evaluation framework:

```python
@add_metainfo_hook
def data_prepare(batch_dict, *args, **kwargs):
    # Extract configuration from kwargs
    image_root = kwargs['image_root']
    
    query_inputs, cand_inputs, dataset_infos = [], [], []
    
    # Process each example in the batch
    for example in batch:
        # Build query input (multimodal object)
        query_inputs.append({
            "text": text,
            "image": image_path,
            "instruction": instruction,
        })
        
        # Build candidate inputs (list of multimodal objects)
        cand_inputs.append([{"text": candidate} for candidate in candidates])
        
        # Build dataset metadata
        dataset_infos.append({
            "cand_names": candidates,
            "label_name": label,
        })
    
    return {
        "query_input": query_inputs,
        "cand_input": cand_inputs,
        "dataset_infos": dataset_infos,
    }
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:8-41](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:7-39]()

### Output Format Specification

Each `data_prepare` function returns a dictionary with three required keys:

| Key | Type | Description |
|-----|------|-------------|
| `query_input` | `List[Dict]` | List of multimodal objects for queries. Each dict has keys: `text`, `image`, `video`, `instruction` |
| `cand_input` | `List[List[Dict]]` | List of candidate lists. Each candidate list contains multimodal objects for candidates |
| `dataset_infos` | `List[Dict]` | List of metadata dicts containing `cand_names`, `label_name`, and task-specific fields |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:37-41](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:80-84]()

## Dataset Loaders by Modality

### Image Dataset Loaders

Image dataset loaders handle tasks involving single images with text queries:

```mermaid
graph TB
    subgraph "Image Classification Loader"
        IMG_CLS_REG["@AutoEvalPairDataset.register('image_cls')"]
        IMG_CLS_LOAD["load_image_cls_dataset()"]
        IMG_CLS_PREP["data_prepare()"]
        IMG_CLS_DATA["HF Dataset: ziyjiang/MMEB_Test_Instruct"]
    end
    
    subgraph "Image QA Loader"
        IMG_QA_REG["@AutoEvalPairDataset.register('image_qa')"]
        IMG_QA_LOAD["load_image_qa_dataset()"]
        IMG_QA_PREP["data_prepare()"]
        IMG_QA_DATA["HF Dataset: ziyjiang/MMEB_Test_Instruct"]
    end
    
    subgraph "Input Structure"
        QRY["query_input<br/>text: question<br/>image: image_path<br/>instruction: task_prompt"]
        CAND["cand_input<br/>List of text candidates"]
        INFO["dataset_infos<br/>cand_names, label_name"]
    end
    
    IMG_CLS_REG --> IMG_CLS_LOAD
    IMG_CLS_LOAD --> IMG_CLS_DATA
    IMG_CLS_DATA --> IMG_CLS_PREP
    
    IMG_QA_REG --> IMG_QA_LOAD
    IMG_QA_LOAD --> IMG_QA_DATA
    IMG_QA_DATA --> IMG_QA_PREP
    
    IMG_CLS_PREP --> QRY
    IMG_QA_PREP --> QRY
    QRY --> CAND
    CAND --> INFO
```

**Image Classification Loader:**
- **File:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:1-73]()
- **Registry Name:** `"image_cls"`
- **Data Source:** `ziyjiang/MMEB_Test_Instruct`
- **Task:** Match images to category labels
- **Query:** Image + optional text
- **Candidates:** Text labels (class names)

**Image QA Loader:**
- **File:** [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:1-70]()
- **Registry Name:** `"image_qa"`
- **Data Source:** `ziyjiang/MMEB_Test_Instruct`
- **Task:** Answer questions about images
- **Query:** Image + question text
- **Candidates:** Text answer options

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-73](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:42-70]()

### Video Dataset Loaders

Video dataset loaders handle tasks involving video sequences:

```mermaid
graph TB
    subgraph "ActivityNet-QA Loader"
        ACT_REG["@AutoEvalPairDataset.register('activitynetqa')"]
        ACT_LOAD["load_activitynetqa_dataset()"]
        ACT_PREP["data_prepare()"]
        ACT_FRAMES["Video Frame Extraction<br/>cv2.VideoCapture<br/>save_frames()"]
        ACT_PROCESS["process_video_frames()"]
    end
    
    subgraph "DiDeMo Loader"
        DID_REG["@AutoEvalPairDataset.register('didemo')"]
        DID_LOAD["load_didemo_dataset()"]
        DID_PREP["data_prepare()"]
        DID_FRAMES["Video Frame Extraction<br/>save_frames()"]
        DID_PROCESS["process_video_frames()"]
    end
    
    subgraph "Frame Processing"
        VIDEO_PATH["video_path"]
        FRAME_DIR["frame_dir"]
        EXTRACT["Extract frames to disk"]
        SAMPLE["Sample num_frames"]
        PATHS["Frame paths list"]
    end
    
    ACT_REG --> ACT_LOAD
    ACT_LOAD --> ACT_PREP
    ACT_PREP --> ACT_FRAMES
    ACT_FRAMES --> ACT_PROCESS
    
    DID_REG --> DID_LOAD
    DID_LOAD --> DID_PREP
    DID_PREP --> DID_FRAMES
    DID_FRAMES --> DID_PROCESS
    
    VIDEO_PATH --> FRAME_DIR
    FRAME_DIR --> EXTRACT
    EXTRACT --> SAMPLE
    SAMPLE --> PATHS
```

**ActivityNet-QA Loader:**
- **File:** [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:1-112]()
- **Registry Name:** `"activitynetqa"`
- **Task:** Binary yes/no video QA
- **Query:** Video frames + question
- **Candidates:** `["yes", "no"]`
- **Frame Extraction:** Uses `cv2.VideoCapture` to extract and cache frames [activitynetqa_dataset.py:40-55]()

**DiDeMo Loader:**
- **File:** [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:1-72]()
- **Registry Name:** `"didemo"`
- **Task:** Video-text retrieval
- **Query:** Text caption
- **Candidates:** Video frames
- **Frame Extraction:** Uses `save_frames()` utility [didemo_dataset.py:32]()

**Sources:** [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:90-112](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:55-72]()

### Video Frame Processing Pipeline

Video loaders implement a two-step frame processing pipeline:

```mermaid
graph LR
    subgraph "Step 1: Frame Extraction"
        VID["Video File<br/>.mp4"]
        CHECK["Check frame_dir"]
        EXISTS{"Frames<br/>exist?"}
        EXTRACT["cv2.VideoCapture<br/>Extract frames"]
        SAVE["Save to frame_dir<br/>{0000..N}.jpeg"]
    end
    
    subgraph "Step 2: Frame Sampling"
        LOAD["load_frames(frame_dir)"]
        PROCESS["process_video_frames()"]
        SAMPLE["Sample num_frames"]
        PATHS["List of frame paths"]
    end
    
    VID --> CHECK
    CHECK --> EXISTS
    EXISTS -->|No| EXTRACT
    EXTRACT --> SAVE
    EXISTS -->|Yes| LOAD
    SAVE --> LOAD
    LOAD --> PROCESS
    PROCESS --> SAMPLE
    SAMPLE --> PATHS
```

**Frame Extraction Parameters:**

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `max_frames_saved` | Maximum frames to extract from video | 100-1000 |
| `num_frames` | Number of frames to sample for input | 8-64 |
| `video_root` | Directory containing video files | Dataset-specific |
| `frame_root` | Directory to cache extracted frames | Dataset-specific |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:40-55](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:31-33]()

## Dataset Loader Configuration

### Configuration Parameters

Dataset loaders receive configuration through the `**kwargs` parameter. Common parameters include:

| Parameter | Type | Used By | Description |
|-----------|------|---------|-------------|
| `dataset_name` | `str` | All loaders | Name of the dataset to load |
| `image_root` | `str` | Image loaders | Root directory for image files |
| `video_root` | `str` | Video loaders | Root directory for video files |
| `frame_root` | `str` | Video loaders | Directory for cached frames |
| `num_frames` | `int` | Video loaders | Number of frames to sample per video |
| `max_frames_saved` | `int` | Video loaders | Maximum frames to extract from video |
| `num_sample_per_subset` | `int` | All loaders | Limit number of examples (for testing) |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:9-10](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:15-19](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:15-18]()

### Dataset Sampling

All loaders support sampling for quick testing or debugging:

```python
num_sample_per_subset = kwargs.get("num_sample_per_subset", sys.maxsize)
if num_sample_per_subset < dataset.num_rows:
    dataset = dataset.select(range(num_sample_per_subset))
```

This allows running evaluations on a subset of data during development.

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:53-58](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:50-56]()

## Instruction Formatting

Dataset loaders handle task-specific instruction formatting:

### Instruction Types

```mermaid
graph TB
    subgraph "Classification Instructions"
        CLS_INST["Clean and format instruction<br/>Remove legacy tokens"]
        CLS_QRY["Add to query_input"]
    end
    
    subgraph "QA Instructions"
        QA_INST["Task-specific prompt<br/>e.g., 'select most accurate answer'"]
        QA_FORMAT["Format question with options"]
        QA_QRY["Add to query_input"]
    end
    
    subgraph "Retrieval Instructions"
        RET_QRY_INST["Query instruction<br/>e.g., 'Find a video that...'"]
        RET_TGT_INST["Target instruction<br/>(optional)"]
    end
    
    CLS_INST --> CLS_QRY
    QA_INST --> QA_FORMAT
    QA_FORMAT --> QA_QRY
    RET_QRY_INST --> RET_TGT_INST
```

**Image Classification Example:**
```python
instruction = qry_inst.replace("<|image_1|>", "").strip()
query_inputs.append({
    "text": qry_text,
    "image": qry_img_path,
    "instruction": instruction,
})
```

**Video QA Example:**
```python
TASK_PROMPT = "Given a video and a question, select the most accurate answer from the provided candidates. Return only the exact text of your chosen answer."
query_text = query + '? (A) yes; (B) no.'
query_inputs.append({
    "text": query_text,
    "video": qry_frame_paths,
    "instruction": TASK_PROMPT,
})
```

**Retrieval Example:**
```python
TASK_INST_QRY = "Find a video that includes the following described scenes."
query_inputs.append({
    "text": caption,
    "instruction": TASK_INST_QRY,
})
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:21](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:10-11](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:9]()

## Available Dataset Loaders

The following table summarizes all dataset loaders in the MMEB-V2 framework:

| Loader Name | Modality | Task Type | File | Registry Name |
|-------------|----------|-----------|------|---------------|
| Image Classification | Image | Classification | [image_cls_dataset.py]() | `"image_cls"` |
| Image QA | Image | Question Answering | [image_qa_dataset.py]() | `"image_qa"` |
| Image-to-Text | Image | Retrieval | (not shown) | `"image_i2t"` |
| Text-to-Image | Image | Retrieval | (not shown) | `"image_t2i"` |
| Image-to-Image | Image | Retrieval | (not shown) | `"image_i2i_vg"` |
| ActivityNet-QA | Video | Question Answering | [activitynetqa_dataset.py]() | `"activitynetqa"` |
| DiDeMo | Video | Retrieval | [didemo_dataset.py]() | `"didemo"` |
| EgoSchema | Video | Classification | (not shown) | `"egoschema"` |
| Moment Retrieval | Video | Retrieval | (not shown) | `"moment_retrieval"` |
| Visual Documents | Document | Retrieval | (not shown) | Various |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-48](), [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py:42-45](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:87-90](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:52-55]()

## Adding Custom Dataset Loaders

### Implementation Steps

To add a new dataset loader:

```mermaid
graph TB
    START["1. Create new dataset file"]
    IMPORT["2. Import base classes<br/>from .base_eval_dataset"]
    DEFINE_CONST["3. Define constants<br/>TASK_PROMPT, OPTIONS, etc."]
    PREP["4. Implement data_prepare()<br/>with @add_metainfo_hook"]
    NAME["5. Define DATASET_PARSER_NAME"]
    REGISTER["6. Implement loader function<br/>with @AutoEvalPairDataset.register()"]
    TEST["7. Test with small sample"]
    YAML["8. Add to dataset config YAML"]
    
    START --> IMPORT
    IMPORT --> DEFINE_CONST
    DEFINE_CONST --> PREP
    PREP --> NAME
    NAME --> REGISTER
    REGISTER --> TEST
    TEST --> YAML
```

### Template Structure

```python
# 1. Imports
from .base_eval_dataset import AutoEvalPairDataset, add_metainfo_hook
from ...constant import EVAL_DATASET_HF_PATH
from ...utils.dataset_utils import load_hf_dataset, sample_dataset

# 2. Constants
TASK_PROMPT = "Your task instruction here"
DATASET_PARSER_NAME = "your_dataset_name"

# 3. Data preparation function
@add_metainfo_hook
def data_prepare(batch_dict, *args, **kwargs):
    # Extract configuration
    config_param = kwargs['config_param']
    
    query_inputs, cand_inputs, dataset_infos = [], [], []
    
    # Process batch
    for item in batch_dict['items']:
        # Build query input
        query_inputs.append({
            "text": item['text'],
            "image": item['image'],  # optional
            "instruction": TASK_PROMPT,
        })
        
        # Build candidates
        cand_inputs.append([{"text": cand} for cand in item['candidates']])
        
        # Build metadata
        dataset_infos.append({
            "cand_names": item['candidates'],
            "label_name": item['label'],
        })
    
    return {
        "query_input": query_inputs,
        "cand_input": cand_inputs,
        "dataset_infos": dataset_infos,
    }

# 4. Loader function
@AutoEvalPairDataset.register(DATASET_PARSER_NAME)
def load_your_dataset(model_args, data_args, *args, **kwargs):
    # Load dataset
    dataset = load_hf_dataset(EVAL_DATASET_HF_PATH[kwargs['dataset_name']])
    dataset = sample_dataset(dataset, **kwargs)
    
    # Apply preprocessing
    dataset = dataset.map(
        lambda x: data_prepare(x, **kwargs),
        batched=True,
        batch_size=256,
        num_proc=1,
        drop_last_batch=False,
        load_from_cache_file=False,
        keep_in_memory=True,
    )
    
    # Select required columns
    dataset = dataset.select_columns(["query_input", "cand_input", "dataset_infos"])
    
    return dataset, None
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:1-73](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:1-112]()

### Required Components

Each custom loader must implement:

| Component | Description | Required |
|-----------|-------------|----------|
| `DATASET_PARSER_NAME` | Unique string identifier for registry | Yes |
| `data_prepare()` | Function to transform raw data to evaluation format | Yes |
| `@add_metainfo_hook` | Decorator on data_prepare | Yes |
| `load_<dataset>_dataset()` | Main loader function | Yes |
| `@AutoEvalPairDataset.register()` | Decorator to register loader | Yes |
| Task constants | Prompts, options, etc. | Recommended |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-73](), [src/evaluation/mmeb_v2/data/datasets/didemo_dataset.py:52-72]()

## Integration with Evaluation Pipeline

### Data Flow from Loader to Model

```mermaid
graph LR
    subgraph "Dataset Loader"
        LOAD["load_dataset()"]
        MAP["dataset.map(data_prepare)"]
        OUTPUT["query_input<br/>cand_input<br/>dataset_infos"]
    end
    
    subgraph "Evaluation Framework"
        COLLATOR["MultimodalEvalDataCollator"]
        BATCH["Batched tensors"]
    end
    
    subgraph "Model Processing"
        WRAPPER["MMEBEmbeddingModel"]
        ENCODE["encode_input()"]
        EMBEDDINGS["Query/Candidate<br/>embeddings"]
    end
    
    subgraph "Metrics"
        SIM["compute_similarity()"]
        SCORE["Ranking scores"]
        METRICS["NDCG, MAP, MRR, etc."]
    end
    
    LOAD --> MAP
    MAP --> OUTPUT
    OUTPUT --> COLLATOR
    COLLATOR --> BATCH
    BATCH --> WRAPPER
    WRAPPER --> ENCODE
    ENCODE --> EMBEDDINGS
    EMBEDDINGS --> SIM
    SIM --> SCORE
    SCORE --> METRICS
```

The dataset loaders produce standardized output that flows through the evaluation pipeline:

1. **Loader Output:** `query_input`, `cand_input`, `dataset_infos` columns
2. **Collation:** `MultimodalEvalDataCollator` batches multimodal objects
3. **Encoding:** `MMEBEmbeddingModel.encode_input()` generates embeddings
4. **Similarity:** Cosine similarity computed between queries and candidates
5. **Metrics:** Standard IR metrics calculated from similarity scores

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:37-41](), [src/evaluation/mmeb_v2/data/datasets/activitynetqa_dataset.py:80-84]()

---

# Page: Performance Results

# Performance Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page presents the quantitative performance metrics for the Qwen3-VL-Embedding and Qwen3-VL-Reranker models across all evaluation benchmarks. Results are generated by the distributed evaluation pipeline described in [MMEB-V2 Evaluation Framework](#5.2), which uses `eval_embedding.py` for embedding models and the `eval_reranker` module for reranking models. Metrics are computed using the `RankingMetrics` class, which implements standard information retrieval measures (NDCG, MAP, MRR, Precision, Recall, F1, Hit@k).

For benchmark framework details and task categories, see [Benchmark Overview](#5.1). For reproduction instructions, see [Running Evaluations](#5.4).

The results demonstrate state-of-the-art performance across multimodal retrieval tasks, with consistent scaling behavior from 2B to 8B parameter variants.

**Sources:** [README.md:324-409]()

---
</thinking>

## Evaluation Pipeline Overview

The performance results are generated through a distributed evaluation infrastructure that processes datasets through model wrappers and computes information retrieval metrics:

```mermaid
graph TB
    subgraph EvalScripts["Evaluation Scripts"]
        SHELL_EMB["eval_embedding.sh<br/>Distributed launcher"]
        SHELL_RRK["eval_reranker.sh<br/>Distributed launcher"]
    end
    
    subgraph PythonModules["Python Evaluation Modules"]
        PY_EMB["eval_embedding.py<br/>Main evaluation logic"]
        PY_RRK["eval_reranker module<br/>Reranker evaluation"]
        MODEL_WRAP["MMEBEmbeddingModel<br/>Model wrapper interface"]
    end
    
    subgraph DataLoading["Dataset Processing"]
        AUTO["AutoEvalPairDataset<br/>Registry pattern"]
        LOADERS["Dataset loaders:<br/>image_cls, image_qa,<br/>image_ret, video_qa,<br/>visdoc_ret, etc."]
        COLLATOR["MultimodalEvalDataCollator<br/>Batch preparation"]
    end
    
    subgraph MetricsCompute["Metrics Computation"]
        GATHER["gather_results<br/>Result aggregation"]
        METRICS["RankingMetrics<br/>NDCG, MAP, MRR,<br/>Hit@k, Precision,<br/>Recall, F1"]
    end
    
    subgraph Output["Evaluation Output"]
        EMB_CACHE[".pkl embedding cache<br/>Cached vectors"]
        SCORES[".json score files<br/>Per-dataset results"]
        FINAL["Aggregated metrics<br/>Final benchmark scores"]
    end
    
    SHELL_EMB --> PY_EMB
    SHELL_RRK --> PY_RRK
    
    PY_EMB --> MODEL_WRAP
    PY_RRK --> MODEL_WRAP
    
    AUTO --> LOADERS
    LOADERS --> COLLATOR
    COLLATOR --> PY_EMB
    COLLATOR --> PY_RRK
    
    PY_EMB --> EMB_CACHE
    EMB_CACHE --> SCORES
    PY_RRK --> SCORES
    SCORES --> GATHER
    GATHER --> METRICS
    METRICS --> FINAL
    
    style PythonModules fill:#f9f9f9
    style MetricsCompute fill:#f9f9f9
```

**Sources:** [README.md:382-408](), System Diagram 3

---

## Model Variant Overview

The repository provides four model variants across two model families:

```mermaid
graph TB
    subgraph Embedding["Qwen3-VL-Embedding Models"]
        E2B["Qwen3-VL-Embedding-2B<br/>28 layers<br/>2048-dim embeddings"]
        E8B["Qwen3-VL-Embedding-8B<br/>36 layers<br/>4096-dim embeddings"]
    end
    
    subgraph Reranking["Qwen3-VL-Reranker Models"]
        R2B["Qwen3-VL-Reranker-2B<br/>28 layers<br/>Relevance scoring"]
        R8B["Qwen3-VL-Reranker-8B<br/>36 layers<br/>Relevance scoring"]
    end
    
    subgraph Benchmarks["Evaluation Benchmarks"]
        MMEBV2["MMEB-V2<br/>78 datasets"]
        MMTEB["MMTEB<br/>9 task categories"]
        VDR["Visual Doc Retrieval<br/>JinaVDR + ViDoRe v3"]
    end
    
    E2B -->|evaluated on| MMEBV2
    E2B -->|evaluated on| MMTEB
    E8B -->|evaluated on| MMEBV2
    E8B -->|evaluated on| MMTEB
    
    R2B -->|evaluated on| MMEBV2
    R2B -->|evaluated on| MMTEB
    R2B -->|evaluated on| VDR
    R8B -->|evaluated on| MMEBV2
    R8B -->|evaluated on| MMTEB
    R8B -->|evaluated on| VDR
    
    style Embedding fill:#f9f9f9
    style Reranking fill:#f9f9f9
    style Benchmarks fill:#f9f9f9
```

**Sources:** [README.md:63-68]()

---

## Embedding Model Performance

### MMEB-V2 Results

The MMEB-V2 benchmark evaluates multimodal understanding across 78 datasets organized into three modality categories: Image (36 datasets), Video (18 datasets), and Visual Document (24 datasets). Each category contains multiple task types including classification (CLS), question answering (QA), retrieval (RET), grounding (GD), and moment retrieval (MRET).

#### Task Distribution

```mermaid
graph LR
    subgraph MMEBV2["MMEB-V2 Benchmark (78 datasets)"]
        direction TB
        
        subgraph Image["Image Tasks (36)"]
            ICLS["CLS: 10 datasets"]
            IQA["QA: 10 datasets"]
            IRET["RET: 12 datasets"]
            IGD["GD: 4 datasets"]
        end
        
        subgraph Video["Video Tasks (18)"]
            VCLS["CLS: 5 datasets"]
            VQA["QA: 5 datasets"]
            VRET["RET: 5 datasets"]
            VMRET["MRET: 3 datasets"]
        end
        
        subgraph VisDoc["VisDoc Tasks (24)"]
            VDRv1["VDRv1: 10 datasets"]
            VDRv2["VDRv2: 4 datasets"]
            VR["VisRAG: 6 datasets"]
            OOD["OOD: 4 datasets"]
        end
    end
    
    style MMEBV2 fill:#f9f9f9
    style Image fill:#f9f9f9
    style Video fill:#f9f9f9
    style VisDoc fill:#f9f9f9
```

**Sources:** [README.md:389-393]()

#### Full Benchmark Results

The following table presents results on MMEB-V2 with all models re-evaluated on the updated VisDoc out-of-distribution (OOD) split. These results are generated by running `eval_embedding.py` across 78 datasets with the `MMEBEmbeddingModel` wrapper, which encodes queries and documents independently and computes similarity scores:

| Model | Size | Image CLS | Image QA | Image RET | Image GD | Image Overall | Video CLS | Video QA | Video RET | Video MRET | Video Overall | VisDoc VDRv1 | VisDoc VDRv2 | VisDoc VR | VisDoc OOD | VisDoc Overall | All |
|-------|------|-----------|----------|-----------|----------|---------------|-----------|----------|-----------|------------|---------------|--------------|--------------|-----------|------------|----------------|-----|
| **# Datasets** | | 10 | 10 | 12 | 4 | 36 | 5 | 5 | 5 | 3 | 18 | 10 | 4 | 6 | 4 | 24 | 78 |
| VLM2Vec | 2B | 58.7 | 49.3 | 65.0 | 72.9 | 59.7 | 33.4 | 30.5 | 20.6 | 30.7 | 28.6 | 49.8 | 13.5 | 51.8 | 48.2 | 44.0 | 47.7 |
| VLM2Vec-V2 | 2B | 62.9 | 56.3 | 69.5 | 77.3 | 64.9 | 39.3 | 34.3 | 28.8 | 36.8 | 34.6 | 75.5 | 44.9 | 79.4 | 62.2 | 69.2 | 59.2 |
| GME-2B | 2B | 54.4 | 29.9 | 66.9 | 55.5 | 51.9 | 34.9 | 42.0 | 25.6 | 31.1 | 33.6 | 86.1 | 54.0 | 82.5 | 67.5 | 76.8 | 55.3 |
| GME-7B | 7B | 57.7 | 34.7 | 71.2 | 59.3 | 56.0 | 37.4 | 50.4 | 28.4 | 37.0 | 38.4 | 89.4 | 55.6 | 85.0 | 68.3 | 79.3 | 59.1 |
| Ops-MM-embedding-v1 | 8B | 69.7 | 69.6 | 73.1 | 87.2 | 72.7 | 59.7 | 62.2 | 45.7 | 43.2 | 53.8 | 80.1 | 59.6 | 79.3 | 67.8 | 74.4 | 68.9 |
| IFM-TTE | 8B | 76.7 | 78.5 | 74.6 | 89.3 | 77.9 | 60.5 | 67.9 | 51.7 | 54.9 | 59.2 | 85.2 | 71.5 | 92.7 | 53.3 | 79.5 | 74.1 |
| RzenEmbed | 8B | 70.6 | 71.7 | 78.5 | 92.1 | 75.9 | 58.8 | 63.5 | 51.0 | 45.5 | 55.7 | 89.7 | 60.7 | 88.7 | 69.9 | 81.3 | 72.9 |
| Seed-1.6-embedding-1215 | unknown | 75.0 | 74.9 | 79.3 | 89.0 | 78.0 | 85.2 | 66.7 | 59.1 | 54.8 | 67.7 | 90.0 | 60.3 | 90.0 | 70.7 | 82.2 | 76.9 |
| **Qwen3-VL-Embedding-2B** | 2B | 70.3 | 74.3 | 74.8 | 88.5 | 75.0 | 71.9 | 64.9 | 53.9 | 53.3 | 61.9 | 84.4 | 65.3 | 86.4 | 69.4 | 79.2 | 73.2 |
| **Qwen3-VL-Embedding-8B** | 8B | 74.2 | 81.1 | 80.0 | 92.2 | 80.1 | 78.4 | 71.0 | 58.7 | 56.1 | 67.1 | 87.2 | 69.9 | 88.7 | 73.3 | 82.4 | **77.8** |

**Key Observations:**
- `Qwen3-VL-Embedding-8B` achieves **77.8** overall score, the highest among all models
- Both 2B and 8B variants significantly outperform their size-comparable baselines
- `Qwen3-VL-Embedding-2B` at 73.2 overall surpasses all 2B competitors and several 7-8B models
- Strong performance across all modalities: Image (80.1), Video (67.1), and VisDoc (82.4) for the 8B variant

**Sources:** [README.md:328-344]()

#### Model Scaling Performance

```mermaid
graph TB
    subgraph Performance["MMEB-V2 Performance by Model Size"]
        direction LR
        
        Baselines2B["2B Baselines<br/>VLM2Vec: 47.7<br/>VLM2Vec-V2: 59.2<br/>GME-2B: 55.3"]
        
        Q2B["Qwen3-VL-Embedding-2B<br/>Overall: 73.2<br/>Image: 75.0<br/>Video: 61.9<br/>VisDoc: 79.2"]
        
        Baselines8B["7-8B Baselines<br/>GME-7B: 59.1<br/>Ops-MM: 68.9<br/>IFM-TTE: 74.1<br/>RzenEmbed: 72.9"]
        
        Q8B["Qwen3-VL-Embedding-8B<br/>Overall: 77.8<br/>Image: 80.1<br/>Video: 67.1<br/>VisDoc: 82.4"]
        
        Baselines2B -.->|"significantly<br/>outperforms"| Q2B
        Q2B -.->|"scales to"| Q8B
        Baselines8B -.->|"outperforms<br/>all"| Q8B
    end
    
    style Performance fill:#f9f9f9
```

**Sources:** [README.md:391-403]()

---

### MMTEB Results

The MMTEB benchmark focuses on text-centric retrieval tasks across 9 task categories, evaluating multilingual and cross-lingual capabilities. Results are computed using the same evaluation pipeline with dataset loaders configured for text-only inputs.

#### Task Categories

The benchmark includes:
- **Bitext Mining**: Cross-lingual sentence alignment
- **Classification**: Text categorization tasks
- **Clustering**: Document grouping
- **Instruction Retrieval**: Task-specific retrieval
- **Multilingual Classification**: Cross-language classification
- **Pair Classification**: Semantic similarity pairs
- **Reranking**: Query-document reranking
- **Retrieval**: Information retrieval
- **Semantic Textual Similarity (STS)**: Sentence similarity

#### Full Benchmark Results

| Model | Size | Mean (Task) | Mean (Type) | Bitxt Mining | Class. | Clust. | Inst. Retri. | Multi. Class. | Pair. Class. | Rerank | Retri. | STS |
|-------|------|-------------|-------------|--------------|--------|--------|--------------|---------------|--------------|--------|--------|-----|
| NV-Embed-v2 | 7B | 56.29 | 49.58 | 57.84 | 57.29 | 40.80 | 1.04 | 18.63 | 78.94 | 63.82 | 56.72 | 71.10 |
| GritLM-7B | 7B | 60.92 | 53.74 | 70.53 | 61.83 | 49.75 | 3.45 | 22.77 | 79.94 | 63.78 | 58.31 | 73.33 |
| BGE-M3 | 0.6B | 59.56 | 52.18 | 79.11 | 60.35 | 40.88 | -3.11 | 20.1 | 80.76 | 62.79 | 54.60 | 74.12 |
| multilingual-e5-large-instruct | 0.6B | 63.22 | 55.08 | 80.13 | 64.94 | 50.75 | -0.40 | 22.91 | 80.86 | 62.61 | 57.12 | 76.81 |
| gte-Qwen2-1.5B-instruct | 1.5B | 59.45 | 52.69 | 62.51 | 58.32 | 52.05 | 0.74 | 24.02 | 81.58 | 62.58 | 60.78 | 71.61 |
| gte-Qwen2-7b-Instruct | 7B | 62.51 | 55.93 | 73.92 | 61.55 | 52.77 | 4.94 | 25.48 | 85.13 | 65.55 | 60.08 | 73.98 |
| text-embedding-3-large | - | 58.93 | 51.41 | 62.17 | 60.27 | 46.89 | -2.68 | 22.03 | 79.17 | 63.89 | 59.27 | 71.68 |
| Cohere-embed-multilingual-v3.0 | - | 61.12 | 53.23 | 70.50 | 62.95 | 46.89 | -1.89 | 22.74 | 79.88 | 64.07 | 59.16 | 74.80 |
| Gemini Embedding | - | 68.37 | 59.59 | 79.28 | 71.82 | 54.59 | 5.18 | **29.16** | 83.63 | 65.58 | 67.71 | 79.40 |
| Qwen3-Embedding-0.6B | 0.6B | 64.33 | 56.00 | 72.22 | 66.83 | 52.33 | 5.09 | 24.59 | 80.83 | 61.41 | 64.64 | 76.17 |
| Qwen3-Embedding-4B | 4B | 69.45 | 60.86 | 79.36 | 72.33 | 57.15 | **11.56** | 26.77 | 85.05 | 65.08 | 69.60 | 80.86 |
| Qwen3-Embedding-8B | 8B | **70.58** | **61.69** | **80.89** | **74.00** | **57.65** | 10.06 | 28.66 | **86.40** | **65.63** | **70.88** | **81.08** |
| **Qwen3-VL-Embedding-2B** | 2B | 63.87 | 55.84 | 69.51 | 65.86 | 52.50 | 3.87 | 26.08 | 78.50 | 64.80 | 67.12 | 74.29 |
| **Qwen3-VL-Embedding-8B** | 8B | 67.88 | 58.88 | 77.48 | 71.95 | 55.82 | 4.46 | 28.59 | 81.08 | 65.72 | 69.41 | 75.41 |

**Key Observations:**
- `Qwen3-VL-Embedding-8B` achieves 67.88 mean task score, competitive with dedicated text embedding models
- `Qwen3-VL-Embedding-2B` scores 63.87, demonstrating strong text understanding despite multimodal training
- The VL models show slightly lower text-only scores compared to text-specialized `Qwen3-Embedding` variants, which is expected given their multimodal focus
- Strong performance on multilingual classification (28.59 for 8B) indicates effective language generalization

**Sources:** [README.md:346-365]()

---

## Reranking Model Performance

The reranking models are evaluated on retrieval-specific tasks from MMEB-V2, MMTEB, and specialized visual document retrieval benchmarks (JinaVDR and ViDoRe v3). Evaluation uses the `eval_reranker` module, which processes query-document pairs through the reranker model and extracts relevance scores from yes/no token predictions. The reranker template is defined in `reranker_template.jinja`.

### Cross-Benchmark Results

```mermaid
graph TB
    subgraph Benchmarks["Reranking Evaluation Benchmarks"]
        direction TB
        
        MMEBRET["MMEB-V2 Retrieval<br/>Image RET: 12 datasets<br/>Video RET: 5 datasets<br/>VisDoc: 24 datasets"]
        
        MMTEBRET["MMTEB Retrieval<br/>Information retrieval tasks"]
        
        VDRB["Visual Document Retrieval<br/>JinaVDR datasets<br/>ViDoRe v3 datasets"]
    end
    
    subgraph Models["Reranker Models"]
        direction TB
        
        Base2B["Qwen3-VL-Embedding-2B<br/>Baseline embedding"]
        
        Jina["jina-reranker-m0<br/>2B specialized reranker"]
        
        QR2B["Qwen3-VL-Reranker-2B<br/>2B multimodal reranker"]
        
        QR8B["Qwen3-VL-Reranker-8B<br/>8B multimodal reranker"]
    end
    
    MMEBRET -.->|evaluates| Base2B
    MMEBRET -.->|evaluates| Jina
    MMEBRET -.->|evaluates| QR2B
    MMEBRET -.->|evaluates| QR8B
    
    MMTEBRET -.->|evaluates| Base2B
    MMTEBRET -.->|evaluates| QR2B
    MMTEBRET -.->|evaluates| QR8B
    
    VDRB -.->|evaluates| Base2B
    VDRB -.->|evaluates| Jina
    VDRB -.->|evaluates| QR2B
    VDRB -.->|evaluates| QR8B
    
    style Benchmarks fill:#f9f9f9
    style Models fill:#f9f9f9
```

**Sources:** [README.md:428-435]()

### Performance Comparison Table

| Model | Size | MMEB-v2(Retrieval) - Avg | MMEB-v2(Retrieval) - Image | MMEB-v2(Retrieval) - Video | MMEB-v2(Retrieval) - VisDoc | MMTEB(Retrieval) | JinaVDR | ViDoRe(v3) |
|-------|------|--------------------------|----------------------------|----------------------------|------------------------------|------------------|---------|------------|
| Qwen3-VL-Embedding-2B | 2B | 73.4 | 74.8 | 53.6 | 79.2 | 68.1 | 71.0 | 52.9 |
| jina-reranker-m0 | 2B | - | 68.2 | - | 85.2 | - | 82.2 | 57.8 |
| **Qwen3-VL-Reranker-2B** | 2B | 75.1 | 73.8 | 52.1 | 83.4 | 70.0 | 80.9 | 60.8 |
| **Qwen3-VL-Reranker-8B** | 8B | 79.2 | 80.7 | 55.8 | 86.3 | 74.9 | 83.6 | 66.7 |

**Key Observations:**
- `Qwen3-VL-Reranker-8B` achieves **79.2** average MMEB-v2 retrieval score, outperforming the embedding baseline by 5.8 points
- Both reranker variants consistently outperform the base embedding model across all benchmarks
- `Qwen3-VL-Reranker-2B` improves over the specialized `jina-reranker-m0` on most metrics except VisDoc tasks
- Video retrieval remains challenging (52.1-55.8) but shows improvement with larger model size
- Visual document retrieval sees significant gains: 52.9 → 66.7 on ViDoRe v3 for 2B → 8B scaling

**Sources:** [README.md:367-376]()

---

## Performance Scaling Analysis

### Embedding vs Reranking Trade-offs

```mermaid
graph TB
    subgraph Stage1["Stage 1: Embedding Model"]
        direction TB
        
        E2BPerf["Qwen3-VL-Embedding-2B<br/>MMEB: 73.2<br/>MMTEB: 63.87<br/>Retrieval: 73.4"]
        
        E8BPerf["Qwen3-VL-Embedding-8B<br/>MMEB: 77.8 (+4.6)<br/>MMTEB: 67.88 (+4.01)<br/>Retrieval: Not shown"]
        
        E2BPerf -.->|"scale up"| E8BPerf
    end
    
    subgraph Stage2["Stage 2: Reranker Model"]
        direction TB
        
        R2BPerf["Qwen3-VL-Reranker-2B<br/>MMEB RET: 75.1<br/>MMTEB RET: 70.0<br/>JinaVDR: 80.9<br/>ViDoRe: 60.8"]
        
        R8BPerf["Qwen3-VL-Reranker-8B<br/>MMEB RET: 79.2 (+4.1)<br/>MMTEB RET: 74.9 (+4.9)<br/>JinaVDR: 83.6 (+2.7)<br/>ViDoRe: 66.7 (+5.9)"]
        
        R2BPerf -.->|"scale up"| R8BPerf
    end
    
    E2BPerf -->|"refines to"| R2BPerf
    E8BPerf -->|"refines to"| R8BPerf
    
    style Stage1 fill:#f9f9f9
    style Stage2 fill:#f9f9f9
```

**Sources:** [README.md:328-376]()

### Model Size Scaling Efficiency

The following table summarizes performance gains from 2B to 8B variants. These scaling trends are consistent across different evaluation modalities and task types, as measured by the `RankingMetrics` class:

| Model Family | Benchmark | 2B Score | 8B Score | Absolute Gain | Relative Gain |
|--------------|-----------|----------|----------|---------------|---------------|
| Embedding | MMEB-V2 Overall | 73.2 | 77.8 | +4.6 | +6.3% |
| Embedding | MMEB-V2 Image | 75.0 | 80.1 | +5.1 | +6.8% |
| Embedding | MMEB-V2 Video | 61.9 | 67.1 | +5.2 | +8.4% |
| Embedding | MMEB-V2 VisDoc | 79.2 | 82.4 | +3.2 | +4.0% |
| Embedding | MMTEB Mean (Task) | 63.87 | 67.88 | +4.01 | +6.3% |
| Reranker | MMEB-V2 Retrieval Avg | 75.1 | 79.2 | +4.1 | +5.5% |
| Reranker | MMEB-V2 Image RET | 73.8 | 80.7 | +6.9 | +9.3% |
| Reranker | MMEB-V2 Video RET | 52.1 | 55.8 | +3.7 | +7.1% |
| Reranker | MMEB-V2 VisDoc | 83.4 | 86.3 | +2.9 | +3.5% |
| Reranker | MMTEB Retrieval | 70.0 | 74.9 | +4.9 | +7.0% |
| Reranker | JinaVDR | 80.9 | 83.6 | +2.7 | +3.3% |
| Reranker | ViDoRe v3 | 60.8 | 66.7 | +5.9 | +9.7% |

**Key Observations:**
- Consistent scaling behavior across all benchmarks: larger models consistently outperform smaller ones
- Video tasks show higher relative gains (7-8%) compared to image tasks (6-7%), suggesting video understanding benefits more from increased model capacity
- Reranker models show strong gains on challenging benchmarks like ViDoRe v3 (+9.7%) and Image RET (+9.3%)
- Visual document tasks show smaller gains (+3-4%), indicating these tasks may be approaching saturation

**Sources:** [README.md:328-376]()

---

## Competitive Position

### Embedding Model Rankings

On MMEB-V2, `Qwen3-VL-Embedding-8B` achieves:
- **Rank 1** overall with 77.8 score
- **Rank 1** in Image tasks with 80.1
- **Rank 1** in Video tasks with 67.1
- **Rank 2** in VisDoc tasks with 82.4 (after Seed-1.6 at 82.2)

On MMTEB, `Qwen3-VL-Embedding-8B` achieves:
- Competitive performance at 67.88, comparable to specialized text-only models
- Strong multilingual classification (28.59), approaching best-in-class performance

**Sources:** [README.md:328-365]()

### Reranker Model Rankings

For retrieval-specific tasks:
- `Qwen3-VL-Reranker-8B` achieves 79.2 on MMEB-V2 retrieval tasks, significantly outperforming the embedding baseline (73.4)
- On JinaVDR, the 8B reranker scores 83.6, competitive with specialized visual document rerankers
- On ViDoRe v3, the 8B reranker achieves 66.7, showing strong performance on document understanding

**Sources:** [README.md:367-376]()

---

## Metrics Computation

All benchmark scores are computed using standard information retrieval metrics implemented in the `RankingMetrics` class:

```mermaid
graph TB
    subgraph Inputs["Evaluation Inputs"]
        QUERIES["Query embeddings<br/>or reranker scores"]
        DOCS["Document embeddings<br/>or candidate lists"]
        LABELS["Ground truth labels<br/>Relevance judgments"]
    end
    
    subgraph Processing["Score Computation"]
        SIM["compute_similarity<br/>Cosine/dot product"]
        RANK["Ranking generation<br/>Sort by score"]
    end
    
    subgraph MetricTypes["Metric Categories"]
        RECALL["Recall Metrics<br/>Hit@k, Recall@k"]
        PRECISION["Precision Metrics<br/>Precision@k, MAP"]
        RANK_METRICS["Ranking Metrics<br/>NDCG@k, MRR"]
        COMBINED["Combined Metrics<br/>F1@k"]
    end
    
    subgraph Output["Metric Output"]
        PER_DATASET["Per-dataset scores<br/>.json files"]
        AGGREGATED["Aggregated results<br/>Mean across datasets"]
    end
    
    QUERIES --> SIM
    DOCS --> SIM
    SIM --> RANK
    RANK --> RECALL
    RANK --> PRECISION
    RANK --> RANK_METRICS
    RANK --> COMBINED
    LABELS --> RECALL
    LABELS --> PRECISION
    LABELS --> RANK_METRICS
    LABELS --> COMBINED
    
    RECALL --> PER_DATASET
    PRECISION --> PER_DATASET
    RANK_METRICS --> PER_DATASET
    COMBINED --> PER_DATASET
    PER_DATASET --> AGGREGATED
    
    style Processing fill:#f9f9f9
    style MetricTypes fill:#f9f9f9
```

**Metric Definitions:**
- **NDCG@k** (Normalized Discounted Cumulative Gain): Measures ranking quality with position-based discounting
- **MAP** (Mean Average Precision): Average precision across all relevant documents
- **MRR** (Mean Reciprocal Rank): Reciprocal of rank of first relevant document
- **Hit@k**: Binary indicator whether any relevant document appears in top-k
- **Recall@k**: Proportion of relevant documents retrieved in top-k
- **Precision@k**: Proportion of retrieved top-k documents that are relevant
- **F1@k**: Harmonic mean of precision and recall at cutoff k

The `gather_results` function aggregates individual dataset scores into the final benchmark metrics reported in the tables above.

**Sources:** System Diagram 3, [README.md:328-376]()

---

## Reproduction Information

To reproduce these evaluation results:

1. **Download evaluation data:** Use the script at [data/evaluation/mmeb_v2/download_data.sh]() to fetch the MMEB-V2 datasets
2. **Run evaluation:** Execute [scripts/evaluation/mmeb_v2/eval_embedding.sh]() for embedding model evaluation
3. **Collect results:** The scripts automatically evaluate tasks and aggregate results

For detailed instructions, see [Running Evaluations](#5.4).

**Sources:** [README.md:437-456]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/evaluation/mmeb_v2/download_data.sh](data/evaluation/mmeb_v2/download_data.sh)
- [scripts/evaluation/mmeb_v2/eval_embedding.sh](scripts/evaluation/mmeb_v2/eval_embedding.sh)

</details>



This page provides an overview of the evaluation process for Qwen3-VL-Embedding and Qwen3-VL-Reranker models on the MMEB-V2 benchmark. The evaluation system uses a distributed, multi-GPU framework that can scale across multiple nodes to efficiently process 78 datasets across image, video, and visual document modalities.

For detailed steps on data preparation, see [Evaluation Data Setup](#5.4.1). For specific instructions on running embedding or reranker evaluations, see [Running Embedding Evaluation](#5.4.2) and [Running Reranker Evaluation](#5.4.3). For information about the evaluation framework architecture itself, see [MMEB-V2 Evaluation Framework](#5.2).

## Evaluation Overview

The evaluation system is designed around three main components:

1. **Data Acquisition**: Download and prepare MMEB-V2 datasets using [download_data.sh](data/evaluation/mmeb_v2/download_data.sh)
2. **Distributed Execution**: Run evaluations using orchestration scripts with `torchrun` for multi-GPU/multi-node processing
3. **Results Aggregation**: Consolidate metrics across all datasets using `gather_results.py`

The framework supports both single-node and multi-node execution, automatically handles data sharding across GPUs, and produces standardized output formats for embeddings, scores, and predictions.

## Execution Architecture

The following diagram shows how the evaluation scripts orchestrate the evaluation pipeline:

**Evaluation Execution Flow**

```mermaid
graph TB
    subgraph "Entry Points"
        EVAL_EMB_SH["eval_embedding.sh<br/>Script orchestrator"]
        EVAL_RRK_SH["eval_reranker.sh<br/>Script orchestrator"]
    end
    
    subgraph "Environment Setup"
        ENV_VARS["Environment Variables<br/>MASTER_ADDR, MASTER_PORT<br/>RANK, WORLD_SIZE<br/>CUDA_VISIBLE_DEVICES"]
        GPU_DETECT["GPU Detection<br/>nvidia-smi --list-gpus"]
        DIR_CREATE["Directory Creation<br/>mkdir -p OUTPUT_PATH"]
    end
    
    subgraph "Configuration"
        MODEL_PATH["MODEL_NAME_OR_PATH<br/>Command line arg $1"]
        MODALITIES["MODALITIES array<br/>image, video, visdoc"]
        DATA_CONFIG["Dataset Config YAML<br/>image.yaml<br/>video.yaml<br/>visdoc.yaml"]
        BATCH_SIZE["BATCH_SIZE<br/>Default: 16"]
        DATA_BASEDIR["DATA_BASEDIR<br/>data/evaluation/mmeb_v2"]
        OUTPUT_BASEDIR["OUTPUT_BASEDIR<br/>results/evaluation/mmeb_v2"]
    end
    
    subgraph "Distributed Launch"
        TORCHRUN["torchrun command<br/>--nproc_per_node=GPU_COUNT<br/>--nnodes=WORLD_SIZE<br/>--node_rank=RANK<br/>--master_addr=MASTER_ADDR<br/>--master_port=MASTER_PORT"]
        EVAL_MODULE["Python Module<br/>src.evaluation.mmeb_v2.eval_embedding<br/>src.evaluation.mmeb_v2.eval_reranker"]
    end
    
    subgraph "Python Execution"
        EVAL_PY["eval_embedding.py<br/>eval_reranker.py<br/>Main evaluation logic"]
        MODEL_WRAPPER["MMEBEmbeddingModel<br/>Qwen3VLReranker wrapper"]
        DATASET_LOAD["Dataset Loading<br/>AutoEvalPairDataset registry"]
        ENCODE["Encoding Phase<br/>encode_embeddings()<br/>encode_rerank_scores()"]
        METRICS["Metrics Computation<br/>RankingMetrics"]
    end
    
    subgraph "Output Artifacts"
        EMB_PKL["Embeddings<br/>query_emb.pkl<br/>cand_emb.pkl"]
        SCORES_JSON["Scores<br/>scores.json"]
        PRED_JSONL["Predictions<br/>predictions.jsonl"]
    end
    
    subgraph "Post-Processing"
        GATHER["gather_results.py<br/>Consolidation"]
        SUMMARY["summary.json<br/>Aggregated metrics"]
    end
    
    EVAL_EMB_SH --> ENV_VARS
    EVAL_RRK_SH --> ENV_VARS
    ENV_VARS --> GPU_DETECT
    GPU_DETECT --> DIR_CREATE
    
    MODEL_PATH --> EVAL_EMB_SH
    MODEL_PATH --> EVAL_RRK_SH
    MODALITIES --> EVAL_EMB_SH
    DATA_CONFIG --> EVAL_EMB_SH
    BATCH_SIZE --> EVAL_EMB_SH
    DATA_BASEDIR --> EVAL_EMB_SH
    OUTPUT_BASEDIR --> EVAL_EMB_SH
    
    EVAL_EMB_SH --> TORCHRUN
    EVAL_RRK_SH --> TORCHRUN
    TORCHRUN --> EVAL_MODULE
    
    EVAL_MODULE --> EVAL_PY
    EVAL_PY --> MODEL_WRAPPER
    EVAL_PY --> DATASET_LOAD
    MODEL_WRAPPER --> ENCODE
    DATASET_LOAD --> ENCODE
    ENCODE --> METRICS
    
    ENCODE --> EMB_PKL
    METRICS --> SCORES_JSON
    METRICS --> PRED_JSONL
    
    EMB_PKL --> GATHER
    SCORES_JSON --> GATHER
    PRED_JSONL --> GATHER
    GATHER --> SUMMARY
```

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:1-152]()

## Configuration Parameters

The evaluation scripts accept configuration through environment variables and command-line arguments:

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MASTER_ADDR` | `localhost` | Address of the master node for distributed training |
| `MASTER_PORT` | `2277` | Port for inter-node communication |
| `RANK` | `0` | Rank of the current node (0 for master) |
| `WORLD_SIZE` | `1` | Total number of nodes participating in evaluation |
| `CUDA_VISIBLE_DEVICES` | Auto-detected | GPUs to use on current node |

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:16-19](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:31-36]()

### Command-Line Arguments

The script requires one positional argument and passes additional parameters to the Python module:

```bash
./scripts/evaluation/mmeb_v2/eval_embedding.sh <MODEL_NAME_OR_PATH>
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `MODEL_NAME_OR_PATH` | Required | Hugging Face model identifier or local path |
| `--normalize` | `true` | Whether to normalize embeddings |
| `--per_device_eval_batch_size` | `16` | Batch size per GPU device |
| `--dataset_config` | YAML path | Path to dataset configuration file |
| `--encode_output_path` | Directory | Output directory for embeddings and scores |
| `--data_basedir` | `data/evaluation/mmeb_v2` | Base directory containing evaluation datasets |

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:65-114]()

## Modality Processing Loop

The evaluation scripts iterate through multiple modalities, processing each with its own dataset configuration:

**Modality Processing Workflow**

```mermaid
graph LR
    subgraph "Input Configuration"
        MODALITIES_ARR["MODALITIES array<br/>['image', 'video', 'visdoc']"]
    end
    
    subgraph "Iteration Loop"
        FOR_LOOP["for MODALITY in MODALITIES"]
    end
    
    subgraph "Per-Modality Setup"
        CONFIG_PATH["DATA_CONFIG_PATH<br/>scripts/evaluation/mmeb_v2/$MODALITY.yaml"]
        OUTPUT_PATH["OUTPUT_PATH<br/>$BASE_OUTPUT_PATH/$MODALITY/"]
        MKDIR["mkdir -p OUTPUT_PATH<br/>Only on RANK=0"]
    end
    
    subgraph "Execution"
        TORCHRUN_CMD["torchrun launch<br/>with modality-specific config"]
        EVAL_RUN["Python evaluation execution<br/>Per-modality datasets"]
    end
    
    subgraph "Status Check"
        EXIT_CODE["Check exit code $?"]
        SUCCESS["Success: Continue"]
        FAILURE["Failure: exit 1"]
    end
    
    MODALITIES_ARR --> FOR_LOOP
    FOR_LOOP --> CONFIG_PATH
    CONFIG_PATH --> OUTPUT_PATH
    OUTPUT_PATH --> MKDIR
    MKDIR --> TORCHRUN_CMD
    TORCHRUN_CMD --> EVAL_RUN
    EVAL_RUN --> EXIT_CODE
    EXIT_CODE --> SUCCESS
    EXIT_CODE --> FAILURE
    SUCCESS --> FOR_LOOP
```

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:85-127]()

### Dataset Configuration Files

Each modality has a corresponding YAML configuration file that specifies which datasets to evaluate:

- `scripts/evaluation/mmeb_v2/image.yaml` - Image classification, QA, and retrieval tasks
- `scripts/evaluation/mmeb_v2/video.yaml` - Video classification, QA, and moment retrieval tasks
- `scripts/evaluation/mmeb_v2/visdoc.yaml` - Visual document understanding tasks

The `AutoEvalPairDataset` registry reads these YAML files to instantiate the appropriate dataset loaders. See [Dataset Loaders](#5.2.2) for details on the registry pattern.

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:86]()

## Output Structure

The evaluation process generates a structured output directory hierarchy:

```
results/evaluation/mmeb_v2/
└── {MODEL_BASENAME}/
    ├── image/
    │   ├── {dataset_name}/
    │   │   ├── query_emb.pkl
    │   │   ├── cand_emb.pkl
    │   │   ├── scores.json
    │   │   └── predictions.jsonl
    │   └── ...
    ├── video/
    │   └── ...
    ├── visdoc/
    │   └── ...
    └── summary.json
```

### Output File Types

| File | Format | Content | Generated By |
|------|--------|---------|--------------|
| `query_emb.pkl` | Pickle | Query embeddings tensor | `encode_embeddings()` |
| `cand_emb.pkl` | Pickle | Candidate embeddings tensor | `encode_embeddings()` |
| `scores.json` | JSON | Evaluation metrics (hit@k, ndcg@k) | `RankingMetrics` |
| `predictions.jsonl` | JSONL | Per-sample predictions and rankings | `eval_embedding.py` |
| `summary.json` | JSON | Aggregated metrics across all datasets | `gather_results.py` |

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:74-75](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:87]()

## Multi-Node Execution

For large-scale evaluation, the framework supports multi-node distributed execution:

**Multi-Node Execution Pattern**

```mermaid
graph TB
    subgraph "Master Node (RANK=0)"
        M_ENV["Set environment:<br/>MASTER_ADDR=192.168.1.100<br/>MASTER_PORT=2277<br/>RANK=0<br/>WORLD_SIZE=2"]
        M_MKDIR["Create output directories"]
        M_SCRIPT["Run eval_embedding.sh"]
        M_GATHER["Run gather_results.py<br/>Consolidate metrics"]
    end
    
    subgraph "Worker Node (RANK=1)"
        W_ENV["Set environment:<br/>MASTER_ADDR=192.168.1.100<br/>MASTER_PORT=2277<br/>RANK=1<br/>WORLD_SIZE=2"]
        W_SCRIPT["Run eval_embedding.sh"]
        W_WAIT["Wait for master"]
    end
    
    subgraph "Distributed Coordination"
        INIT["torch.distributed.init_process_group<br/>Backend: nccl"]
        BARRIER["Synchronization barriers"]
        DDP["DistributedDataParallel<br/>Data sharding"]
    end
    
    subgraph "Shared Storage"
        OUTPUT["Shared output directory<br/>NFS or distributed filesystem"]
    end
    
    M_ENV --> M_MKDIR
    M_MKDIR --> M_SCRIPT
    M_SCRIPT --> INIT
    
    W_ENV --> W_WAIT
    W_WAIT --> W_SCRIPT
    W_SCRIPT --> INIT
    
    INIT --> BARRIER
    BARRIER --> DDP
    DDP --> OUTPUT
    OUTPUT --> M_GATHER
```

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:14-26](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:56-61]()

### Node Coordination

The script implements careful coordination between nodes:

1. **Directory Creation**: Only the master node (RANK=0) creates output directories [scripts/evaluation/mmeb_v2/eval_embedding.sh:94-96]()
2. **Synchronization**: A 2-second sleep ensures master node completes setup [scripts/evaluation/mmeb_v2/eval_embedding.sh:99]()
3. **Results Gathering**: Only master node runs `gather_results.py` [scripts/evaluation/mmeb_v2/eval_embedding.sh:129-149]()

## Execution Examples

### Single-Node Evaluation

Evaluate on a single machine with all available GPUs:

```bash
# Automatically uses all GPUs
./scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-2B

# Or specify GPUs explicitly
CUDA_VISIBLE_DEVICES=0,1,2,3 ./scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-2B
```

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:46-48]()

### Multi-Node Evaluation

Evaluate across two nodes with 4 GPUs each:

```bash
# On master node (192.168.1.100)
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=0 \
WORLD_SIZE=2 \
./scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-2B

# On worker node (192.168.1.101)
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=1 \
WORLD_SIZE=2 \
./scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-2B
```

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:56-61]()

## Results Aggregation

After all modalities complete, the master node automatically runs `gather_results.py` to consolidate metrics:

```python
# Executed automatically at the end of eval_embedding.sh
python -m src.evaluation.mmeb_v2.gather_results \
    "$BASE_OUTPUT_PATH" \
    --output_dir "$BASE_OUTPUT_PATH"
```

This produces a `summary.json` file containing aggregated metrics across all datasets, making it easy to compare model performance at a glance.

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:140-142]()

## Prerequisites

Before running evaluations, ensure:

1. **Data Download**: MMEB-V2 datasets must be downloaded. See [Evaluation Data Setup](#5.4.1)
2. **Model Access**: Model must be available locally or accessible via Hugging Face Hub
3. **GPU Resources**: At least one CUDA-capable GPU with sufficient VRAM
4. **Disk Space**: Adequate space for evaluation data (~100GB) and output artifacts (~10-50GB depending on model)
5. **Network Setup**: For multi-node execution, nodes must have network connectivity and shared storage

## Error Handling

The scripts implement robust error handling:

- **Exit on Failure**: If any modality evaluation fails, the script exits with code 1 [scripts/evaluation/mmeb_v2/eval_embedding.sh:119-124]()
- **Validation**: Model path argument is required; script prints usage if missing [scripts/evaluation/mmeb_v2/eval_embedding.sh:45-63]()
- **Status Reporting**: Clear success/failure messages with emoji indicators [scripts/evaluation/mmeb_v2/eval_embedding.sh:120](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:122]()

**Sources**: [scripts/evaluation/mmeb_v2/eval_embedding.sh:119-124](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:144-149]()

---

# Page: Evaluation Data Setup

# Evaluation Data Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/evaluation/mmeb_v2/download_data.sh](data/evaluation/mmeb_v2/download_data.sh)

</details>



This document explains how to download and prepare the MMEB-V2 evaluation datasets required for running embedding and reranking evaluations. The data setup is a prerequisite step that must be completed before running any evaluations. For information about running the actual evaluations, see [Running Embedding Evaluation](#5.4.2) and [Running Reranker Evaluation](#5.4.3). For an overview of the MMEB-V2 benchmark and its dataset coverage, see [Benchmark Overview](#5.1).

## Prerequisites

Before downloading evaluation data, ensure the following requirements are met:

**git-lfs Installation**: The download script requires `git-lfs` (Git Large File Storage) to properly download large binary files from the Hugging Face dataset repository. Install it using your package manager:

```bash
# Ubuntu/Debian
apt-get install git-lfs

# macOS
brew install git-lfs
```

**Storage Requirements**: The complete MMEB-V2 dataset requires significant disk space:
- Image tasks: ~20-30 GB (includes MMEB v1 content)
- Video tasks: ~100-150 GB (includes extracted frames)
- Visual document tasks: ~10-20 GB

**Network Requirements**: Stable internet connection for downloading from Hugging Face Hub. The script supports mirror endpoints for regions with restricted access.

Sources: [data/evaluation/mmeb_v2/download_data.sh:1-5]()

## Dataset Structure Overview

The MMEB-V2 evaluation data is organized into three primary categories, each containing task-specific subdirectories. The download script creates the following directory structure:

```mermaid
graph TB
    ROOT["data/evaluation/mmeb_v2/"]
    
    subgraph "Image Tasks"
        IMG_ROOT["image-tasks/"]
        IMG_MMEB["MMEB content<br/>(from mmeb_v1.tar.gz)"]
        IMG_TASKS["Individual dataset dirs:<br/>cifar10, food101, etc."]
    end
    
    subgraph "Video Tasks"
        VID_ROOT["video-tasks/frames/"]
        VID_CLS["video_cls/<br/>(classification tasks)"]
        VID_RET["video_ret/<br/>(retrieval tasks)"]
        VID_MRET["video_mret/<br/>(moment retrieval)"]
        VID_QA["video_qa/<br/>(question answering)"]
    end
    
    subgraph "Visual Document Tasks"
        DOC_ROOT["visdoc-tasks/"]
        DOC_IMG["images/<br/>(document images)"]
    end
    
    subgraph "Download Helper"
        HFD["hfd.sh<br/>(Hugging Face download script)"]
    end
    
    ROOT --> IMG_ROOT
    ROOT --> VID_ROOT
    ROOT --> DOC_ROOT
    ROOT --> HFD
    
    IMG_ROOT --> IMG_MMEB
    IMG_ROOT --> IMG_TASKS
    
    VID_ROOT --> VID_CLS
    VID_ROOT --> VID_RET
    VID_ROOT --> VID_MRET
    VID_ROOT --> VID_QA
    
    DOC_ROOT --> DOC_IMG
```

**Directory Structure Mapping**:

| Category | Directory Path | Contents | Source Archive |
|----------|---------------|----------|----------------|
| Image Tasks | `image-tasks/` | MMEB v1 image datasets | `mmeb_v1.tar.gz` |
| Video Classification | `video-tasks/frames/video_cls/` | Video classification frames | `video_cls.tar.gz` |
| Video Retrieval | `video-tasks/frames/video_ret/` | Video retrieval frames | `video_ret.tar.gz` |
| Moment Retrieval | `video-tasks/frames/video_mret/` | Moment retrieval frames | `video_mret.tar.gz` |
| Video QA | `video-tasks/frames/video_qa/` | Video QA frames | `video_qa.tar.gz-00` to `-04` (split archive) |
| Visual Documents | `visdoc-tasks/images/` | Document images | `visdoc-tasks.images.tar.gz` |

Sources: [data/evaluation/mmeb_v2/download_data.sh:20-42]()

## Download Process

The data download process consists of two main phases: downloading the dataset from Hugging Face Hub and extracting the compressed archives.

### Download Script Execution

Execute the download script from the appropriate directory:

```bash
cd data/evaluation/mmeb_v2/
bash download_data.sh
```

The script performs the following operations:

```mermaid
graph TB
    START["Start download_data.sh"]
    CHECK["Check if hfd.sh exists"]
    DOWNLOAD_HFD["Download hfd.sh<br/>from hf-mirror.com"]
    CHMOD["chmod a+x hfd.sh"]
    EXECUTE_HFD["Execute: ./hfd.sh TIGER-Lab/MMEB-V2<br/>--dataset --local-dir ."]
    HF_DOWNLOAD["Download all archives from<br/>Hugging Face Dataset"]
    EXTRACT_START["Begin extraction phase"]
    
    START --> CHECK
    CHECK -->|"not found"| DOWNLOAD_HFD
    CHECK -->|"exists"| EXECUTE_HFD
    DOWNLOAD_HFD --> CHMOD
    CHMOD --> EXECUTE_HFD
    EXECUTE_HFD --> HF_DOWNLOAD
    HF_DOWNLOAD --> EXTRACT_START
    
    subgraph "Downloaded Archives"
        ARCH_IMG["mmeb_v1.tar.gz"]
        ARCH_VID_CLS["video_cls.tar.gz"]
        ARCH_VID_RET["video_ret.tar.gz"]
        ARCH_VID_MRET["video_mret.tar.gz"]
        ARCH_VID_QA["video_qa.tar.gz-00<br/>through<br/>video_qa.tar.gz-04"]
        ARCH_DOC["visdoc-tasks.images.tar.gz"]
    end
    
    HF_DOWNLOAD --> ARCH_IMG
    HF_DOWNLOAD --> ARCH_VID_CLS
    HF_DOWNLOAD --> ARCH_VID_RET
    HF_DOWNLOAD --> ARCH_VID_MRET
    HF_DOWNLOAD --> ARCH_VID_QA
    HF_DOWNLOAD --> ARCH_DOC
```

**Download Helper (`hfd.sh`)**: The script first checks if `hfd.sh` exists locally. If not found, it downloads this helper script from `https://hf-mirror.com/hfd/hfd.sh` and makes it executable. This tool facilitates downloading datasets from Hugging Face Hub.

**Dataset Source**: The data is downloaded from the `TIGER-Lab/MMEB-V2` dataset repository on Hugging Face Hub using the `--dataset` flag to ensure proper dataset handling.

**Mirror Support**: For regions with restricted access to Hugging Face, uncomment line 18 in [download_data.sh:18]() to use the mirror endpoint:
```bash
HF_ENDPOINT=https://hf-mirror.com ./hfd.sh TIGER-Lab/MMEB-V2 --dataset --local-dir .
```

Sources: [data/evaluation/mmeb_v2/download_data.sh:9-18]()

## Extraction Process

After downloading, the script extracts compressed archives into their respective directory structures. Each task category has specific extraction requirements:

```mermaid
graph TB
    subgraph "Image Tasks Extraction"
        IMG_EXTRACT["pushd image-tasks/"]
        IMG_TAR["tar -xzvf mmeb_v1.tar.gz"]
        IMG_MOVE["mv MMEB/* .<br/>rmdir MMEB"]
        IMG_DONE["Image tasks ready"]
        
        IMG_EXTRACT --> IMG_TAR
        IMG_TAR --> IMG_MOVE
        IMG_MOVE --> IMG_DONE
    end
    
    subgraph "Video Tasks Extraction"
        VID_EXTRACT["pushd video-tasks/frames/"]
        VID_MKDIR["mkdir video_cls<br/>mkdir video_ret"]
        VID_CLS["tar -xzvf video_cls.tar.gz<br/>-C video_cls"]
        VID_RET["tar -xzvf video_ret.tar.gz<br/>-C video_ret"]
        VID_MRET["tar -xzvf video_mret.tar.gz"]
        VID_QA["cat video_qa.tar.gz-0{0..4}<br/>| tar -xzv"]
        VID_DONE["Video tasks ready"]
        
        VID_EXTRACT --> VID_MKDIR
        VID_MKDIR --> VID_CLS
        VID_MKDIR --> VID_RET
        VID_MKDIR --> VID_MRET
        VID_MKDIR --> VID_QA
        VID_CLS --> VID_DONE
        VID_RET --> VID_DONE
        VID_MRET --> VID_DONE
        VID_QA --> VID_DONE
    end
    
    subgraph "Visual Document Extraction"
        DOC_EXTRACT["pushd visdoc-tasks"]
        DOC_TAR["tar -xzvf<br/>visdoc-tasks.images.tar.gz"]
        DOC_DONE["Visdoc tasks ready"]
        
        DOC_EXTRACT --> DOC_TAR
        DOC_TAR --> DOC_DONE
    end
```

### Image Tasks Extraction

The image tasks extraction flattens the directory structure:

1. Navigate to `image-tasks/` directory
2. Extract `mmeb_v1.tar.gz` which creates a `MMEB/` subdirectory
3. Move all contents from `MMEB/` to the parent directory
4. Remove the now-empty `MMEB/` directory

This results in dataset directories being directly under `image-tasks/` rather than nested under `MMEB/`.

Sources: [data/evaluation/mmeb_v2/download_data.sh:20-24]()

### Video Tasks Extraction

Video tasks require explicit directory creation and special handling for split archives:

1. **Directory Creation**: Create `video_cls/` and `video_ret/` directories. The `video_mret/` and `video_qa/` directories are created automatically during extraction.

2. **Classification and Retrieval**: Extract archives directly into their target directories using the `-C` flag:
   ```bash
   tar -xzvf video_cls.tar.gz -C video_cls
   tar -xzvf video_ret.tar.gz -C video_ret
   ```

3. **Split Archive Handling**: The `video_qa` archive is split into multiple parts (`video_qa.tar.gz-00` through `video_qa.tar.gz-04`) due to size constraints. These are concatenated using `cat` with brace expansion and piped to `tar`:
   ```bash
   cat video_qa.tar.gz-0{0..4} | tar -xzv
   ```

Sources: [data/evaluation/mmeb_v2/download_data.sh:26-34]()

### Visual Document Extraction

Visual document extraction is straightforward:

1. Navigate to `visdoc-tasks/` directory
2. Extract `visdoc-tasks.images.tar.gz` which creates the `images/` subdirectory

**Note**: The script contains commented-out lines for additional visdoc archives (`visdoc-tasks.data.tar.gz` and split archives). These are not currently used but may be enabled in future versions.

Sources: [data/evaluation/mmeb_v2/download_data.sh:36-42]()

## Post-Download Verification

After the download script completes successfully, verify the data structure:

**Expected Directory Structure**:
```
data/evaluation/mmeb_v2/
├── hfd.sh
├── image-tasks/
│   ├── cifar10/
│   ├── food101/
│   └── ... (other image datasets)
├── video-tasks/
│   └── frames/
│       ├── video_cls/
│       ├── video_ret/
│       ├── video_mret/
│       └── video_qa/
└── visdoc-tasks/
    └── images/
```

**Verification Checklist**:

| Item | Command | Expected Result |
|------|---------|----------------|
| Image tasks exist | `ls image-tasks/` | Multiple dataset directories (e.g., `cifar10`, `food101`) |
| Video classification frames | `ls video-tasks/frames/video_cls/` | Frame directories for classification tasks |
| Video retrieval frames | `ls video-tasks/frames/video_ret/` | Frame directories for retrieval tasks |
| Video moment retrieval | `ls video-tasks/frames/video_mret/` | Frame directories for moment retrieval |
| Video QA frames | `ls video-tasks/frames/video_qa/` | Frame directories for QA tasks |
| Visual document images | `ls visdoc-tasks/images/` | Document image files |

**Common Issues**:

- **Incomplete extraction**: If directories are missing, re-run the script. The download step will be skipped if archives already exist.
- **Disk space**: Ensure sufficient space before extraction. The extraction process requires temporary space for both archives and extracted files.
- **Permissions**: Ensure write permissions in the `data/evaluation/mmeb_v2/` directory.

Once verification is complete, proceed to [Running Embedding Evaluation](#5.4.2) or [Running Reranker Evaluation](#5.4.3) to execute evaluations using the prepared data.

Sources: [data/evaluation/mmeb_v2/download_data.sh:1-43]()

---

# Page: Running Embedding Evaluation

# Running Embedding Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [scripts/evaluation/mmeb_v2/eval_embedding.sh](scripts/evaluation/mmeb_v2/eval_embedding.sh)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page provides a step-by-step guide for running distributed embedding evaluation on the MMEB-V2 benchmark using the `eval_embedding.sh` script and underlying `eval_embedding.py` module. This covers the practical execution of embedding model evaluation, including distributed setup, command-line usage, and output file formats.

For information about downloading and preparing evaluation datasets, see [Evaluation Data Setup](#5.4.1). For reranker evaluation, see [Running Reranker Evaluation](#5.4.3). For architectural details of the evaluation framework, see [Evaluation Framework Architecture](#5.2.1).

## Overview of Embedding Evaluation Workflow

The embedding evaluation process is orchestrated by [scripts/evaluation/mmeb_v2/eval_embedding.sh]() which spawns distributed processes using `torchrun`. Each process runs [src/evaluation/mmeb_v2/eval_embedding.py]() to encode queries and candidates, compute similarity scores, and calculate ranking metrics.

```mermaid
graph TB
    USER["User executes<br/>eval_embedding.sh"]
    SHELL["eval_embedding.sh<br/>Shell Orchestrator"]
    
    subgraph "Distributed Launch"
        TORCHRUN["torchrun<br/>--nproc_per_node<br/>--nnodes<br/>--node_rank"]
        
        subgraph "Per-Process Execution"
            INIT["DDP Initialization<br/>dist.init_process_group()"]
            LOAD_MODEL["MMEBEmbeddingModel.load()<br/>[eval_embedding.py:131-155]"]
            LOAD_DATA["AutoEvalPairDataset.instantiate()<br/>[eval_embedding.py:183-186]"]
            
            subgraph "Encoding Phase"
                ENCODE_Q["encode_embeddings()<br/>encode_side='qry'<br/>[eval_embedding.py:40-105]"]
                ENCODE_C["encode_embeddings()<br/>encode_side='cand'<br/>[eval_embedding.py:40-105]"]
                GATHER["dist.all_gather()<br/>[eval_embedding.py:88-94]"]
            end
            
            subgraph "Scoring Phase (Rank 0 Only)"
                LOAD_EMB["Load .pkl embeddings<br/>[eval_embedding.py:295-298]"]
                COMPUTE["model.compute_similarity()<br/>[eval_embedding.py:317]"]
                METRICS["RankingMetrics.evaluate()<br/>[eval_embedding.py:368-369]"]
            end
        end
    end
    
    RESULTS["gather_results<br/>Aggregate JSON outputs"]
    OUTPUT["Output Files:<br/>*_qry.pkl<br/>*_tgt.pkl<br/>*_score.json<br/>*_pred.jsonl"]
    
    USER --> SHELL
    SHELL --> |"Loop over modalities"| TORCHRUN
    TORCHRUN --> INIT
    INIT --> LOAD_MODEL
    LOAD_MODEL --> LOAD_DATA
    LOAD_DATA --> ENCODE_Q
    ENCODE_Q --> ENCODE_C
    ENCODE_Q --> GATHER
    ENCODE_C --> GATHER
    GATHER --> LOAD_EMB
    LOAD_EMB --> COMPUTE
    COMPUTE --> METRICS
    METRICS --> OUTPUT
    SHELL --> |"Rank 0 only"| RESULTS
    OUTPUT --> RESULTS
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:1-152](), [src/evaluation/mmeb_v2/eval_embedding.py:107-391]()

## Command-Line Usage

### Basic Single-Node Execution

The simplest usage runs evaluation on a single machine with all available GPUs:

```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh <model_path>
```

**Example:**
```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-2B
```

The script automatically detects available GPUs and uses all of them. If you want to restrict GPU usage, set `CUDA_VISIBLE_DEVICES`:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 bash scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-2B
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:45-63](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:31-40]()

### Multi-Node Distributed Execution

For evaluation across multiple machines, configure distributed environment variables on each node:

**On Master Node (Rank 0):**
```bash
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=0 \
WORLD_SIZE=2 \
bash scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-8B
```

**On Worker Node (Rank 1):**
```bash
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=1 \
WORLD_SIZE=2 \
bash scripts/evaluation/mmeb_v2/eval_embedding.sh Qwen/Qwen3-VL-Embedding-8B
```

| Environment Variable | Description | Default |
|---------------------|-------------|---------|
| `MASTER_ADDR` | IP address of the master node | `localhost` |
| `MASTER_PORT` | Communication port for DDP | `2277` |
| `RANK` | Current node's rank (0-indexed) | `0` |
| `WORLD_SIZE` | Total number of nodes | `1` |

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:14-26](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:56-61]()

## Evaluation Configuration

### Modalities and Dataset Configs

The evaluation script processes three modalities in sequence, each configured by a YAML file:

```mermaid
graph LR
    SHELL["eval_embedding.sh"]
    
    subgraph "Modality Loop"
        IMG["image.yaml<br/>Classification, QA,<br/>Text-to-Image,<br/>Image-to-Text"]
        VID["video.yaml<br/>ActivityNet, DiDeMo,<br/>EgoSchema, etc."]
        DOC["visdoc.yaml<br/>Document retrieval<br/>tasks"]
    end
    
    OUTPUT["results/evaluation/mmeb_v2/<br/>{model_name}/{modality}/"]
    
    SHELL --> |"MODALITY in (image, video, visdoc)"| IMG
    SHELL --> |"Loop iteration"| VID
    SHELL --> |"Loop iteration"| DOC
    
    IMG --> OUTPUT
    VID --> OUTPUT
    DOC --> OUTPUT
```

The modalities are defined at [scripts/evaluation/mmeb_v2/eval_embedding.sh:69]():

```bash
MODALITIES=("image" "video" "visdoc")
```

Each YAML config file (e.g., `scripts/evaluation/mmeb_v2/image.yaml`) contains dataset definitions with metadata like `data_path`, `image_root`, `eval_type`, and `metrics`.

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:69-72](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:85-127]()

### Batch Size and Performance Tuning

The per-device batch size defaults to 16, controlled at [scripts/evaluation/mmeb_v2/eval_embedding.sh:68](). You can modify this based on GPU memory:

| Model Size | Recommended Batch Size | GPU Memory |
|-----------|----------------------|------------|
| 2B | 16-32 | 24GB+ |
| 8B | 8-16 | 40GB+ |

The batch size is passed to the Python script via `--per_device_eval_batch_size` at [scripts/evaluation/mmeb_v2/eval_embedding.sh:110]().

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:68](), [scripts/evaluation/mmeb_v2/eval_embedding.sh:101-114]()

## Distributed Execution Architecture

The evaluation uses PyTorch Distributed Data Parallel (DDP) with the NCCL backend for efficient multi-GPU and multi-node execution.

```mermaid
graph TB
    subgraph "Initialization Phase"
        ENV["Environment Setup<br/>LOCAL_RANK, RANK,<br/>WORLD_SIZE<br/>[eval_embedding.py:108-115]"]
        DDP_INIT["dist.init_process_group()<br/>backend='nccl'<br/>timeout=60min<br/>[eval_embedding.py:112]"]
        CUDA["torch.cuda.set_device(local_rank)<br/>[eval_embedding.py:110]"]
    end
    
    subgraph "Model Loading Strategy"
        RANK0_LOAD["Rank 0: Load model<br/>MMEBEmbeddingModel.load()<br/>[eval_embedding.py:131-139]"]
        BARRIER1["torch.distributed.barrier()<br/>[eval_embedding.py:142-143]"]
        OTHER_LOAD["Rank N: Load from cache<br/>with random sleep<br/>[eval_embedding.py:146-155]"]
    end
    
    subgraph "Data Splitting"
        PAD["pad_dataset_to_divisible()<br/>Ensure divisibility by world_size<br/>[eval_embedding.py:26-36]"]
        SPLIT["split_dataset_by_node()<br/>Assign shard to each rank<br/>[eval_embedding.py:193-194]"]
    end
    
    subgraph "Encoding with Synchronization"
        LOCAL_ENC["Each rank: encode_embeddings()<br/>Process local shard<br/>[eval_embedding.py:55-73]"]
        ALL_GATHER["dist.all_gather()<br/>Collect embeddings from all ranks<br/>[eval_embedding.py:88-94]"]
        TRUNCATE["Rank 0: Truncate padding<br/>Return original dataset size<br/>[eval_embedding.py:100-101]"]
    end
    
    ENV --> DDP_INIT
    DDP_INIT --> CUDA
    CUDA --> RANK0_LOAD
    RANK0_LOAD --> BARRIER1
    BARRIER1 --> OTHER_LOAD
    OTHER_LOAD --> PAD
    PAD --> SPLIT
    SPLIT --> LOCAL_ENC
    LOCAL_ENC --> ALL_GATHER
    ALL_GATHER --> TRUNCATE
```

### Key Distributed Components

**Process Group Initialization**
[src/evaluation/mmeb_v2/eval_embedding.py:111-112]() initializes the DDP process group with a 60-minute timeout:
```python
dist.init_process_group(backend="nccl", timeout=timedelta(minutes=60))
```

**Dataset Padding and Sharding**
To ensure even distribution across GPUs, datasets are padded to be divisible by `world_size` at [src/evaluation/mmeb_v2/eval_embedding.py:26-36](). Each rank then receives a shard via `split_dataset_by_node` at [src/evaluation/mmeb_v2/eval_embedding.py:193-194]().

**Collective Communication**
After local encoding, `dist.all_gather` at [src/evaluation/mmeb_v2/eval_embedding.py:88-94]() synchronizes embeddings across all ranks. Only rank 0 saves the final results.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:107-156](), [src/evaluation/mmeb_v2/eval_embedding.py:26-36](), [src/evaluation/mmeb_v2/eval_embedding.py:87-105]()

## Encoding Process

The encoding phase generates embeddings for queries and candidates separately using the `encode_embeddings` function.

```mermaid
graph TB
    subgraph "Query Encoding"
        QRY_DS["eval_qry_dataset<br/>Distributed shard<br/>[eval_embedding.py:193]"]
        QRY_COLLATOR["MultimodalEvalDataCollator<br/>encode_side='qry'<br/>[eval_embedding.py:207]"]
        QRY_LOADER["DataLoader<br/>batch_size, shuffle=False<br/>[eval_embedding.py:208-215]"]
        QRY_ENCODE["encode_embeddings()<br/>model.encode_input()<br/>[eval_embedding.py:216-222]"]
        QRY_OUTPUT["{dataset_name}_qry.pkl<br/>numpy array [Nq, D]<br/>{dataset_name}_info.jsonl<br/>metadata per query"]
    end
    
    subgraph "Candidate Encoding"
        CAND_DS["eval_cand_dataset<br/>generate_cand_dataset()<br/>[eval_embedding.py:186]"]
        CAND_COLLATOR["MultimodalEvalDataCollator<br/>encode_side='cand'<br/>[eval_embedding.py:243]"]
        CAND_LOADER["DataLoader<br/>batch_size, shuffle=False<br/>[eval_embedding.py:244-251]"]
        CAND_ENCODE["encode_embeddings()<br/>model.encode_input()<br/>[eval_embedding.py:252-258]"]
        CAND_OUTPUT["{dataset_name}_tgt.pkl<br/>Dict: cand_id -> embedding<br/>[eval_embedding.py:264-268]"]
    end
    
    QRY_DS --> QRY_COLLATOR
    QRY_COLLATOR --> QRY_LOADER
    QRY_LOADER --> QRY_ENCODE
    QRY_ENCODE --> QRY_OUTPUT
    
    CAND_DS --> CAND_COLLATOR
    CAND_COLLATOR --> CAND_LOADER
    CAND_LOADER --> CAND_ENCODE
    CAND_ENCODE --> CAND_OUTPUT
```

### Encode Function Details

The `encode_embeddings` function at [src/evaluation/mmeb_v2/eval_embedding.py:39-105]() performs the following:

1. **Local Encoding:** Each rank processes its data shard with `model.encode_input()` at [src/evaluation/mmeb_v2/eval_embedding.py:70]()
2. **Autocast:** Uses `torch.autocast(dtype=torch.bfloat16)` for memory efficiency at [src/evaluation/mmeb_v2/eval_embedding.py:69]()
3. **Metadata Collection:** Stores ground truth labels and candidate IDs at [src/evaluation/mmeb_v2/eval_embedding.py:76-79]()
4. **DDP Gathering:** Synchronizes results with `dist.all_gather` at [src/evaluation/mmeb_v2/eval_embedding.py:88-94]()
5. **Padding Removal:** Truncates to original dataset size at [src/evaluation/mmeb_v2/eval_embedding.py:100-101]()

**Progress Monitoring:**
Only the main process (LOCAL_RANK=0) displays a tqdm progress bar, controlled at [src/evaluation/mmeb_v2/eval_embedding.py:61-66]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-105](), [src/evaluation/mmeb_v2/eval_embedding.py:204-238](), [src/evaluation/mmeb_v2/eval_embedding.py:240-272]()

## Similarity Computation and Ranking

After encoding, rank 0 computes similarity scores and rankings. The evaluation supports two modes: global retrieval and local ranking.

```mermaid
graph TB
    LOAD_QRY["Load query embeddings<br/>pickle.load(qry_pkl)<br/>[eval_embedding.py:295-296]"]
    LOAD_CAND["Load candidate embeddings<br/>pickle.load(tgt_pkl)<br/>[eval_embedding.py:297-298]"]
    LOAD_INFO["Load metadata<br/>json.loads(info.jsonl)<br/>[eval_embedding.py:300]"]
    
    TO_TENSOR["Convert to torch tensors<br/>.to(device)<br/>[eval_embedding.py:306]"]
    
    CHECK_TYPE{"eval_type<br/>from YAML config<br/>[eval_embedding.py:308]"}
    
    subgraph "Global Retrieval"
        GLOBAL_EMBED["Stack all candidate embeddings<br/>cand_tensor [Nc, D]<br/>[eval_embedding.py:311-313]"]
        GLOBAL_SIM["model.compute_similarity()<br/>scores [Nq, Nc]<br/>[eval_embedding.py:317]"]
        GLOBAL_SORT["torch.sort(descending=True)<br/>ranked_indices<br/>[eval_embedding.py:319]"]
    end
    
    subgraph "Local Ranking"
        LOCAL_LOOP["For each query"]
        LOCAL_CAND["Get candidate subset<br/>from gt_info['cand_names']<br/>[eval_embedding.py:345-347]"]
        LOCAL_SIM["model.compute_similarity()<br/>sim_scores [1, Nc]<br/>[eval_embedding.py:351]"]
        LOCAL_SORT["torch.sort(descending=True)<br/>ranked_idx<br/>[eval_embedding.py:352]"]
    end
    
    METRICS["RankingMetrics.evaluate()<br/>NDCG, MAP, MRR, etc.<br/>[eval_embedding.py:368-369]"]
    SAVE_SCORE["{dataset_name}_score.json<br/>Metrics dictionary<br/>[eval_embedding.py:375-376]"]
    SAVE_PRED["{dataset_name}_pred.jsonl<br/>Predictions per query<br/>[eval_embedding.py:379-381]"]
    
    LOAD_QRY --> TO_TENSOR
    LOAD_CAND --> TO_TENSOR
    LOAD_INFO --> CHECK_TYPE
    TO_TENSOR --> CHECK_TYPE
    
    CHECK_TYPE --> |"eval_type='global'"| GLOBAL_EMBED
    GLOBAL_EMBED --> GLOBAL_SIM
    GLOBAL_SIM --> GLOBAL_SORT
    GLOBAL_SORT --> METRICS
    
    CHECK_TYPE --> |"eval_type='local'"| LOCAL_LOOP
    LOCAL_LOOP --> LOCAL_CAND
    LOCAL_CAND --> LOCAL_SIM
    LOCAL_SIM --> LOCAL_SORT
    LOCAL_SORT --> METRICS
    
    METRICS --> SAVE_SCORE
    METRICS --> SAVE_PRED
```

### Global vs. Local Evaluation

**Global Retrieval** (default): Each query ranks against all candidates in the corpus. The similarity matrix has shape `[num_queries, num_candidates]`. This is used for most retrieval tasks at [src/evaluation/mmeb_v2/eval_embedding.py:309-337]().

**Local Ranking**: Each query ranks against a pre-defined candidate set specified in `gt_info['cand_names']`. This is more memory-efficient and used for classification-like tasks at [src/evaluation/mmeb_v2/eval_embedding.py:339-364]().

The mode is determined by the `eval_type` field in the dataset YAML configuration.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:274-384](), [src/evaluation/mmeb_v2/eval_embedding.py:308-364]()

## Output Files

The evaluation generates multiple output files per dataset:

| File Pattern | Description | Format | Location |
|-------------|-------------|--------|----------|
| `{dataset}_qry.pkl` | Query embeddings | Pickle: numpy array `[Nq, D]` | [eval_embedding.py:227-228]() |
| `{dataset}_tgt.pkl` | Candidate embeddings | Pickle: Dict `{cand_id: embedding}` | [eval_embedding.py:267-268]() |
| `{dataset}_info.jsonl` | Query metadata | JSONL: ground truth labels, cand_names | [eval_embedding.py:231-233]() |
| `{dataset}_score.json` | Evaluation metrics | JSON: NDCG, MAP, MRR, Hit, etc. | [eval_embedding.py:375-376]() |
| `{dataset}_pred.jsonl` | Prediction rankings | JSONL: complete ranked candidate lists | [eval_embedding.py:379-381]() |

### Output Directory Structure

```
results/evaluation/mmeb_v2/
└── {model_name}/
    ├── image/
    │   ├── imagenet_qry.pkl
    │   ├── imagenet_tgt.pkl
    │   ├── imagenet_info.jsonl
    │   ├── imagenet_score.json
    │   ├── imagenet_pred.jsonl
    │   └── ...
    ├── video/
    │   ├── activitynetqa_qry.pkl
    │   └── ...
    ├── visdoc/
    │   └── ...
    └── summary.json  # Generated by gather_results
```

The base output path is constructed at [scripts/evaluation/mmeb_v2/eval_embedding.sh:74]():
```bash
BASE_OUTPUT_PATH="$OUTPUT_BASEDIR/$MODEL_BASENAME"
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:72-80](), [src/evaluation/mmeb_v2/eval_embedding.py:169-171](), [src/evaluation/mmeb_v2/eval_embedding.py:224-233](), [src/evaluation/mmeb_v2/eval_embedding.py:260-269](), [src/evaluation/mmeb_v2/eval_embedding.py:375-381]()

## Results Aggregation

After all modalities complete, rank 0 runs the `gather_results` module to aggregate scores across datasets:

```bash
python -m src.evaluation.mmeb_v2.gather_results \
    "$BASE_OUTPUT_PATH" \
    --output_dir "$BASE_OUTPUT_PATH"
```

This script is invoked at [scripts/evaluation/mmeb_v2/eval_embedding.sh:140-142]() and produces a `summary.json` file containing average scores across all datasets.

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:129-149]()

## Caching and Resumption

The evaluation script implements intelligent caching to avoid redundant computation:

1. **Embedding Cache:** If `{dataset}_qry.pkl` and `{dataset}_tgt.pkl` exist, encoding is skipped at [src/evaluation/mmeb_v2/eval_embedding.py:173-174]()
2. **Score Cache:** If both `{dataset}_score.json` and `{dataset}_pred.jsonl` exist and are valid, scoring is skipped at [src/evaluation/mmeb_v2/eval_embedding.py:280-291]()

This allows for:
- Resuming interrupted evaluations
- Re-computing scores with different metrics without re-encoding
- Sharing embeddings across multiple evaluation runs

To force re-computation, delete the relevant cache files before running the script.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:173-174](), [src/evaluation/mmeb_v2/eval_embedding.py:279-292]()

## Troubleshooting

### Common Issues

**Out of Memory (OOM)**
- Reduce `BATCH_SIZE` in [scripts/evaluation/mmeb_v2/eval_embedding.sh:68]()
- Reduce number of GPUs with `CUDA_VISIBLE_DEVICES`
- Use 2B model instead of 8B

**DDP Timeout**
- Increase timeout in [src/evaluation/mmeb_v2/eval_embedding.py:112]()
- Check network connectivity between nodes
- Verify firewall allows traffic on `MASTER_PORT`

**NCCL Errors**
- Ensure all nodes have identical CUDA and NCCL versions
- Verify `MASTER_ADDR` is reachable from all worker nodes
- Check that `RANK` and `WORLD_SIZE` are correctly set

**Dataset Loading Failures**
- Verify datasets are downloaded (see [Evaluation Data Setup](#5.4.1))
- Check that `DATA_BASEDIR` in [scripts/evaluation/mmeb_v2/eval_embedding.sh:71]() points to correct location
- Review error messages at [src/evaluation/mmeb_v2/eval_embedding.py:197-202]()

**Sources:** [scripts/evaluation/mmeb_v2/eval_embedding.sh:68](), [src/evaluation/mmeb_v2/eval_embedding.py:112](), [src/evaluation/mmeb_v2/eval_embedding.py:197-202]()

---

# Page: Running Reranker Evaluation

# Running Reranker Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_embedding.sh](scripts/evaluation/mmeb_v2/eval_embedding.sh)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)

</details>



This page provides a step-by-step guide for running distributed reranker evaluation using the MMEB-V2 framework. This evaluation measures how well the reranker model scores and ranks candidate documents for retrieval tasks.

**Scope**: This guide covers the practical execution of reranker evaluation using [scripts/evaluation/mmeb_v2/eval_reranker.sh](). For information about downloading evaluation datasets, see [Evaluation Data Setup](#5.4.1). For information about using the reranker for inference, see [Reranking Documents](#4.1.2) and [vLLM Reranking](#4.2.2). For details on the evaluation framework architecture, see [Evaluation Framework Architecture](#5.2.1).

## Overview

Reranker evaluation differs from embedding evaluation in that it requires pre-computed embeddings and candidate sets from the embedding model. The reranker then scores these candidates to produce final rankings, which are evaluated against ground truth relevance judgments.

**Evaluation Flow**:

```mermaid
graph LR
    subgraph "Prerequisites"
        EMB_EVAL["Embedding Evaluation<br/>(eval_embedding.sh)"]
        EMB_OUTPUT["Embedding Outputs<br/>.pkl files"]
    end
    
    subgraph "Reranker Evaluation"
        SCRIPT["eval_reranker.sh"]
        CONFIG["Dataset Config<br/>image/video/visdoc_retrieval.yaml"]
        MODEL["Reranker Model<br/>Qwen3-VL-Reranker-2B/8B"]
    end
    
    subgraph "Execution"
        TORCHRUN["torchrun<br/>DDP Launch"]
        EVAL_MOD["src.evaluation.mmeb_v2.eval_reranker"]
        WORKERS["Worker Processes<br/>Per-GPU Processing"]
    end
    
    subgraph "Outputs"
        SCORES["Rerank Scores<br/>.json files"]
        GATHER["gather_results"]
        METRICS["Aggregated Metrics<br/>NDCG@10, MAP, MRR"]
    end
    
    EMB_EVAL --> EMB_OUTPUT
    EMB_OUTPUT --> SCRIPT
    CONFIG --> SCRIPT
    MODEL --> SCRIPT
    
    SCRIPT --> TORCHRUN
    TORCHRUN --> EVAL_MOD
    EVAL_MOD --> WORKERS
    
    WORKERS --> SCORES
    SCORES --> GATHER
    GATHER --> METRICS
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]()

## Prerequisites

Before running reranker evaluation, you must:

1. **Download evaluation datasets** (see [Evaluation Data Setup](#5.4.1))
2. **Run embedding evaluation** to generate candidate sets:
   ```bash
   bash scripts/evaluation/mmeb_v2/eval_embedding.sh \
       Qwen/Qwen3-VL-Embedding-2B \
       results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
   ```
3. **Download the reranker model**:
   ```bash
   huggingface-cli download Qwen/Qwen3-VL-Reranker-2B --local-dir models/Qwen3-VL-Reranker-2B
   ```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:45-67]()

## Reranker Evaluation Architecture

The reranker evaluation pipeline processes pre-computed candidate sets through the reranker model to produce relevance scores:

```mermaid
graph TB
    subgraph "Input Processing"
        EMB_PKL["Embedding Output<br/>encode_output_path/<modality>/*.pkl"]
        CONFIG_YAML["Dataset Config<br/>*_retrieval.yaml"]
        TOPK["Top-K Setting<br/>default: 100"]
    end
    
    subgraph "Data Loading"
        DATASET_LOADER["Dataset Loader"]
        CANDIDATE_FILTER["Filter to Top-K Candidates"]
        COLLATOR["MultimodalEvalDataCollator"]
    end
    
    subgraph "Model Processing"
        RERANKER["Qwen3VLForSequenceClassification"]
        TEMPLATE["reranker_template.jinja<br/>Query+Document Formatting"]
        FORWARD["Forward Pass"]
        SCORES_EXTRACT["Extract yes/no Probabilities"]
    end
    
    subgraph "Output Generation"
        SCORE_FILES["Per-Dataset Scores<br/>.json files"]
        RANK_LISTS["Reranked Results"]
        METRICS_CALC["Metrics Calculation<br/>NDCG, MAP, MRR"]
    end
    
    EMB_PKL --> CANDIDATE_FILTER
    CONFIG_YAML --> DATASET_LOADER
    TOPK --> CANDIDATE_FILTER
    
    DATASET_LOADER --> CANDIDATE_FILTER
    CANDIDATE_FILTER --> COLLATOR
    
    COLLATOR --> TEMPLATE
    TEMPLATE --> RERANKER
    RERANKER --> FORWARD
    FORWARD --> SCORES_EXTRACT
    
    SCORES_EXTRACT --> SCORE_FILES
    SCORE_FILES --> RANK_LISTS
    RANK_LISTS --> METRICS_CALC
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:88-132](), [examples/reranker_template.jinja:1-7]()

## Command-Line Arguments

The `eval_reranker.sh` script accepts two required positional arguments and uses environment variables for distributed configuration:

### Positional Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `model_path` | Path to reranker model (local or HuggingFace Hub) | `Qwen/Qwen3-VL-Reranker-2B` |
| `encode_output_path` | Path to embedding evaluation outputs | `results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B` |

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CUDA_VISIBLE_DEVICES` | All GPUs | GPUs to use (e.g., `0,1,2,3`) |
| `MASTER_ADDR` | `localhost` | Master node address for multi-node |
| `MASTER_PORT` | `2277` | Communication port |
| `RANK` | `0` | Node rank (0 for master) |
| `WORLD_SIZE` | `1` | Total number of nodes |

### Script Configuration

The script configures these parameters internally at [scripts/evaluation/mmeb_v2/eval_reranker.sh:69-74]():

```bash
TOPK=100                                    # Number of candidates to rerank
BATCH_SIZE=16                               # Per-device batch size
MODALITIES=("image" "video" "visdoc")       # Modalities to evaluate
DATA_BASEDIR=data/evaluation/mmeb_v2        # Dataset directory
OUTPUT_BASEDIR=results/evaluation/mmeb_v2   # Output directory
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:14-74]()

## Running Single-Node Evaluation

### Basic Single-Node Execution

To run reranker evaluation on a single node with all available GPUs:

```bash
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

This will:
1. Detect all available GPUs using `nvidia-smi`
2. Launch distributed evaluation across all GPUs using `torchrun`
3. Process image, video, and visual document modalities sequentially
4. Gather and aggregate results on the master process

### Specifying GPUs

To use specific GPUs (e.g., GPUs 0 and 1):

```bash
CUDA_VISIBLE_DEVICES=0,1 bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

### Using Local Models

To use a locally downloaded model:

```bash
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    models/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:31-83]()

## Distributed Execution Flow

The script executes `torchrun` for each modality with distributed configuration:

```mermaid
graph TB
    subgraph "Master Node (RANK=0)"
        SHELL_MASTER["eval_reranker.sh"]
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        GATHER_MASTER["gather_results<br/>Aggregation"]
    end
    
    subgraph "Worker Node (RANK=1)"
        SHELL_WORKER["eval_reranker.sh"]
        GPU2["GPU 2"]
        GPU3["GPU 3"]
    end
    
    subgraph "Distributed Launch"
        TORCHRUN_M["torchrun<br/>--nproc_per_node=2<br/>--node_rank=0"]
        TORCHRUN_W["torchrun<br/>--nproc_per_node=2<br/>--node_rank=1"]
    end
    
    subgraph "Evaluation Module"
        EVAL_RERANKER["src.evaluation.mmeb_v2.eval_reranker"]
        DDP["PyTorch DDP<br/>NCCL Backend"]
        DATA_SPLIT["Data Sharding<br/>Per-Process"]
    end
    
    subgraph "Outputs"
        OUT_0["results/.../image/dataset_0.json"]
        OUT_1["results/.../image/dataset_1.json"]
        OUT_2["results/.../video/dataset_0.json"]
        OUT_3["results/.../visdoc/dataset_0.json"]
    end
    
    SHELL_MASTER --> TORCHRUN_M
    SHELL_WORKER --> TORCHRUN_W
    
    TORCHRUN_M --> EVAL_RERANKER
    TORCHRUN_W --> EVAL_RERANKER
    
    EVAL_RERANKER --> DDP
    DDP --> DATA_SPLIT
    
    DATA_SPLIT --> GPU0
    DATA_SPLIT --> GPU1
    DATA_SPLIT --> GPU2
    DATA_SPLIT --> GPU3
    
    GPU0 --> OUT_0
    GPU1 --> OUT_1
    GPU0 --> OUT_2
    GPU2 --> OUT_3
    
    OUT_0 --> GATHER_MASTER
    OUT_1 --> GATHER_MASTER
    OUT_2 --> GATHER_MASTER
    OUT_3 --> GATHER_MASTER
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:105-122]()

## Running Multi-Node Evaluation

For large-scale evaluation across multiple nodes:

### On Master Node (Rank 0)

```bash
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=0 \
WORLD_SIZE=2 \
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

### On Worker Node (Rank 1)

```bash
MASTER_ADDR=192.168.1.100 \
MASTER_PORT=2277 \
RANK=1 \
WORLD_SIZE=2 \
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

**Important**: 
- All nodes must have access to the same `encode_output_path` (e.g., via shared filesystem)
- The master node (rank 0) creates output directories and gathers final results
- Worker nodes participate in processing but skip result aggregation

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:50-62](), [scripts/evaluation/mmeb_v2/eval_reranker.sh:98-103]()

## The eval_reranker Module

The Python module `src.evaluation.mmeb_v2.eval_reranker` performs the actual evaluation. The `torchrun` command invokes it with these key arguments:

```bash
torchrun \
    --nproc_per_node=$GPU_COUNT \
    --nnodes=$WORLD_SIZE \
    --node_rank=$RANK \
    --master_addr=$MASTER_ADDR \
    --master_port=$MASTER_PORT \
    -m src.evaluation.mmeb_v2.eval_reranker \
    --per_device_eval_batch_size 16 \
    --model_name_or_path "Qwen/Qwen3-VL-Reranker-2B" \
    --dataset_config "scripts/evaluation/mmeb_v2/image_retrieval.yaml" \
    --encode_output_path "results/.../Qwen3-VL-Embedding-2B/image/" \
    --rerank_output_path "results/.../Qwen3-VL-Reranker-2B/image/" \
    --data_basedir "data/evaluation/mmeb_v2" \
    --topk 100
```

### Reranker Processing Flow

```mermaid
graph LR
    subgraph "Input"
        QUERY["Query"]
        CANDIDATES["Top-K Candidates<br/>from Embedding"]
    end
    
    subgraph "Template Application"
        JINJA["reranker_template.jinja"]
        INSTRUCT["Instruction"]
        FORMATTED["Formatted Prompt"]
    end
    
    subgraph "Model Inference"
        MODEL["Qwen3VLForSequenceClassification"]
        LOGITS["Classification Logits<br/>[no, yes]"]
        SOFTMAX["Softmax"]
        PROB["Relevance Score<br/>P(yes)"]
    end
    
    subgraph "Output"
        RANKING["Reranked List<br/>Sorted by P(yes)"]
    end
    
    QUERY --> JINJA
    CANDIDATES --> JINJA
    INSTRUCT --> JINJA
    
    JINJA --> FORMATTED
    FORMATTED --> MODEL
    
    MODEL --> LOGITS
    LOGITS --> SOFTMAX
    SOFTMAX --> PROB
    
    PROB --> RANKING
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:105-122](), [examples/reranker_template.jinja:1-7]()

## Template Format

The reranker uses a Jinja template to format query-document pairs. The template at [examples/reranker_template.jinja:1-7]() follows this structure:

```jinja
<|im_start|>system
Judge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>
<|im_start|>user
<Instruct>: {{ instruction }}<Query>:{{ query_content }}
<Document>:{{ doc_content }}<|im_end|>
<|im_start|>assistant
{{ "" }}
```

The model generates logits for `["no", "yes"]` tokens, and the probability of `"yes"` serves as the relevance score.

Sources: [examples/reranker_template.jinja:1-7](), [examples/reranker_vllm.ipynb:99-106]()

## Output Structure

After evaluation completes, the output directory contains:

```
results/evaluation/mmeb_v2/Qwen3-VL-Reranker-2B/
├── image/
│   ├── dataset1_scores.json
│   ├── dataset2_scores.json
│   └── ...
├── video/
│   ├── dataset1_scores.json
│   └── ...
├── visdoc/
│   ├── dataset1_scores.json
│   └── ...
└── results.json  # Aggregated metrics (created by gather_results)
```

### Score File Format

Each `*_scores.json` file contains relevance scores for query-document pairs:

```json
{
  "dataset_name": "example_dataset",
  "scores": {
    "query_id_1": {
      "doc_id_1": 0.95,
      "doc_id_2": 0.82,
      "doc_id_3": 0.45
    },
    "query_id_2": {
      "doc_id_1": 0.73,
      "doc_id_2": 0.91
    }
  }
}
```

### Aggregated Results

The `gather_results` module produces `results.json` with metrics across all datasets:

```json
{
  "image": {
    "dataset1": {
      "NDCG@10": 0.7234,
      "MAP@10": 0.6891,
      "MRR@10": 0.7456,
      "Precision@1": 0.8123
    }
  },
  "video": { ... },
  "visdoc": { ... },
  "average": {
    "NDCG@10": 0.6987,
    "MAP@10": 0.6543
  }
}
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:134-154]()

## Result Gathering Process

The script automatically gathers results on the master node (rank 0):

```mermaid
graph TB
    subgraph "Individual Results"
        IMG["image/<br/>dataset_scores.json"]
        VID["video/<br/>dataset_scores.json"]
        DOC["visdoc/<br/>dataset_scores.json"]
    end
    
    subgraph "gather_results Module"
        LOAD["Load All Score Files"]
        COMPUTE["Compute Metrics<br/>NDCG, MAP, MRR, Precision, Recall"]
        AGGREGATE["Aggregate Across Datasets"]
    end
    
    subgraph "Final Output"
        RESULTS["results.json<br/>All Metrics"]
        SUMMARY["Console Output<br/>Tabulated Results"]
    end
    
    IMG --> LOAD
    VID --> LOAD
    DOC --> LOAD
    
    LOAD --> COMPUTE
    COMPUTE --> AGGREGATE
    
    AGGREGATE --> RESULTS
    AGGREGATE --> SUMMARY
```

The gathering happens at [scripts/evaluation/mmeb_v2/eval_reranker.sh:145-147]():

```bash
python -m src.evaluation.mmeb_v2.gather_results \
    "$BASE_OUTPUT_PATH" \
    --output_dir "$BASE_OUTPUT_PATH"
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:134-154]()

## Evaluation Parameters

### Top-K Configuration

The `TOPK` variable controls how many candidates are reranked per query. Default is 100 at [scripts/evaluation/mmeb_v2/eval_reranker.sh:69]():

```bash
TOPK=100  # Rerank top 100 candidates from embedding retrieval
```

Increasing `TOPK` evaluates more candidates but increases computation time.

### Batch Size

The `BATCH_SIZE` variable controls per-device batch size at [scripts/evaluation/mmeb_v2/eval_reranker.sh:70]():

```bash
BATCH_SIZE=16  # Process 16 query-document pairs per GPU
```

Adjust based on GPU memory:
- **2B model**: 16-32 on 24GB GPUs, 32-64 on 40GB+ GPUs
- **8B model**: 8-16 on 40GB GPUs, 16-24 on 80GB GPUs

### Modality Selection

Modify the `MODALITIES` array to evaluate specific modalities at [scripts/evaluation/mmeb_v2/eval_reranker.sh:71]():

```bash
# Evaluate all modalities (default)
MODALITIES=("image" "video" "visdoc")

# Evaluate only images
MODALITIES=("image")

# Evaluate images and videos
MODALITIES=("image" "video")
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:69-74]()

## Monitoring Execution

The script provides detailed progress information:

### Startup Information

```
==> Environment
Python location: /path/to/python
Python version: Python 3.11.x

==> Distributed Training Configuration
MASTER_ADDR: localhost
MASTER_PORT: 2277
RANK: 0
WORLD_SIZE: 1

Using 8 GPUs per node: 0,1,2,3,4,5,6,7
Total GPUs across all nodes: 8

=================================================
🚀 Processing Model: Qwen/Qwen3-VL-Reranker-2B
🚀 Encode Output Path: results/.../Qwen3-VL-Embedding-2B
   Output Base: results/.../Qwen3-VL-Reranker-2B
=================================================
```

### Per-Modality Progress

```
-------------------------------------------------
  - Modality: image
  - Output Path: results/.../Qwen3-VL-Reranker-2B/image/
  - Executing command on node 0...
  - ✅ Done on node 0.
-------------------------------------------------

-------------------------------------------------
  - Modality: video
  - Output Path: results/.../Qwen3-VL-Reranker-2B/video/
  - Executing command on node 0...
  - ✅ Done on node 0.
-------------------------------------------------
```

### Result Gathering

```
=================================================
📊 Gathering evaluation results...
=================================================
✅ Results gathered successfully.
```

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:6-26](), [scripts/evaluation/mmeb_v2/eval_reranker.sh:78-157]()

## Troubleshooting

### Common Issues

#### Missing Embedding Outputs

**Error**: `FileNotFoundError: encode_output_path not found`

**Solution**: Run embedding evaluation first (see [Running Embedding Evaluation](#5.4.2)):
```bash
bash scripts/evaluation/mmeb_v2/eval_embedding.sh \
    Qwen/Qwen3-VL-Embedding-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B
```

#### CUDA Out of Memory

**Error**: `CUDA out of memory`

**Solution**: Reduce batch size at [scripts/evaluation/mmeb_v2/eval_reranker.sh:70]():
```bash
BATCH_SIZE=8  # or 4 for very large models
```

#### Multi-Node Communication Timeout

**Error**: `TimeoutError: Distributed initialization failed`

**Solution**: Verify network configuration:
- Ensure `MASTER_ADDR` is reachable from all nodes
- Check firewall allows traffic on `MASTER_PORT`
- Verify `RANK` is unique for each node
- Ensure `WORLD_SIZE` matches total number of nodes

#### Inconsistent Results Across Nodes

**Cause**: Different nodes accessing different data or checkpoints

**Solution**: 
- Use shared filesystem for `encode_output_path` and model checkpoints
- Verify all nodes see the same files: `ls -l <path>` on each node
- Synchronize nodes before execution: `sleep 2` is added at [scripts/evaluation/mmeb_v2/eval_reranker.sh:103]()

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:98-132]()

## Performance Optimization

### Maximizing Throughput

1. **Use all available GPUs**: Don't set `CUDA_VISIBLE_DEVICES` unless you need to limit GPUs
2. **Maximize batch size**: Increase `BATCH_SIZE` until you hit GPU memory limits
3. **Enable Flash Attention**: Reranker models use Flash Attention by default for 2-3x speedup
4. **Multi-node scaling**: Add more nodes with `WORLD_SIZE` for near-linear scaling

### Estimated Timing

Approximate evaluation time for full MMEB-V2 (all modalities):

| Configuration | Time per Modality | Total Time (3 modalities) |
|---------------|-------------------|---------------------------|
| 1x 40GB GPU | ~45-60 minutes | ~2.5-3 hours |
| 8x 40GB GPUs | ~8-10 minutes | ~25-30 minutes |
| 8x 80GB GPUs | ~6-8 minutes | ~18-24 minutes |
| 2 nodes × 8 GPUs | ~4-5 minutes | ~12-15 minutes |

*Times for Qwen3-VL-Reranker-2B. The 8B model takes approximately 1.5-2x longer.*

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:105-122]()

## Comparing Reranker vs Embedding Performance

After running both embedding and reranker evaluation, you can compare results:

```bash
# Run embedding evaluation
bash scripts/evaluation/mmeb_v2/eval_embedding.sh \
    Qwen/Qwen3-VL-Embedding-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B

# Run reranker evaluation
bash scripts/evaluation/mmeb_v2/eval_reranker.sh \
    Qwen/Qwen3-VL-Reranker-2B \
    results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B

# Compare results
cat results/evaluation/mmeb_v2/Qwen3-VL-Embedding-2B/results.json
cat results/evaluation/mmeb_v2/Qwen3-VL-Reranker-2B/results.json
```

Typical performance improvement from reranking:
- **NDCG@10**: +3-8 points absolute improvement
- **MAP@10**: +2-6 points absolute improvement  
- **MRR@10**: +2-5 points absolute improvement

The reranker provides the most improvement on difficult queries where the embedding model's top candidates include both relevant and irrelevant documents.

Sources: [scripts/evaluation/mmeb_v2/eval_reranker.sh:1-157]()

---

# Page: Examples and Recipes

# Examples and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page provides practical examples and implementation recipes for common use cases of the Qwen3-VL-Embedding system. It demonstrates how to use the models through working code examples covering classification, retrieval, reranking, and complete RAG pipelines.

For architectural details about the models themselves, see [Model Architecture](#3). For evaluation framework usage, see [Running Evaluations](#5.4). For model configuration options, see [Advanced Configuration](#4.3).

## Overview of Available Examples

The repository provides two primary example notebooks that demonstrate different usage patterns:

| Example Type | File | Use Cases Covered |
|-------------|------|-------------------|
| Basic Tasks | [examples/embedding.ipynb]() | Text/image classification, QA, retrieval |
| RAG Pipeline | [examples/Qwen3VL_Multimodal_RAG.ipynb]() | PDF processing, embedding, retrieval, reranking, generation |

**Sources:** [examples/embedding.ipynb:1-100](), [examples/Qwen3VL_Multimodal_RAG.ipynb:1-100]()

## Basic Embedding Generation

### Initial Setup

All examples begin by loading the `Qwen3VLEmbedder` class, which provides the interface for generating embeddings from multimodal inputs:

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

embedder = Qwen3VLEmbedder(
    model_name_or_path="path/to/model",
    max_length=8192,
    max_frames=16,
    fps=1
)
```

The embedder supports text, image, and video inputs through a unified interface. The `process()` method accepts a list of input dictionaries and returns normalized embeddings as a PyTorch tensor.

**Sources:** [examples/embedding.ipynb:86-100](), [examples/Qwen3VL_Multimodal_RAG.ipynb:252-262]()

### Text Classification Pattern

```mermaid
graph TB
    subgraph "Input Preparation"
        DATASET["AG News Dataset<br/>load_dataset('ag_news')"]
        LABELS["Label Corpus<br/>['World', 'Sports', 'Business', 'Sci/Tech']"]
        QUERY["Query Text<br/>news article"]
    end
    
    subgraph "Embedding Generation"
        LABEL_EMB["Label Embeddings<br/>embedder.process([{'text': label}])"]
        QUERY_EMB["Query Embeddings<br/>embedder.process([{'text': text, 'instruction': ...}])"]
    end
    
    subgraph "Classification"
        SIMILARITY["Similarity Computation<br/>torch.mm(query_emb, label_emb.T)"]
        TOPK["retrieve_topk()<br/>np.argsort()"]
    end
    
    LABELS --> LABEL_EMB
    QUERY --> QUERY_EMB
    LABEL_EMB --> SIMILARITY
    QUERY_EMB --> SIMILARITY
    SIMILARITY --> TOPK
    
    DATASET --> QUERY
```

**Text Classification Implementation**

The classification pattern encodes label names as the corpus and queries as documents to classify. The highest similarity score determines the predicted class:

1. **Encode Label Corpus** - Each possible class label becomes a document embedding [examples/embedding.ipynb:218-221]()
2. **Encode Query with Instruction** - The text to classify is embedded with task-specific instructions [examples/embedding.ipynb:291-293]()
3. **Compute Similarity Matrix** - Matrix multiplication computes all query-label similarities [examples/embedding.ipynb:136-146]()
4. **Select Top Predictions** - Ranked indices identify the most likely classes [examples/embedding.ipynb:295-307]()

**Sources:** [examples/embedding.ipynb:172-308]()

### Image Classification Pattern

Image classification follows the same pattern as text classification but with image inputs:

```python
# Encode label corpus (text)
corpus_inputs = [{"text": label} for label in IMAGE_CLS_LABELS]
corpus_embeddings = embedder.process(corpus_inputs)

# Encode queries (images)
query_inputs = [{"image": pil_image, "instruction": "Classify the object..."} 
                for pil_image in images]
query_embeddings = embedder.process(query_inputs)

# Retrieve and rank
results = retrieve_topk(query_embeddings, corpus_embeddings, k=10)
```

The key difference is that queries contain `{"image": PIL.Image}` instead of `{"text": str}`. The embedding model handles cross-modal alignment internally, allowing text labels to match image queries.

**Sources:** [examples/embedding.ipynb:671-812]()

### Retrieval Helper Functions

```mermaid
graph LR
    subgraph "Helper Functions"
        RETRIEVE["retrieve_topk()<br/>compute similarity<br/>return ranked indices"]
        ENCODE["encode_corpus()<br/>batch processing<br/>concatenate embeddings"]
        SAVE["save results<br/>pickle.dump()"]
    end
    
    subgraph "Usage Pattern"
        CORPUS["Large Corpus<br/>1000s of documents"]
        BATCH["Batch Processing<br/>batch_size=8"]
        RESULTS["Ranked Results<br/>indices + scores"]
    end
    
    CORPUS --> ENCODE
    ENCODE --> BATCH
    BATCH --> RETRIEVE
    RETRIEVE --> RESULTS
    RESULTS --> SAVE
```

Three core helper functions support retrieval tasks:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `retrieve_topk()` | Rank documents by similarity | `torch.mm()`, `np.argsort()` |
| `encode_corpus()` | Batch encode large corpora | Iterate batches, `torch.cat()` |
| `save_*()` | Persist embeddings/results | `pickle.dump()`, JSON serialization |

The `retrieve_topk()` function computes cosine similarity through matrix multiplication and returns ranked indices:

```python
def retrieve_topk(query_embeddings, corpus_embeddings, k=10):
    similarity_scores = torch.mm(query_embeddings, corpus_embeddings.T)
    results = []
    for i in range(len(query_embeddings)):
        scores = similarity_scores[i].cpu().float().numpy()
        ranked_indices = np.argsort(scores)[::-1][:k]
        ranked_scores = scores[ranked_indices]
        results.append({
            "ranked_indices": ranked_indices.tolist(),
            "ranked_scores": ranked_scores.tolist()
        })
    return results
```

**Sources:** [examples/embedding.ipynb:134-157]()

### Text QA and Retrieval Examples

The notebook demonstrates two retrieval patterns:

**Question Answering Retrieval** - Uses SQuAD dataset where queries are questions and the corpus contains contextual passages [examples/embedding.ipynb:314-463](). The instruction "Retrieve passages that answer this question" guides the embedding model.

**General Passage Retrieval** - Uses MS MARCO dataset with keyword queries retrieving relevant passages [examples/embedding.ipynb:466-656](). The instruction "Retrieve relevant passages" provides task context.

Both patterns follow the same workflow:
1. Build unique corpus from dataset
2. Encode corpus in batches with `encode_corpus()`
3. Encode queries with task-specific instructions
4. Compute similarity and rank results
5. Save embeddings for reranking (optional)

**Sources:** [examples/embedding.ipynb:314-656]()

## Multimodal RAG Pipeline

### Complete Pipeline Architecture

```mermaid
graph TB
    subgraph "Stage 1: Document Processing"
        PDF["PDF Document<br/>climate_change.pdf"]
        CONVERT["pdf_to_images()<br/>convert_from_path()"]
        IMAGES["Document Images<br/>List[PIL.Image]"]
    end
    
    subgraph "Stage 2: Embedding"
        EMB_MODEL["Qwen3VLEmbedder<br/>model_name_or_path"]
        DOC_INPUTS["document_inputs<br/>[{'image': path}]"]
        QRY_INPUTS["query_inputs<br/>[{'text': query}]"]
        DOC_EMB["document_embeddings<br/>torch.Tensor"]
        QRY_EMB["query_embeddings<br/>torch.Tensor"]
    end
    
    subgraph "Stage 3: Retrieval"
        RETRIEVE["retrieve_top_k()<br/>query_emb @ doc_emb.T<br/>np.argsort()"]
        TOP_K["top_k_indices<br/>top_k_scores"]
    end
    
    subgraph "Stage 4: Reranking"
        RERANKER["Qwen3VLReranker<br/>model_name_or_path"]
        RERANK_INPUT["reranker_inputs<br/>query + top-k docs"]
        RERANK_SCORES["reranker_scores<br/>refined relevance"]
        BEST_DOC["best_page_idx<br/>argmax(scores)"]
    end
    
    subgraph "Stage 5: Generation"
        VLM["Qwen3VLForConditionalGeneration<br/>2B-Instruct"]
        PROCESSOR["AutoProcessor<br/>apply_chat_template()"]
        MESSAGES["messages<br/>user prompt + image"]
        ANSWER["generated answer<br/>natural language"]
    end
    
    PDF --> CONVERT
    CONVERT --> IMAGES
    
    IMAGES --> DOC_INPUTS
    DOC_INPUTS --> EMB_MODEL
    EMB_MODEL --> DOC_EMB
    
    QRY_INPUTS --> EMB_MODEL
    EMB_MODEL --> QRY_EMB
    
    QRY_EMB --> RETRIEVE
    DOC_EMB --> RETRIEVE
    RETRIEVE --> TOP_K
    
    TOP_K --> RERANK_INPUT
    QRY_INPUTS --> RERANK_INPUT
    RERANK_INPUT --> RERANKER
    RERANKER --> RERANK_SCORES
    RERANK_SCORES --> BEST_DOC
    
    BEST_DOC --> MESSAGES
    QRY_INPUTS --> MESSAGES
    MESSAGES --> PROCESSOR
    PROCESSOR --> VLM
    VLM --> ANSWER
```

This diagram shows the complete five-stage pipeline implemented in [examples/Qwen3VL_Multimodal_RAG.ipynb](). Each stage uses specific classes and functions from the codebase.

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:20-582]()

### Stage 1: PDF Processing

The pipeline begins by converting PDF documents into images, with each page becoming a searchable document:

```python
from pdf2image import convert_from_path

def download_pdf(url, save_path="document.pdf"):
    response = requests.get(url)
    with open(save_path, 'wb') as f:
        f.write(response.content)
    return save_path

def pdf_to_images(pdf_path):
    images = convert_from_path(pdf_path)
    return images
```

The notebook demonstrates this with a climate change PDF, processing pages 5-10 for demonstration purposes [examples/Qwen3VL_Multimodal_RAG.ipynb:203-207]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:169-230]()

### Stage 2: Embedding Generation

Document images are saved to temporary files and embedded using `Qwen3VLEmbedder`:

```python
embedder = Qwen3VLEmbedder("Qwen/Qwen3-VL-Embedding-2B")

# Prepare document inputs
document_inputs = []
for idx, img in enumerate(document_images):
    img_path = f"temp_page_{idx}.png"
    img.save(img_path)
    document_inputs.append({"image": img_path})

# Generate embeddings
document_embeddings = embedder.process(document_inputs)
query_embeddings = embedder.process(queries)
```

The embedding model returns tensors of shape `[N, 2048]` or `[N, 4096]` depending on model variant. Queries are text-only but match against image embeddings through the model's cross-modal capabilities.

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:242-281]()

### Stage 3: Initial Retrieval

The retrieval function computes similarity between query and document embeddings:

```python
def retrieve_top_k(query_embedding, document_embeddings, k=3):
    if torch.is_tensor(query_embedding):
        query_embedding = query_embedding.cpu().float().numpy()
    if torch.is_tensor(document_embeddings):
        document_embeddings = document_embeddings.cpu().float().numpy()
    similarity_scores = query_embedding @ document_embeddings.T
    top_k_indices = np.argsort(similarity_scores)[-k:][::-1]
    top_k_scores = similarity_scores[top_k_indices]
    return top_k_indices, top_k_scores
```

This returns the top-k most similar documents for each query. The notebook retrieves top-3 pages per query [examples/Qwen3VL_Multimodal_RAG.ipynb:310-318]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:292-349]()

### Stage 4: Reranking

The reranker provides more accurate relevance scoring by processing query-document pairs jointly:

```python
from scripts.qwen3_vl_reranker import Qwen3VLReranker

reranker = Qwen3VLReranker("Qwen/Qwen3-VL-Reranker-2B")

reranker_inputs = {
    "instruction": "Retrieve pages relevant to the user's query...",
    "query": query_for_reranking,
    "documents": [{"image": f"temp_page_{idx}.png"} for idx in top_indices],
    "fps": 1.0
}

reranker_scores = reranker.process(reranker_inputs)
best_page_idx = top_indices[np.argmax(reranker_scores)]
```

The reranker takes an instruction, query, and list of candidate documents. It returns relevance scores for each document. The notebook shows reranking improving the top result from Page 1 (similarity: 0.4605) to Page 2 (reranker: 0.6626) [examples/Qwen3VL_Multimodal_RAG.ipynb:408-412]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:381-458]()

### Stage 5: Answer Generation

The final stage uses `Qwen3VLForConditionalGeneration` to generate natural language answers:

```python
from transformers import Qwen3VLForConditionalGeneration, AutoProcessor

vlm_model = Qwen3VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-VL-2B-Instruct",
    dtype="auto",
    device_map="auto"
)
processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-2B-Instruct")

messages = [{
    "role": "user",
    "content": [
        {"type": "image", "image": f"temp_page_{best_page_idx}.png"},
        {"type": "text", "text": f"Based on this page...: {query['text']}"}
    ]
}]

inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
).to(vlm_model.device)

generated_ids = vlm_model.generate(**inputs, max_new_tokens=256)
output_text = processor.batch_decode(generated_ids_trimmed, ...)
```

The model receives both the retrieved document image and the query text, generating a contextualized answer. The notebook demonstrates answering "How much did the world temperature change?" with "approximately 1.1°C since the late 19th century" [examples/Qwen3VL_Multimodal_RAG.ipynb:560-566]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:489-570]()

### Memory Management

Between stages, models can be deleted to conserve GPU memory:

```python
del embedder  # After embedding stage
del reranker  # After reranking stage
```

This is particularly important when running the full pipeline on consumer GPUs [examples/Qwen3VL_Multimodal_RAG.ipynb:363-477]().

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:32-32]()

## Two-Stage Retrieval Implementation

### Architecture Overview

```mermaid
graph TB
    subgraph "Input Processing"
        QUERY["User Query<br/>{'text': query_str}"]
        CORPUS["Document Corpus<br/>millions of items"]
    end
    
    subgraph "Stage 1: Efficient Retrieval"
        EMB_MODEL["Qwen3VLEmbedder<br/>Dual-Tower Architecture"]
        QRY_ENC["Query Encoding<br/>embedder.process([query])"]
        CORP_ENC["Corpus Encoding<br/>encode_corpus(corpus, batch_size=8)"]
        SIM_MATRIX["Similarity Matrix<br/>torch.mm(qry_emb, corp_emb.T)"]
        TOPK["Top-K Selection<br/>np.argsort()[::-1][:k]"]
        CANDIDATES["Candidate Set<br/>k=100 typical"]
    end
    
    subgraph "Stage 2: Precise Reranking"
        RERANK_MODEL["Qwen3VLReranker<br/>Single-Tower Architecture"]
        PAIRS["Query-Doc Pairs<br/>query + each candidate"]
        CROSS_ATT["Cross-Attention Scoring<br/>reranker.process()"]
        REL_SCORES["Relevance Scores<br/>yes/no probabilities"]
        FINAL["Final Ranking<br/>np.argsort(scores)"]
    end
    
    QUERY --> QRY_ENC
    CORPUS --> CORP_ENC
    QRY_ENC --> SIM_MATRIX
    CORP_ENC --> SIM_MATRIX
    SIM_MATRIX --> TOPK
    TOPK --> CANDIDATES
    
    CANDIDATES --> PAIRS
    QUERY --> PAIRS
    PAIRS --> CROSS_ATT
    CROSS_ATT --> REL_SCORES
    REL_SCORES --> FINAL
    
    EMB_MODEL -.-> QRY_ENC
    EMB_MODEL -.-> CORP_ENC
    RERANK_MODEL -.-> CROSS_ATT
```

This architecture combines efficient first-stage retrieval with accurate second-stage reranking.

**Sources:** [examples/embedding.ipynb:134-157](), [examples/Qwen3VL_Multimodal_RAG.ipynb:381-412]()

### Stage 1: Embedding-Based Retrieval

The first stage uses the dual-tower embedding model for efficient retrieval from large corpora:

**Corpus Encoding (Offline)**
```python
def encode_corpus(inputs, batch_size=8):
    embeddings_list = []
    for i in range(0, len(inputs), batch_size):
        batch = inputs[i:i+batch_size]
        batch_emb = embedder.process(batch)
        embeddings_list.append(batch_emb)
    return torch.cat(embeddings_list, dim=0)

# Encode entire corpus once
corpus_inputs = [{"text": doc} for doc in corpus]
corpus_embeddings = encode_corpus(corpus_inputs, batch_size=8)

# Save for reuse
with open("corpus_embeddings.pkl", "wb") as f:
    pickle.dump(corpus_embeddings, f)
```

**Query Processing (Online)**
```python
# Encode query
query_embeddings = embedder.process([{"text": query, "instruction": "..."}])

# Compute similarities
similarity_scores = torch.mm(query_embeddings, corpus_embeddings.T)

# Select top-k
k = 100
ranked_indices = torch.argsort(similarity_scores[0], descending=True)[:k]
candidates = [corpus[idx] for idx in ranked_indices]
```

The dual-tower architecture enables independent encoding, allowing corpus embeddings to be pre-computed and reused [examples/embedding.ipynb:148-155]().

**Sources:** [examples/embedding.ipynb:148-656]()

### Stage 2: Reranker Refinement

The second stage applies the single-tower reranker to the candidate set:

```python
from scripts.qwen3_vl_reranker import Qwen3VLReranker

reranker = Qwen3VLReranker("Qwen/Qwen3-VL-Reranker-2B")

# Prepare reranker inputs
reranker_inputs = {
    "instruction": "Retrieve passages that answer this question.",
    "query": {"text": query_text},
    "documents": [{"text": doc} for doc in candidates]
}

# Get refined scores
reranker_scores = reranker.process(reranker_inputs)

# Final ranking
final_indices = np.argsort(reranker_scores)[::-1]
final_results = [candidates[i] for i in final_indices]
```

The reranker processes all query-document pairs jointly, using cross-attention to compute precise relevance scores. This trades computational cost for accuracy.

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:383-412]()

### Performance Characteristics

| Stage | Model Type | Encoding Cost | Accuracy | Typical Use |
|-------|-----------|---------------|----------|-------------|
| Stage 1 | Dual-Tower Embedder | O(N) offline, O(1) online | Good | Filter millions to hundreds |
| Stage 2 | Single-Tower Reranker | O(k) per query | Excellent | Refine top-k to final results |

The two-stage approach balances efficiency and accuracy:
- **Stage 1** filters from millions to ~100 candidates in milliseconds using precomputed embeddings
- **Stage 2** reranks top candidates with cross-attention for high precision

This pattern is demonstrated in the MS MARCO example [examples/embedding.ipynb:608-656]() where embeddings are saved for subsequent reranking.

**Sources:** [examples/embedding.ipynb:608-656](), [examples/Qwen3VL_Multimodal_RAG.ipynb:20-32]()

### Evaluation Integration

The production evaluation framework implements this pattern at scale using distributed processing:

```mermaid
graph TB
    subgraph "Distributed Encoding"
        WORLD["World Size<br/>dist.get_world_size()"]
        SPLIT["Dataset Splitting<br/>split_dataset_by_node()"]
        LOCAL["Local Encoding<br/>encode_embeddings()"]
        GATHER["DDP Gathering<br/>dist.all_gather()"]
    end
    
    subgraph "Scoring"
        LOAD_QRY["Load Query Embeddings<br/>pickle.load()"]
        LOAD_CAND["Load Candidate Dict<br/>pickle.load()"]
        COMPUTE["Compute Similarity<br/>model.compute_similarity()"]
        METRICS["RankingMetrics<br/>hit, ndcg, precision, recall"]
    end
    
    WORLD --> SPLIT
    SPLIT --> LOCAL
    LOCAL --> GATHER
    
    GATHER --> LOAD_QRY
    GATHER --> LOAD_CAND
    LOAD_QRY --> COMPUTE
    LOAD_CAND --> COMPUTE
    COMPUTE --> METRICS
```

The `encode_embeddings()` function in the evaluation framework demonstrates production-grade implementation:
- DDP-based distributed encoding [src/evaluation/mmeb_v2/eval_embedding.py:39-105]()
- Automatic gathering and padding [src/evaluation/mmeb_v2/eval_embedding.py:86-101]()
- Progress tracking with tqdm [src/evaluation/mmeb_v2/eval_embedding.py:60-68]()
- Memory-efficient batch processing [src/evaluation/mmeb_v2/eval_embedding.py:68-80]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-384]()

### Multimodal Considerations

The two-stage pattern extends naturally to multimodal scenarios:

**Cross-Modal Retrieval**
- Stage 1: Text query → Image corpus (or vice versa)
- Stage 2: Rerank with full multimodal context

**Video Retrieval**
- Stage 1: Text query → Video frame embeddings  
- Stage 2: Rerank using temporal context

The notebook examples demonstrate text-to-image retrieval [examples/embedding.ipynb:671-812]() and image-based document retrieval [examples/Qwen3VL_Multimodal_RAG.ipynb:242-349]().

**Sources:** [examples/embedding.ipynb:671-812](), [examples/Qwen3VL_Multimodal_RAG.ipynb:242-349]()

---

# Page: Basic Embedding Generation

# Basic Embedding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page demonstrates fundamental embedding generation using the `Qwen3VLEmbedder` class for common tasks including text classification, image classification, and simple retrieval. For complete multi-stage RAG pipelines, see [Multimodal RAG Pipeline](#6.2). For production two-stage retrieval systems, see [Two-Stage Retrieval Implementation](#6.3). For distributed evaluation at scale, see [MMEB-V2 Evaluation Framework](#5.2).

## Overview

The basic embedding workflow involves three steps:
1. Instantiate `Qwen3VLEmbedder` with a model checkpoint
2. Prepare inputs in the multimodal dictionary format
3. Call the `process()` method to generate normalized embeddings

All examples use the dual-tower embedding architecture where queries and documents are encoded independently, enabling efficient similarity-based retrieval.

**Sources:** [examples/embedding.ipynb:1-100]()

## Model Initialization

The `Qwen3VLEmbedder` class provides the primary interface for embedding generation. Initialize it by specifying the model path and optional parameters:

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

embedder = Qwen3VLEmbedder(
    model_name_or_path="Qwen/Qwen3-VL-Embedding-2B",
    max_length=8192,      # Maximum sequence length
    max_frames=16,        # Maximum video frames to sample
    fps=1                 # Frame sampling rate for videos
)
```

The constructor loads the Qwen3-VL base model and configures it for embedding generation with mean pooling. The model automatically normalizes embeddings to unit length for cosine similarity computation.

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | str | Required | HuggingFace model ID or local path |
| `max_length` | int | 8192 | Maximum token sequence length |
| `max_frames` | int | 16 | Maximum frames for video inputs |
| `fps` | float | 1.0 | Frames per second for video sampling |
| `normalize` | bool | True | Whether to L2-normalize embeddings |

**Sources:** [examples/embedding.ipynb:86-100]()

## Embedding Generation Flow

```mermaid
graph TB
    subgraph "Input Preparation"
        TEXT_IN["Text Input<br/>{text: str}"]
        IMAGE_IN["Image Input<br/>{image: path/PIL}"]
        VIDEO_IN["Video Input<br/>{video: path}"]
        INSTRUCTION["Optional Instruction<br/>{instruction: str}"]
    end
    
    subgraph "Qwen3VLEmbedder.process()"
        VALIDATE["Input Validation<br/>_validate_inputs()"]
        PROCESSOR["Qwen3VLProcessor<br/>tokenization + vision"]
        FORWARD["model.forward()<br/>Qwen3VLForConditionalGeneration"]
        POOL["Mean Pooling<br/>last_hidden_state → vector"]
        NORM["L2 Normalization<br/>unit length"]
    end
    
    subgraph "Output"
        EMBEDDINGS["torch.Tensor<br/>[batch_size, hidden_dim]<br/>dtype: torch.float32"]
    end
    
    TEXT_IN --> VALIDATE
    IMAGE_IN --> VALIDATE
    VIDEO_IN --> VALIDATE
    INSTRUCTION --> VALIDATE
    VALIDATE --> PROCESSOR
    PROCESSOR --> FORWARD
    FORWARD --> POOL
    POOL --> NORM
    NORM --> EMBEDDINGS
    
    style EMBEDDINGS fill:#e1f5ff
    style POOL fill:#fff4e1
```

The `process()` method accepts a list of input dictionaries and returns a batch tensor. Each dictionary can contain `text`, `image`, `video`, and optional `instruction` keys. The method handles batching automatically.

**Sources:** [examples/embedding.ipynb:86-100](), [src/models/qwen3_vl_embedding.py:1-400]()

## Input Format Specification

The embedding model accepts multimodal inputs through a flexible dictionary format. Each input is a dictionary with optional keys:

**Text Input:**
```python
{"text": "Your text content here"}
```

**Image Input:**
```python
{"image": "/path/to/image.jpg"}  # File path
# OR
{"image": PIL.Image.Image}      # PIL Image object
```

**Text + Image:**
```python
{"text": "Describe this image", "image": "/path/to/image.jpg"}
```

**With Instruction (Query-side only):**
```python
{
    "text": "What is climate change?",
    "instruction": "Retrieve passages that answer this question."
}
```

**Batch Processing:**
```python
inputs = [
    {"text": "First query"},
    {"text": "Second query"},
    {"image": "image1.jpg"}
]
embeddings = embedder.process(inputs)  # Returns [3, hidden_dim]
```

**Sources:** [examples/embedding.ipynb:217-222](), [examples/embedding.ipynb:290-293]()

## Text Classification Example

Text classification treats class labels as the corpus and queries as inputs to classify. The model computes similarity between the query embedding and each label embedding, ranking labels by score.

```mermaid
graph LR
    subgraph "Corpus: Labels"
        L1["Label: World"]
        L2["Label: Sports"]
        L3["Label: Business"]
        L4["Label: Sci/Tech"]
    end
    
    subgraph "embedder.process()"
        CORPUS_ENC["Encode Labels<br/>corpus_embeddings<br/>[4, 2048]"]
    end
    
    subgraph "Query Processing"
        QUERY["Query Text<br/>+ instruction"]
        QUERY_ENC["embedder.process()<br/>query_embeddings<br/>[1, 2048]"]
        SIMILARITY["torch.mm()<br/>cosine similarity<br/>[1, 4]"]
        RANK["torch.argsort()<br/>descending order"]
    end
    
    L1 --> CORPUS_ENC
    L2 --> CORPUS_ENC
    L3 --> CORPUS_ENC
    L4 --> CORPUS_ENC
    QUERY --> QUERY_ENC
    QUERY_ENC --> SIMILARITY
    CORPUS_ENC --> SIMILARITY
    SIMILARITY --> RANK
    RANK --> PREDICTION["Predicted Label:<br/>highest similarity"]
    
    style PREDICTION fill:#e1ffe1
    style CORPUS_ENC fill:#e1f5ff
```

**Complete Code Flow:**

1. **Encode label corpus** [examples/embedding.ipynb:217-222]():
```python
TEXT_CLS_LABELS = ["World", "Sports", "Business", "Sci/Tech"]
text_cls_corpus_inputs = [{"text": label} for label in TEXT_CLS_LABELS]
corpus_embeddings = embedder.process(text_cls_corpus_inputs)
# Shape: [4, 2048]
```

2. **Encode query with instruction** [examples/embedding.ipynb:290-293]():
```python
query_inputs = [{
    "text": "Fears for T N pension after talks...",
    "instruction": "Classify the news article."
}]
query_embeddings = embedder.process(query_inputs)
```

3. **Compute similarity and rank** [examples/embedding.ipynb:134-146]():
```python
def retrieve_topk(query_embeddings, corpus_embeddings, k=10):
    similarity_scores = torch.mm(query_embeddings, corpus_embeddings.T)
    results = []
    for i in range(len(query_embeddings)):
        scores = similarity_scores[i].cpu().float().numpy()
        ranked_indices = np.argsort(scores)[::-1][:k]
        ranked_scores = scores[ranked_indices]
        results.append({
            "ranked_indices": ranked_indices.tolist(),
            "ranked_scores": ranked_scores.tolist()
        })
    return results
```

**Example Output:**

| Rank | Label | Score |
|------|-------|-------|
| 1 | Business ✓ | 0.5514 |
| 2 | World | 0.5167 |
| 3 | Sports | 0.4444 |
| 4 | Sci/Tech | 0.3510 |

**Sources:** [examples/embedding.ipynb:177-308]()

## Text Retrieval Example

Text retrieval involves encoding a corpus of passages and ranking them by similarity to query embeddings. This demonstrates the core retrieval mechanism used in RAG systems.

**Corpus Encoding with Batching:**

For large corpora, encode in batches to manage memory [examples/embedding.ipynb:148-156]():

```python
def encode_corpus(inputs, batch_size=8):
    """Encode corpus in batches"""
    embeddings_list = []
    for i in range(0, len(inputs), batch_size):
        batch = inputs[i:i+batch_size]
        batch_emb = embedder.process(batch)
        embeddings_list.append(batch_emb)
    return torch.cat(embeddings_list, dim=0)
```

**Complete Retrieval Pipeline:**

1. **Build corpus** from MS MARCO dataset [examples/embedding.ipynb:490-502]():
```python
text_ret_dataset = load_dataset("ms_marco", "v1.1", split="validation[:100]")
text_ret_corpus = []
for item in text_ret_dataset:
    for passage in item['passages']['passage_text']:
        if passage not in text_ret_corpus:
            text_ret_corpus.append(passage)
# Corpus size: 821 unique passages
```

2. **Encode corpus** [examples/embedding.ipynb:520-524]():
```python
corpus_inputs = [{"text": p} for p in text_ret_corpus]
corpus_embeddings = encode_corpus(corpus_inputs, batch_size=8)
# Shape: [821, 2048]
```

3. **Encode queries with retrieval instruction** [examples/embedding.ipynb:608-611]():
```python
query_inputs = [{
    "text": query['query'],
    "instruction": "Retrieve relevant passages."
} for query in text_ret_queries]
query_embeddings = embedder.process(query_inputs)
```

4. **Retrieve and rank** using `retrieve_topk()` [examples/embedding.ipynb:613]():
```python
results = retrieve_topk(query_embeddings, corpus_embeddings, TOP_K=10)
```

**Example Results:**

Query: "walgreens store sales average"

| Rank | Score | Passage Preview |
|------|-------|-----------------|
| 1 | 0.7988 | "th store in 1984, reaching $4 billion in sales..." |
| 2 | 0.7901 | "The number of Walgreen stores has risen from 5,000..." |
| 3 ✓ | 0.7709 | "The average Walgreens salary ranges from approximately..." |
| 4 | 0.7281 | "In fiscal 2014, Walgreens opened a total of 184..." |
| 5 | 0.7001 | "Your Walgreens Store. Select a store from the search..." |

The ground truth passage ranks 3rd, demonstrating that embedding-based retrieval provides good recall but benefits from reranking (covered in [Two-Stage Retrieval Implementation](#6.3)).

**Sources:** [examples/embedding.ipynb:473-657]()

## Image Classification Example

Image classification follows the same pattern as text classification, but uses image inputs. The model encodes both the image query and text labels into the same semantic space.

```mermaid
graph TB
    subgraph "Label Corpus (Text)"
        TXT1["airplane"]
        TXT2["automobile"]
        TXT3["bird"]
        TXT4["cat"]
        TXT5["...10 labels"]
    end
    
    subgraph "Query (Image)"
        IMG["CIFAR-10 Image<br/>32x32 RGB"]
        INST["instruction:<br/>Classify the object"]
    end
    
    subgraph "Qwen3VLEmbedder"
        ENC1["process(text_inputs)<br/>label_embeddings<br/>[10, 2048]"]
        ENC2["process(image_inputs)<br/>query_embeddings<br/>[1, 2048]"]
    end
    
    subgraph "Classification"
        SIM["torch.mm()<br/>similarity matrix<br/>[1, 10]"]
        PRED["argmax()<br/>predicted class"]
    end
    
    TXT1 --> ENC1
    TXT2 --> ENC1
    TXT3 --> ENC1
    TXT4 --> ENC1
    TXT5 --> ENC1
    
    IMG --> ENC2
    INST --> ENC2
    
    ENC1 --> SIM
    ENC2 --> SIM
    SIM --> PRED
    
    style PRED fill:#e1ffe1
    style ENC2 fill:#e1f5ff
```

**Implementation Steps:**

1. **Encode text labels** [examples/embedding.ipynb:717-720]():
```python
IMAGE_CLS_LABELS = ['airplane', 'automobile', 'bird', 'cat', 
                    'deer', 'dog', 'frog', 'horse', 'ship', 'truck']
corpus_inputs = [{"text": label} for label in IMAGE_CLS_LABELS]
corpus_embeddings = embedder.process(corpus_inputs)
```

2. **Prepare image queries** [examples/embedding.ipynb:742-757]():
```python
image_cls_dataset = load_dataset("cifar10", split="test[:100]")
queries = [{
    "image": image_cls_dataset[i]['img'],  # PIL Image
    "gt_label": IMAGE_CLS_LABELS[image_cls_dataset[i]['label']],
    "gt_idx": image_cls_dataset[i]['label']
} for i in query_indices]
```

3. **Encode images with instruction** [examples/embedding.ipynb:795-798]():
```python
query_inputs = [{
    "image": q['image'],
    "instruction": "Classify the object in this image."
} for q in queries]
query_embeddings = embedder.process(query_inputs)
```

4. **Retrieve top-k labels** [examples/embedding.ipynb:800]():
```python
results = retrieve_topk(query_embeddings, corpus_embeddings, k=len(IMAGE_CLS_LABELS))
```

**Example Classification Results:**

Query 1 - Ground Truth: cat

| Rank | Label | Score |
|------|-------|-------|
| 1 ✓ | cat | 0.6659 |
| 2 | dog | 0.5833 |
| 3 | bird | 0.5377 |
| 4 | frog | 0.4861 |
| 5 | deer | 0.4817 |

Query 2 - Ground Truth: truck

| Rank | Label | Score |
|------|-------|-------|
| 1 ✓ | truck | 0.6927 |
| 2 | automobile | 0.5812 |
| 3 | ship | 0.5683 |
| 4 | airplane | 0.4774 |
| 5 | bird | 0.4563 |

**Sources:** [examples/embedding.ipynb:660-812]()

## Image Question Answering

Image QA demonstrates multimodal understanding by ranking text answers based on image-question pairs. This requires encoding the question with its associated image as the query.

**Dataset Preparation** [examples/embedding.ipynb:840-852]():
```python
image_qa_dataset = load_dataset("lmms-lab/VQAv2", split="validation[:200]")

# Build answer corpus from most common answers
all_answers = []
for item in image_qa_dataset:
    if item['answers'] is not None:
        all_answers.extend([ans['answer'] for ans in item['answers']])

image_qa_corpus = [ans for ans, _ in Counter(all_answers).most_common(50)]
# Creates a corpus of 50 most frequent answers
```

**Encoding Pipeline:**

1. **Encode answer corpus** [examples/embedding.ipynb:871-874]():
```python
corpus_inputs = [{"text": ans} for ans in image_qa_corpus]
corpus_embeddings = encode_corpus(corpus_inputs, batch_size=16)
# Shape: [50, 2048]
```

2. **Encode image-question pairs** (implementation detail):
```python
query_inputs = []
for item in image_qa_dataset:
    query_inputs.append({
        "image": item['image'],  # PIL Image from VQAv2
        "text": item['question'],
        "instruction": "Answer the question about this image."
    })
query_embeddings = embedder.process(query_inputs)
```

3. **Retrieve answers** using cosine similarity ranking

**Key Difference from Text QA:**
- Query combines both `image` and `text` keys in the same input dictionary
- The model fuses visual and textual information during encoding
- Candidate corpus remains text-only (answer strings)

**Sources:** [examples/embedding.ipynb:815-875]()

## Batch Processing Best Practices

Efficient corpus encoding requires proper batching to balance memory usage and throughput.

**Batch Encoding Function** [examples/embedding.ipynb:148-156]():

```python
def encode_corpus(inputs, batch_size=8):
    """
    Encode corpus in batches to manage GPU memory.
    
    Args:
        inputs: List of input dictionaries
        batch_size: Number of samples per batch
        
    Returns:
        torch.Tensor of shape [len(inputs), hidden_dim]
    """
    embeddings_list = []
    for i in range(0, len(inputs), batch_size):
        batch = inputs[i:i+batch_size]
        batch_emb = embedder.process(batch)
        embeddings_list.append(batch_emb)
    return torch.cat(embeddings_list, dim=0)
```

**Batch Size Guidelines:**

| Model Variant | GPU Memory | Recommended Batch Size |
|---------------|------------|------------------------|
| Qwen3-VL-Embedding-2B | 16GB | 8-16 |
| Qwen3-VL-Embedding-2B | 24GB | 16-32 |
| Qwen3-VL-Embedding-8B | 24GB | 4-8 |
| Qwen3-VL-Embedding-8B | 40GB+ | 8-16 |

**Memory Optimization Tips:**
- Use `torch.bfloat16` dtype for inference (automatically handled by `Qwen3VLEmbedder`)
- Enable gradient checkpointing for very long sequences (not needed for inference)
- Process queries and corpus separately - corpus can be pre-computed and cached
- For massive corpora (>1M documents), consider using approximate nearest neighbor search (FAISS, HNSW)

**Distributed Encoding:**

For production-scale corpus encoding across multiple GPUs, see the DDP implementation in [src/evaluation/mmeb_v2/eval_embedding.py:26-106](), which demonstrates:
- Dataset sharding with `split_dataset_by_node()`
- DDP synchronization with `dist.all_gather()`
- Efficient padding and truncation handling

**Sources:** [examples/embedding.ipynb:148-156](), [examples/embedding.ipynb:360-364](), [examples/embedding.ipynb:520-524]()

## Summary

This page demonstrated basic embedding generation for common tasks:

**Core Components:**
- `Qwen3VLEmbedder` class for model loading and inference
- `process()` method accepting multimodal input dictionaries
- Dual-tower architecture enabling independent query/corpus encoding
- Cosine similarity ranking via `torch.mm()` for retrieval

**Task Patterns:**
- **Classification:** Encode labels as corpus, query as input, rank by similarity
- **Retrieval:** Encode large corpus in batches, encode queries with instructions, retrieve top-k
- **Multimodal:** Combine `image` and `text` keys in single input dictionary

**Next Steps:**
- For production RAG pipelines with reranking and generation, see [Multimodal RAG Pipeline](#6.2)
- For two-stage retrieval optimizing recall and precision, see [Two-Stage Retrieval Implementation](#6.3)
- For distributed evaluation at scale, see [MMEB-V2 Evaluation Framework](#5.2)

**Sources:** [examples/embedding.ipynb:1-875]()

---

# Page: Multimodal RAG Pipeline

# Multimodal RAG Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page describes the complete Retrieval-Augmented Generation (RAG) pipeline implementation using the Qwen3-VL model family. The pipeline demonstrates how to combine embedding, reranking, and generation models to answer queries over multimodal documents. For information about individual model architectures, see [Model Architecture](#3). For two-stage retrieval without generation, see [Two-Stage Retrieval Implementation](#6.3).

## Purpose and Scope

The multimodal RAG pipeline enables semantic search and question-answering over documents containing text, images, and videos. The system processes documents into embeddings, retrieves relevant content based on semantic similarity, refines results through reranking, and generates natural language answers using a vision-language model.

## Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        DOC["Document<br/>(PDF/Images/Videos)"]
        QUERY["User Query<br/>(text/image/multimodal)"]
        CONVERT["pdf_to_images()<br/>convert_from_path()"]
        DOC --> CONVERT
    end
    
    subgraph "Stage 1: Embedding Generation"
        EMB_MODEL["Qwen3VLEmbedder<br/>process()"]
        DOC_EMB["Document Embeddings<br/>torch.Tensor [N, D]"]
        QRY_EMB["Query Embeddings<br/>torch.Tensor [M, D]"]
        
        CONVERT --> EMB_MODEL
        QUERY --> EMB_MODEL
        EMB_MODEL --> DOC_EMB
        EMB_MODEL --> QRY_EMB
    end
    
    subgraph "Stage 2: Initial Retrieval"
        RETRIEVE["retrieve_top_k()<br/>cosine similarity"]
        TOPK["Top-K Documents<br/>ranked_indices"]
        
        QRY_EMB --> RETRIEVE
        DOC_EMB --> RETRIEVE
        RETRIEVE --> TOPK
    end
    
    subgraph "Stage 3: Reranking"
        RERANK_MODEL["Qwen3VLReranker<br/>process()"]
        RERANK_INPUT["query + documents<br/>instruction"]
        RERANK_SCORES["Reranker Scores<br/>relevance probabilities"]
        
        QUERY --> RERANK_INPUT
        TOPK --> RERANK_INPUT
        RERANK_INPUT --> RERANK_MODEL
        RERANK_MODEL --> RERANK_SCORES
    end
    
    subgraph "Stage 4: Answer Generation"
        BEST_DOC["Best Document<br/>argmax(scores)"]
        VLM["Qwen3VLForConditionalGeneration<br/>generate()"]
        PROCESSOR["AutoProcessor<br/>apply_chat_template()"]
        ANSWER["Natural Language Answer"]
        
        RERANK_SCORES --> BEST_DOC
        BEST_DOC --> PROCESSOR
        QUERY --> PROCESSOR
        PROCESSOR --> VLM
        VLM --> ANSWER
    end
    
    style EMB_MODEL fill:#e1f5ff
    style RERANK_MODEL fill:#ffe1f5
    style VLM fill:#e1ffe1
```

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582]()

## Stage 1: Document Preprocessing

The pipeline begins by converting documents into a format suitable for embedding. For PDF documents, each page is converted to an image using the `pdf2image` library.

### PDF to Image Conversion

The notebook provides utility functions for downloading and converting PDFs:

```python
def download_pdf(url, save_path="document.pdf"):
    response = requests.get(url)
    with open(save_path, 'wb') as f:
        f.write(response.content)
    return save_path

def pdf_to_images(pdf_path):
    images = convert_from_path(pdf_path)
    return images
```

These functions handle PDF acquisition and page-level image extraction. Each page becomes a separate document in the corpus for independent retrieval.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:170-183]()

### Document Input Format

Documents are prepared as input dictionaries with image paths:

```python
document_inputs = []
for idx, img in enumerate(document_images):
    img_path = f"temp_page_{idx}.png"
    img.save(img_path)
    document_inputs.append({"image": img_path})
```

The `Qwen3VLEmbedder` accepts inputs as a list of dictionaries, where each dictionary can contain `text`, `image`, `video`, or `instruction` keys. For detailed input format specifications, see [Input Format Specifications](#4.4).

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:254-258]()

## Stage 2: Embedding Generation

```mermaid
graph LR
    subgraph "Qwen3VLEmbedder Initialization"
        INIT["Qwen3VLEmbedder(__init__)"]
        MODEL_PATH["model_name_or_path"]
        CONFIG["max_length=8192<br/>normalize=True"]
        MODEL_PATH --> INIT
        CONFIG --> INIT
    end
    
    subgraph "Processing Pipeline"
        PROCESS["process()"]
        ENCODE["encode_input()"]
        POOL["AvgPooling"]
        NORM["L2 Normalization"]
        
        INIT --> PROCESS
        PROCESS --> ENCODE
        ENCODE --> POOL
        POOL --> NORM
    end
    
    subgraph "Output"
        QRY_OUT["query_embeddings<br/>torch.Size([M, 2048])"]
        DOC_OUT["document_embeddings<br/>torch.Size([N, 2048])"]
        
        NORM --> QRY_OUT
        NORM --> DOC_OUT
    end
```

### Embedder Initialization

The embedding model is instantiated from the Hugging Face model repository:

```python
from scripts.qwen3_vl_embedding import Qwen3VLEmbedder

embedder = Qwen3VLEmbedder("Qwen/Qwen3-VL-Embedding-2B")
```

The `Qwen3VLEmbedder` class wraps the underlying `Qwen3VLForConditionalGeneration` model and provides the `process()` method for generating normalized embeddings. The default embedding dimension is 2048 for the 2B model and 4096 for the 8B model.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:252]()

### Embedding Generation

Both query and document embeddings are generated using the same `process()` method:

```python
document_embeddings = embedder.process(document_inputs)
query_embeddings = embedder.process(queries)
```

The method returns normalized tensors of shape `[batch_size, embedding_dim]`. Normalization ensures that cosine similarity can be computed efficiently using dot products.

For distributed embedding generation, the evaluation framework provides the `encode_embeddings()` function which supports DDP-based parallelization across multiple GPUs.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:260-262](), [src/evaluation/mmeb_v2/eval_embedding.py:39-106]()

### Evaluation Framework Integration

The evaluation framework demonstrates production-grade embedding generation with distributed support:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `encode_embeddings()` | DDP-aware batch encoding | Progress tracking, distributed gathering, padding handling |
| `MMEBEmbeddingModel.encode_input()` | Core encoding logic | Batched processing, automatic device placement |
| `MultimodalEvalDataCollator` | Batch preparation | Tokenization, padding, pixel value processing |

The function signature shows the distributed encoding pattern:

```python
@torch.no_grad()
def encode_embeddings(
    model: MMEBEmbeddingModel,
    loader: DataLoader,
    encode_side: str,  # 'qry' or 'cand'
    full_dataset_len: int,
    description: str = "Encoding"
) -> tuple[np.ndarray, list]:
```

**Sources**: [src/evaluation/mmeb_v2/eval_embedding.py:39-46]()

## Stage 3: Initial Retrieval

The retrieval stage computes semantic similarity between query and document embeddings using cosine similarity (dot product of normalized vectors).

### Similarity Computation

```mermaid
graph LR
    subgraph "Input"
        Q["query_embedding<br/>[M, D]"]
        D["document_embeddings<br/>[N, D]"]
    end
    
    subgraph "Computation"
        MATMUL["@ (matrix multiply)<br/>similarity_scores"]
        ARGSORT["np.argsort()<br/>descending order"]
        TOPK["top_k_indices<br/>top_k_scores"]
        
        Q --> MATMUL
        D --> MATMUL
        MATMUL --> ARGSORT
        ARGSORT --> TOPK
    end
    
    subgraph "Output"
        RANKED["Ranked Document Indices<br/>[k]"]
        SCORES["Similarity Scores<br/>[k]"]
        
        TOPK --> RANKED
        TOPK --> SCORES
    end
```

The notebook implements a `retrieve_top_k()` function:

```python
def retrieve_top_k(query_embedding, document_embeddings, k=3):
    """Retrieve top-k most similar documents for a query"""
    if torch.is_tensor(query_embedding):
      query_embedding = query_embedding.cpu().float().numpy()
    if torch.is_tensor(document_embeddings):
      document_embeddings = document_embeddings.cpu().float().numpy()
    similarity_scores = query_embedding @ document_embeddings.T
    top_k_indices = np.argsort(similarity_scores)[-k:][::-1]
    top_k_scores = similarity_scores[top_k_indices]
    return top_k_indices, top_k_scores
```

The function performs the following operations:
1. Convert tensors to NumPy arrays if necessary
2. Compute similarity matrix via matrix multiplication: `query @ documents.T`
3. Sort by similarity scores in descending order
4. Return top-k document indices and their scores

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:294-303]()

### Retrieval Results

Example retrieval output from the notebook:

```
Query 1: How much did the world temperature change so far?
Top 3 pages (by similarity):
  1. Page 1 (score: 0.4605)
  2. Page 5 (score: 0.4408)
  3. Page 2 (score: 0.4360)
```

The initial retrieval provides a coarse-grained ranking based on semantic similarity. These candidates are then refined through reranking.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:306-318]()

## Stage 4: Reranking

Reranking improves retrieval accuracy by performing cross-attention between the query and each candidate document. The `Qwen3VLReranker` uses a single-tower architecture that jointly processes query-document pairs.

### Reranker Architecture

```mermaid
graph TB
    subgraph "Input Preparation"
        QUERY["query<br/>(text/image/video)"]
        DOCS["top_k documents<br/>from retrieval"]
        INSTR["instruction<br/>(optional)"]
    end
    
    subgraph "Qwen3VLReranker"
        PAIRS["Query-Document Pairs<br/>[(q,d1), (q,d2), ..., (q,dk)]"]
        PROCESS["process()<br/>batch encoding"]
        MODEL["Qwen3VLForSequenceClassification"]
        LOGITS["Classification Logits<br/>[batch, 2]"]
        SOFTMAX["Softmax<br/>yes/no probabilities"]
        YES_PROB["yes_logits[:, 1]<br/>relevance scores"]
        
        QUERY --> PAIRS
        DOCS --> PAIRS
        INSTR --> PAIRS
        PAIRS --> PROCESS
        PROCESS --> MODEL
        MODEL --> LOGITS
        LOGITS --> SOFTMAX
        SOFTMAX --> YES_PROB
    end
    
    subgraph "Output"
        SCORES["Reranker Scores<br/>[k]"]
        RERANKED["Reranked Indices<br/>argsort(scores)"]
        
        YES_PROB --> SCORES
        SCORES --> RERANKED
    end
```

### Reranker Usage

The reranker is initialized similarly to the embedder:

```python
from scripts.qwen3_vl_reranker import Qwen3VLReranker

reranker = Qwen3VLReranker("Qwen/Qwen3-VL-Reranker-2B")
```

Input preparation requires bundling the query with retrieved documents:

```python
reranker_inputs = {
    "instruction": "Retrieve pages relevant to the user's query about climate change.",
    "query": query_for_reranking,
    "documents": [{"image": f"temp_page_{idx}.png"} for idx in top_indices],
    "fps": 1.0
}

reranker_scores = reranker.process(reranker_inputs)
```

The `process()` method returns a NumPy array of relevance scores (probabilities) for each document. Higher scores indicate greater relevance.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:383-406]()

### Reranking Results

Example reranking output showing improved ranking:

```
Reranking results for: How much did the world temperature change so far?
  1. Page 1 (reranker score: 0.5188)
  2. Page 5 (reranker score: 0.4743)
  3. Page 2 (reranker score: 0.6626)

Best page after reranking: Page 2
```

The reranker changed the ranking order, promoting Page 2 (score 0.6626) over Page 1 (score 0.5188). This demonstrates the reranker's ability to identify more relevant documents through cross-attention.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:407-412]()

## Stage 5: Answer Generation

The final stage uses the generative vision-language model to produce natural language answers based on the top-ranked document and the user query.

### VLM Architecture Integration

```mermaid
graph TB
    subgraph "Input Preparation"
        BEST["best_page_idx<br/>argmax(reranker_scores)"]
        Q_TEXT["query['text']"]
        IMG["temp_page_N.png"]
        
        BEST --> IMG
    end
    
    subgraph "Message Formatting"
        MESSAGES["messages list<br/>role: user"]
        CONTENT["content: [image, text]"]
        PROMPT["Answer this question:<br/>query_text"]
        
        IMG --> CONTENT
        Q_TEXT --> PROMPT
        PROMPT --> CONTENT
        CONTENT --> MESSAGES
    end
    
    subgraph "Qwen3VLForConditionalGeneration"
        PROC["AutoProcessor<br/>apply_chat_template()"]
        TOKENIZE["tokenize=True<br/>return_tensors='pt'"]
        INPUTS["input_ids<br/>attention_mask<br/>pixel_values<br/>image_grid_thw"]
        GEN["generate()<br/>max_new_tokens=256"]
        DECODE["batch_decode()<br/>skip_special_tokens"]
        
        MESSAGES --> PROC
        PROC --> TOKENIZE
        TOKENIZE --> INPUTS
        INPUTS --> GEN
        GEN --> DECODE
    end
    
    subgraph "Output"
        ANSWER["Generated Answer<br/>natural language text"]
        DECODE --> ANSWER
    end
```

### Model Initialization

The generative model is loaded with automatic device mapping:

```python
from transformers import Qwen3VLForConditionalGeneration, AutoProcessor

vlm_model = Qwen3VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-VL-2B-Instruct",
    dtype="auto",
    device_map="auto"
).to("cuda")

processor = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-2B-Instruct")
```

For production deployments, Flash Attention 2 can be enabled for improved performance:

```python
vlm_model = Qwen3VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen3-VL-2B-Instruct",
    dtype=torch.bfloat16,
    attn_implementation="flash_attention_2",
    device_map="auto",
)
```

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:491-504]()

### Generation Pipeline

The generation process follows the standard Hugging Face transformers pattern:

1. **Message Construction**: Format the query and image as a chat message
2. **Template Application**: Convert to model input format using `apply_chat_template()`
3. **Generation**: Call `model.generate()` with appropriate parameters
4. **Decoding**: Convert token IDs back to text

Example message structure:

```python
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image",
                "image": f"temp_page_{best_page_idx}.png",
            },
            {
                "type": "text",
                "text": f"Based on this page from a climate change document, please answer the following question: {query_for_reranking['text']}"
            },
        ],
    }
]
```

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:509-523]()

### Input Processing and Generation

```python
inputs = processor.apply_chat_template(
    messages,
    tokenize=True,
    add_generation_prompt=True,
    return_dict=True,
    return_tensors="pt"
)
inputs = inputs.to(vlm_model.device)

generated_ids = vlm_model.generate(**inputs, max_new_tokens=256)
generated_ids_trimmed = [
    out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
]
output_text = processor.batch_decode(
    generated_ids_trimmed,
    skip_special_tokens=True,
    clean_up_tokenization_spaces=False
)
```

The `apply_chat_template()` method handles multimodal input serialization, tokenization, and formatting. The `generate()` method produces answer tokens which are decoded back to text.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:525-542]()

### Generation Results

Example output from the complete pipeline:

```
Query: How much did the world temperature change so far?

Answer:
Based on the information provided in the document, the world temperature has 
changed by approximately 1.1°C since the late 19th century.
```

The model successfully extracted and synthesized information from the retrieved document page to answer the query.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:544-566]()

## Complete Pipeline Example

The following table summarizes the data flow through each pipeline stage:

| Stage | Input | Processing | Output | Shape/Format |
|-------|-------|------------|--------|--------------|
| Preprocessing | PDF URL | `pdf_to_images()` | List of PIL Images | `[N_pages]` |
| Embedding (Docs) | List of images | `embedder.process()` | Document embeddings | `[N, 2048]` |
| Embedding (Query) | Text query | `embedder.process()` | Query embedding | `[1, 2048]` |
| Retrieval | Query + Doc embeddings | `retrieve_top_k()` | Top-k indices + scores | `[k]`, `[k]` |
| Reranking | Query + Top-k docs | `reranker.process()` | Refined scores | `[k]` |
| Selection | Reranker scores | `argmax()` | Best document index | scalar |
| Generation | Query + Best doc | `vlm_model.generate()` | Natural language answer | string |

### Memory Management

The notebook demonstrates memory-efficient practices by deleting models after use:

```python
del embedder  # After embedding generation
del reranker  # After reranking
```

This is particularly important when running multiple large models on limited GPU memory. The models can be reloaded if needed for subsequent queries.

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:363](), [examples/Qwen3VL_Multimodal_RAG.ipynb:471]()

## Performance Considerations

### Batch Processing

Both the embedder and reranker support batch processing for efficiency. The evaluation framework demonstrates optimal batch sizes:

```python
eval_qry_loader = DataLoader(
    eval_qry_dataset, 
    batch_size=eval_args.per_device_eval_batch_size, 
    collate_fn=eval_qry_collator, 
    num_workers=eval_args.dataloader_num_workers,
    pin_memory=True,
    shuffle=False
)
```

Typical batch sizes are 8-32 depending on available GPU memory and input complexity.

**Sources**: [src/evaluation/mmeb_v2/eval_embedding.py:208-215]()

### Distributed Processing

For large-scale deployments, the evaluation framework supports distributed encoding across multiple GPUs using PyTorch DDP:

```python
if dist.is_initialized():
    gathered_embeds = [torch.zeros_like(local_embeds_tensor) for _ in range(world_size)]
    dist.all_gather(gathered_embeds, local_embeds_tensor)
    
    gathered_infos = [None for _ in range(world_size)]
    dist.all_gather_object(gathered_infos, local_gt_infos)
```

This pattern enables efficient parallel processing of large document corpora.

**Sources**: [src/evaluation/mmeb_v2/eval_embedding.py:88-94]()

### Optimization Techniques

| Technique | Implementation | Benefit |
|-----------|----------------|---------|
| Flash Attention 2 | `attn_implementation="flash_attention_2"` | 2-3x faster attention computation |
| Mixed Precision | `torch.bfloat16` | Reduced memory footprint, faster compute |
| Normalized Embeddings | `normalize=True` | Faster similarity computation (dot product) |
| Batch Processing | `DataLoader` with appropriate `batch_size` | Improved GPU utilization |
| Pin Memory | `pin_memory=True` | Faster CPU-to-GPU data transfer |

**Sources**: [examples/Qwen3VL_Multimodal_RAG.ipynb:46](), [src/evaluation/mmeb_v2/eval_embedding.py:213]()

---

# Page: Two-Stage Retrieval Implementation

# Two-Stage Retrieval Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [examples/embedding_vllm.ipynb](examples/embedding_vllm.ipynb)
- [examples/rerank_results/image_rerank_results.pkl](examples/rerank_results/image_rerank_results.pkl)
- [examples/rerank_results/text_rerank_results.pkl](examples/rerank_results/text_rerank_results.pkl)
- [examples/reranker.ipynb](examples/reranker.ipynb)
- [examples/reranker_template.jinja](examples/reranker_template.jinja)
- [examples/reranker_vllm.ipynb](examples/reranker_vllm.ipynb)
- [scripts/evaluation/mmeb_v2/eval_reranker.sh](scripts/evaluation/mmeb_v2/eval_reranker.sh)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)

</details>



This page demonstrates how to implement an efficient two-stage retrieval system that combines the Qwen3-VL-Embedding and Qwen3-VL-Reranker models. The two-stage architecture balances speed (Stage 1) with accuracy (Stage 2) for production retrieval scenarios.

For the complete RAG pipeline including answer generation, see [Multimodal RAG Pipeline](#6.2). For basic embedding generation without reranking, see [Basic Embedding Generation](#6.1).

## Architecture Overview

```mermaid
graph TB
    subgraph "Input"
        Q["Query<br/>(text/image/video)"]
        C["Corpus<br/>(millions of items)"]
    end
    
    subgraph "Stage 1: Fast Retrieval"
        EMB["Qwen3VLEmbedder"]
        QE["Query Encoding<br/>embedder.process()"]
        CE["Corpus Encoding<br/>encode_corpus()"]
        SIM["Similarity Search<br/>torch.mm(q, c.T)"]
        TOPK["Top-K Selection<br/>torch.topk()"]
        
        Q --> QE
        C --> CE
        QE --> EMB
        CE --> EMB
        EMB --> SIM
        SIM --> TOPK
    end
    
    subgraph "Stage 2: Precise Reranking"
        RRK["Qwen3VLReranker"]
        PAIR["Query-Doc Pairs<br/>reranker.process()"]
        SCORE["Relevance Scores<br/>yes/no probabilities"]
        FINAL["Final Ranking<br/>np.argsort()"]
        
        TOPK --> PAIR
        Q --> PAIR
        PAIR --> RRK
        RRK --> SCORE
        SCORE --> FINAL
    end
    
    FINAL --> RESULT["Ranked Results"]
```

**Sources:** [examples/embedding.ipynb:1-657](), [examples/Qwen3VL_Multimodal_RAG.ipynb:1-582]()

## Stage 1: Dense Retrieval

### Corpus Encoding

The corpus must be encoded once and can be reused for multiple queries. The `encode_corpus` helper function processes large corpora in batches to manage memory:

```mermaid
graph LR
    CORPUS["Corpus Items<br/>List[Dict]"]
    BATCH["Batch Processing<br/>for i in range(0, len, batch_size)"]
    EMB["embedder.process(batch)"]
    CONCAT["torch.cat(embeddings)"]
    RESULT["Corpus Embeddings<br/>Tensor[N, D]"]
    
    CORPUS --> BATCH
    BATCH --> EMB
    EMB --> CONCAT
    CONCAT --> RESULT
```

The implementation is located in [examples/embedding.ipynb:148-155](). Key parameters:
- `batch_size`: Controls memory usage (typically 8-32)
- Output shape: `[num_documents, embedding_dim]` where `embedding_dim` is 2048 for 2B models or 4096 for 8B models

**Sources:** [examples/embedding.ipynb:148-155](), [examples/Qwen3VL_Multimodal_RAG.ipynb:254-262]()

### Query Encoding

Queries are encoded with optional task-specific instructions:

| Component | Description | Example |
|-----------|-------------|---------|
| `text` | Query text | `"How much did the world temperature change?"` |
| `image` | Query image path/URL | `"query_image.jpg"` |
| `instruction` | Task instruction | `"Retrieve passages that answer this question."` |

The query encoding at [examples/embedding.ipynb:291-293]() demonstrates instruction usage:

```python
query_inputs = [{"text": q['text'], "instruction": "Classify the news article."} 
                for q in queries]
query_embeddings = embedder.process(query_inputs)
```

**Sources:** [examples/embedding.ipynb:291-293](), [examples/embedding.ipynb:444-446](), [examples/embedding.ipynb:609-611]()

### Top-K Retrieval

The `retrieve_topk` function implements fast similarity search using matrix multiplication:

```mermaid
graph TB
    QE["Query Embeddings<br/>[Nq, D]"]
    CE["Corpus Embeddings<br/>[Nc, D]"]
    MM["Matrix Multiply<br/>torch.mm(q, c.T)"]
    SCORES["Similarity Scores<br/>[Nq, Nc]"]
    SORT["Sort Descending<br/>np.argsort()[::-1]"]
    TOPK["Top-K Indices<br/>and Scores"]
    
    QE --> MM
    CE --> MM
    MM --> SCORES
    SCORES --> SORT
    SORT --> TOPK
```

Implementation at [examples/embedding.ipynb:134-146]():

```python
def retrieve_topk(query_embeddings, corpus_embeddings, k=10):
    similarity_scores = torch.mm(query_embeddings, corpus_embeddings.T)
    results = []
    for i in range(len(query_embeddings)):
        scores = similarity_scores[i].cpu().float().numpy()
        ranked_indices = np.argsort(scores)[::-1][:k]
        ranked_scores = scores[ranked_indices]
        results.append({
            "ranked_indices": ranked_indices.tolist(),
            "ranked_scores": ranked_scores.tolist()
        })
    return results
```

**Complexity:** O(Nq × Nc × D) for computing similarities, O(Nq × Nc × log(k)) for top-k selection.

**Sources:** [examples/embedding.ipynb:134-146](), [examples/Qwen3VL_Multimodal_RAG.ipynb:294-303]()

## Stage 2: Reranking

### Query-Document Pair Construction

The reranker processes query-document pairs jointly through cross-attention. The input format differs from the embedding model:

```mermaid
graph LR
    QUERY["Query<br/>{text/image}"]
    DOCS["Top-K Documents<br/>[{text/image}, ...]"]
    PAIR["Construct Pairs<br/>for doc in docs"]
    INPUT["Reranker Input<br/>{query, documents, instruction}"]
    
    QUERY --> PAIR
    DOCS --> PAIR
    PAIR --> INPUT
```

Example from [examples/Qwen3VL_Multimodal_RAG.ipynb:399-404]():

```python
reranker_inputs = {
    "instruction": "Retrieve pages relevant to the user's query about climate change.",
    "query": query_for_reranking,
    "documents": [{"image": f"temp_page_{idx}.png"} for idx in top_indices],
    "fps": 1.0
}
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:399-404]()

### Relevance Scoring

The reranker produces binary classification scores indicating relevance:

| Component | Description | Range |
|-----------|-------------|-------|
| Input | Query + document pair | - |
| Model | `Qwen3VLReranker` | Single-tower architecture |
| Output | yes/no probabilities | [0.0, 1.0] |
| Score | P(yes \| query, doc) | Higher = more relevant |

Processing at [examples/Qwen3VL_Multimodal_RAG.ipynb:406-412]():

```python
reranker_scores = reranker.process(reranker_inputs)

for rank, (page_idx, score) in enumerate(zip(top_indices, reranker_scores), 1):
    print(f"  {rank}. Page {page_idx + 1} (reranker score: {score:.4f})")

best_page_idx = top_indices[np.argmax(reranker_scores)]
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:406-412]()

## Complete Implementation Example

### Step-by-Step Pipeline

```mermaid
graph TB
    START["Start"]
    
    subgraph "Initialization"
        LOAD_EMB["Load Embedder<br/>Qwen3VLEmbedder(model_path)"]
        LOAD_RRK["Load Reranker<br/>Qwen3VLReranker(model_path)"]
    end
    
    subgraph "Stage 1: Initial Retrieval"
        ENC_CORPUS["Encode Corpus<br/>corpus_emb = encode_corpus(docs)"]
        ENC_QUERY["Encode Query<br/>query_emb = embedder.process(query)"]
        RETRIEVE["Retrieve Top-K<br/>top_k = retrieve_topk(query_emb, corpus_emb, k=100)"]
    end
    
    subgraph "Stage 2: Reranking"
        PREPARE["Prepare Pairs<br/>pairs = {query, docs[top_k]}"]
        RERANK["Rerank<br/>scores = reranker.process(pairs)"]
        RESORT["Resort by Scores<br/>final = sort(top_k, scores)"]
    end
    
    END["Return Final Results"]
    
    START --> LOAD_EMB
    LOAD_EMB --> LOAD_RRK
    LOAD_RRK --> ENC_CORPUS
    ENC_CORPUS --> ENC_QUERY
    ENC_QUERY --> RETRIEVE
    RETRIEVE --> PREPARE
    PREPARE --> RERANK
    RERANK --> RESORT
    RESORT --> END
```

### Text Retrieval Example

Complete implementation from [examples/embedding.ipynb:476-656]():

**Corpus Encoding:**
```python
# Build corpus from dataset
text_ret_corpus = []
for item in text_ret_dataset:
    for passage in item['passages']['passage_text']:
        if passage not in text_ret_corpus:
            text_ret_corpus.append(passage)

# Encode corpus
text_ret_corpus_inputs = [{"text": p} for p in text_ret_corpus]
text_ret_corpus_embeddings = encode_corpus(text_ret_corpus_inputs, batch_size=8)
# Shape: [821, 2048]
```

**Query Encoding and Retrieval:**
```python
# Encode queries
text_ret_query_inputs = [{"text": q['query'], "instruction": "Retrieve relevant passages."} 
                         for q in text_ret_queries]
text_ret_query_embeddings = embedder.process(text_ret_query_inputs)

# Stage 1: Retrieve top-10
text_ret_results = retrieve_topk(text_ret_query_embeddings, 
                                 text_ret_corpus_embeddings, 
                                 TOP_K=10)
```

**Sources:** [examples/embedding.ipynb:476-656]()

### Multimodal Retrieval Example

For multimodal (image/video) retrieval from [examples/Qwen3VL_Multimodal_RAG.ipynb:243-412]():

**Document Encoding:**
```python
# Prepare image inputs from PDF pages
document_inputs = []
for idx, img in enumerate(document_images):
    img_path = f"temp_page_{idx}.png"
    img.save(img_path)
    document_inputs.append({"image": img_path})

# Encode documents
document_embeddings = embedder.process(document_inputs)
```

**Two-Stage Retrieval:**
```python
# Stage 1: Initial retrieval
query_embeddings = embedder.process(queries)
top_indices, top_scores = retrieve_top_k(query_embeddings[0], document_embeddings, k=3)

# Stage 2: Reranking
reranker_inputs = {
    "instruction": "Retrieve pages relevant to the user's query about climate change.",
    "query": query_for_reranking,
    "documents": [{"image": f"temp_page_{idx}.png"} for idx in top_indices],
    "fps": 1.0
}
reranker_scores = reranker.process(reranker_inputs)

# Final ranking
best_page_idx = top_indices[np.argmax(reranker_scores)]
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:243-412]()

## Performance Optimization

### Stage 1 Optimization

| Technique | Implementation | Benefit |
|-----------|----------------|---------|
| Batch encoding | `encode_corpus(..., batch_size=32)` | 3-5× speedup |
| GPU tensors | Keep embeddings on GPU | Avoid CPU-GPU transfers |
| FP16/BF16 | `torch_dtype=torch.bfloat16` | 2× memory reduction |
| MRL | Specify `embedding_dims` parameter | Faster similarity search |

The evaluation framework uses distributed encoding at [src/evaluation/mmeb_v2/eval_embedding.py:39-105]() with DDP for large-scale processing.

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:39-105]()

### Stage 2 Optimization

Reranking is more expensive than embedding, so optimizations focus on reducing the number of pairs:

| Parameter | Typical Value | Trade-off |
|-----------|---------------|-----------|
| `k` (top-k from Stage 1) | 10-100 | Recall vs. latency |
| Reranker batch size | 8-16 | Throughput vs. memory |

From [scripts/evaluation/mmeb_v2/eval_reranker.sh:69](), the evaluation uses:
```bash
TOPK=100
BATCH_SIZE=16
```

**Sources:** [scripts/evaluation/mmeb_v2/eval_reranker.sh:69-70]()

### Memory Management

```mermaid
graph TB
    subgraph "Memory Usage"
        CORPUS["Corpus Embeddings<br/>N × 2048 × 4 bytes"]
        MODEL_EMB["Embedding Model<br/>~4.4 GiB"]
        MODEL_RRK["Reranker Model<br/>~4.4 GiB"]
        KV["KV Cache<br/>~65 GiB available"]
    end
    
    subgraph "Strategies"
        UNLOAD["Unload embedder<br/>del embedder"]
        CACHE["Persist embeddings<br/>pickle.dump()"]
        LAZY["Lazy reranker load<br/>after Stage 1"]
    end
    
    CORPUS --> CACHE
    MODEL_EMB --> UNLOAD
    UNLOAD --> LAZY
```

Example from [examples/Qwen3VL_Multimodal_RAG.ipynb:363-364]():
```python
del embedder  # Free memory before loading reranker
```

**Sources:** [examples/Qwen3VL_Multimodal_RAG.ipynb:363-364](), [examples/Qwen3VL_Multimodal_RAG.ipynb:471-472]()

## vLLM Implementation

### High-Throughput Embedding

The vLLM backend provides optimized inference for production deployments:

```python
from vllm import LLM

# Initialize with pooling runner
llm = LLM(
    model="Qwen/Qwen3-VL-Embedding-2B",
    runner="pooling",
    trust_remote_code=True,
    dtype="bfloat16"
)

# Prepare inputs
prompts = [prepare_vllm_inputs(inp, llm) for inp in inputs]

# Batch embedding
outputs = llm.embed(prompts=prompts)
embeddings = [output.outputs.embedding for output in outputs]
```

**Sources:** [examples/embedding_vllm.ipynb:1-123]()

### High-Throughput Reranking

vLLM reranker initialization requires special configuration:

```python
llm = LLM(
    model="Qwen/Qwen3-VL-Reranker-2B",
    runner="pooling",
    trust_remote_code=True,
    dtype="bfloat16",
    hf_overrides={
        "architectures": ["Qwen3VLForSequenceClassification"],
        "classifier_from_token": ["no", "yes"],
        "is_original_qwen3_reranker": True
    }
)

# Process pairs
scores = llm.classify(prompts=prompts)
relevance_scores = [output.outputs.probs[0] for output in scores]
```

The `hf_overrides` parameter at [examples/reranker_vllm.ipynb:163]() configures the classification head.

**Sources:** [examples/reranker_vllm.ipynb:1-138](), [examples/reranker_vllm.ipynb:163]()

## Evaluation-Scale Implementation

### Distributed Encoding

The evaluation framework implements DDP-based distributed encoding at [src/evaluation/mmeb_v2/eval_embedding.py:86-105]():

```mermaid
graph TB
    subgraph "Rank 0"
        DATA0["Local Data Shard"]
        ENC0["encode_embeddings()"]
        EMB0["Local Embeddings"]
    end
    
    subgraph "Rank 1"
        DATA1["Local Data Shard"]
        ENC1["encode_embeddings()"]
        EMB1["Local Embeddings"]
    end
    
    subgraph "Synchronization"
        GATHER["dist.all_gather()"]
        CONCAT["torch.cat()"]
        TRUNC["Truncate Padding"]
    end
    
    DATA0 --> ENC0
    DATA1 --> ENC1
    ENC0 --> EMB0
    ENC1 --> EMB1
    EMB0 --> GATHER
    EMB1 --> GATHER
    GATHER --> CONCAT
    CONCAT --> TRUNC
```

Key operations:
- `dist.all_gather(gathered_embeds, local_embeds_tensor)` at [src/evaluation/mmeb_v2/eval_embedding.py:90]()
- `dist.all_gather_object(gathered_infos, local_gt_infos)` at [src/evaluation/mmeb_v2/eval_embedding.py:94]()
- Padding removal at [src/evaluation/mmeb_v2/eval_embedding.py:101]()

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:86-105]()

### Similarity Computation

For global retrieval, the framework computes similarity on GPU:

```python
# Convert to GPU tensors
qry_tensor = torch.from_numpy(qry_embeds).to(device)
cand_tensor = torch.from_numpy(cand_embeds).to(device)

# Compute similarity matrix [Nq, Nc]
scores = model.compute_similarity(qry_tensor, cand_tensor)

# Get ranked indices
_, ranked_indices = torch.sort(scores, dim=1, descending=True)
```

Implementation at [src/evaluation/mmeb_v2/eval_embedding.py:306-323]().

**Sources:** [src/evaluation/mmeb_v2/eval_embedding.py:306-323]()

## Configuration Examples

### Task-Specific Instructions

Different retrieval tasks benefit from specific instructions:

| Task | Instruction | Example |
|------|-------------|---------|
| Classification | `"Classify the news article."` | [examples/embedding.ipynb:291]() |
| QA | `"Retrieve passages that answer this question."` | [examples/embedding.ipynb:444]() |
| General | `"Retrieve relevant passages."` | [examples/embedding.ipynb:609]() |
| Document | `"Retrieve pages relevant to the user's query about climate change."` | [examples/Qwen3VL_Multimodal_RAG.ipynb:400]() |

**Sources:** [examples/embedding.ipynb:291](), [examples/embedding.ipynb:444](), [examples/embedding.ipynb:609](), [examples/Qwen3VL_Multimodal_RAG.ipynb:400]()

### Model Parameters

Standard configuration for both stages:

```python
# Embedding model
embedder = Qwen3VLEmbedder(
    model_name_or_path=MODEL_PATH,
    max_length=8192,
    max_frames=16,
    fps=1
)

# Reranker model
reranker = Qwen3VLReranker(
    model_name_or_path=RERANKER_PATH,
    torch_dtype=torch.bfloat16,
    attn_implementation="flash_attention_2"
)
```

From [examples/embedding.ipynb:93-98]() and [examples/Qwen3VL_Multimodal_RAG.ipynb:385-392]().

**Sources:** [examples/embedding.ipynb:93-98](), [examples/Qwen3VL_Multimodal_RAG.ipynb:385-392]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/arguments.py](src/evaluation/mmeb_v2/arguments.py)
- [src/evaluation/mmeb_v2/models.py](src/evaluation/mmeb_v2/models.py)

</details>



This document provides technical information for developers who want to extend, modify, or contribute to the Qwen3-VL-Embedding codebase. It covers the repository structure, core model classes, configuration systems, and patterns for adding new dataset loaders.

For information about using the models for inference, see [Usage Guide](#4). For running existing evaluations, see [Running Evaluations](#5.4).

---

## 7.1 Repository Structure

The repository follows a modular organization separating models, evaluation infrastructure, orchestration scripts, and examples.

### Directory Layout

```
Qwen3-VL-Embedding/
├── src/
│   ├── models/                      # Model implementations
│   │   ├── qwen3_vl_embedding.py   # Qwen3VLEmbedder class
│   │   └── qwen3_vl_reranker.py    # Qwen3VLReranker class
│   └── evaluation/
│       └── mmeb_v2/                 # Evaluation framework
│           ├── eval_embedding.py    # Embedding evaluation script
│           ├── eval_reranker.py     # Reranker evaluation script
│           ├── models.py            # MMEBEmbeddingModel wrapper
│           ├── arguments.py         # Configuration dataclasses
│           ├── data_loader.py       # AutoEvalPairDataset registry
│           └── data_loaders/        # Individual dataset loaders
│               ├── image_*.py
│               ├── video_*.py
│               └── visdoc_*.py
├── scripts/
│   ├── eval_embedding.sh            # Multi-node orchestration
│   ├── eval_reranker.sh             # Multi-node orchestration
│   ├── download_data.sh             # Data acquisition
│   └── gather_results.py            # Results aggregation
├── examples/
│   ├── embedding.ipynb              # Basic usage examples
│   ├── Multimodal_RAG.ipynb        # End-to-end pipeline
│   ├── embedding_vllm.ipynb        # vLLM examples
│   └── reranker_vllm.ipynb         # vLLM reranker
└── data/
    ├── image-tasks/                 # MMEB-V2 image datasets
    ├── video-tasks/                 # MMEB-V2 video datasets
    └── visdoc-tasks/                # Visual document datasets
```

### Module Organization

**Core Models** ([src/models/]()): Contains the primary model wrappers `Qwen3VLEmbedder` and `Qwen3VLReranker`. These classes provide the `process()` method interface for both Transformers and vLLM backends.

**Evaluation Framework** ([src/evaluation/mmeb_v2/]()): Implements a distributed evaluation pipeline with DDP support. The main entry points are [eval_embedding.py]() and [eval_reranker.py](), which orchestrate model loading, dataset iteration, and metric computation.

**Orchestration Scripts** ([scripts/]()): Shell scripts that launch distributed evaluation jobs using `torchrun`, handle multi-node coordination, and aggregate results. These scripts set environment variables and pass arguments to the Python evaluation scripts.

**Examples** ([examples/]()): Jupyter notebooks demonstrating various use cases from basic embedding generation to complete RAG pipelines. These serve as both documentation and integration tests.

**Sources**: Repository structure inferred from system diagrams and file organization.

---

## 7.2 Core Model Classes

The codebase uses several wrapper classes to adapt Hugging Face models for evaluation and distributed training.

### Class Hierarchy

```mermaid
graph TB
    subgraph "Model Implementations"
        Qwen3VLEmbedder["Qwen3VLEmbedder<br/>src/models/qwen3_vl_embedding.py"]
        Qwen3VLReranker["Qwen3VLReranker<br/>src/models/qwen3_vl_reranker.py"]
        HFModel["Qwen3VLForConditionalGeneration<br/>Hugging Face base model"]
    end
    
    subgraph "Evaluation Wrappers"
        MMEBModel["MMEBEmbeddingModel<br/>src/evaluation/mmeb_v2/models.py"]
    end
    
    subgraph "Configuration"
        ModelArgs["ModelArguments<br/>src/evaluation/mmeb_v2/arguments.py"]
        DataArgs["DataArguments"]
        EvalArgs["EvalArguments"]
        RerankArgs["RerankArguments"]
    end
    
    HFModel --> Qwen3VLEmbedder
    HFModel --> Qwen3VLReranker
    Qwen3VLEmbedder --> MMEBModel
    
    ModelArgs -.->|"configures"| MMEBModel
    DataArgs -.->|"configures"| EvalScript["eval_embedding.py"]
    EvalArgs -.->|"configures"| EvalScript
    RerankArgs -.->|"configures"| RerankScript["eval_reranker.py"]
    
    MMEBModel --> EvalScript
```

**Sources**: [src/evaluation/mmeb_v2/models.py](), [src/evaluation/mmeb_v2/arguments.py]()

---

### 7.2.1 MMEBEmbeddingModel

The `MMEBEmbeddingModel` class ([src/evaluation/mmeb_v2/models.py:10-122]()) wraps `Qwen3VLEmbedder` to provide distributed training capabilities and contrastive learning loss computation.

#### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Model Loading | `load()` classmethod instantiates `Qwen3VLEmbedder` |
| Embedding Encoding | `encode_input()` handles both raw and preprocessed inputs |
| Distributed Training | DDP setup via `dist.is_initialized()` check |
| Contrastive Learning | `forward()` computes cross-entropy loss with temperature scaling |
| Tensor Gathering | `_dist_gather()` collects embeddings across processes |
| Similarity Computation | `compute_similarity()` calculates cosine similarity matrix |

#### Initialization Pattern

```mermaid
graph LR
    subgraph "Initialization Flow"
        Load["MMEBEmbeddingModel.load()"]
        CreateEmbedder["Qwen3VLEmbedder()"]
        CheckDDP["dist.is_initialized()"]
        SetRank["dist.get_rank()<br/>dist.get_world_size()"]
        Return["MMEBEmbeddingModel<br/>instance"]
    end
    
    Load --> CreateEmbedder
    CreateEmbedder --> CheckDDP
    CheckDDP -->|"True"| SetRank
    CheckDDP -->|"False"| Return
    SetRank --> Return
```

The `load()` method ([src/evaluation/mmeb_v2/models.py:38-51]()) accepts:
- `model_name_or_path`: Path to model weights or Hugging Face Hub ID
- `normalize`: Whether to L2-normalize embeddings (default: `True`)
- `temperature`: Temperature for contrastive loss scaling (default: `0.02`)
- `instruction`: Default instruction prepended to queries
- `**kwargs`: Additional arguments passed to `Qwen3VLEmbedder`

#### Encoding Process

The `encode_input()` method ([src/evaluation/mmeb_v2/models.py:57-77]()) handles two input formats:

**Format 1: Preprocessed Tensors**
```python
inputs = {
    'input_ids': torch.Tensor,
    'attention_mask': torch.Tensor,
    'pixel_values': torch.Tensor,
    'image_grid_thw': torch.Tensor
}
```
For preprocessed inputs, it calls `self.encoder.forward()` directly and applies last-token pooling via `_pooling_last()` ([src/evaluation/mmeb_v2/models.py:79-84]()).

**Format 2: Raw Multimodal Inputs**
```python
inputs = {
    'text': str,
    'image': str | PIL.Image,
    'video': str,
    'instruction': str
}
```
For raw inputs, it delegates to `self.encoder.process()` which handles tokenization and preprocessing.

#### Distributed Contrastive Learning

The `forward()` method ([src/evaluation/mmeb_v2/models.py:86-109]()) implements in-batch contrastive learning:

1. **Encode Queries and Targets**: Calls `encode_input()` for `qry` and `tgt` batches
2. **Gather Across Processes**: Uses `_dist_gather()` to collect all embeddings if DDP is enabled
3. **Compute Similarity Matrix**: Calculates `scores = (qry @ tgt.T) / temperature`
4. **Create Targets**: Generates diagonal target indices for positive pairs
5. **Compute Loss**: Applies `CrossEntropyLoss` and scales by world size

The `_dist_gather()` method ([src/evaluation/mmeb_v2/models.py:111-117]()) uses `torch.distributed.all_gather()` to collect tensors from all processes while maintaining gradient flow for the local process.

**Sources**: [src/evaluation/mmeb_v2/models.py:10-122]()

---

### 7.2.2 Configuration Classes

The evaluation framework uses dataclasses from [src/evaluation/mmeb_v2/arguments.py]() to manage configuration.

#### Configuration Dataclasses

```mermaid
graph TB
    subgraph "Configuration Classes"
        ModelArgs["@dataclass ModelArguments"]
        DataArgs["@dataclass DataArguments"]
        EvalArgs["@dataclass EvalArguments"]
        RerankArgs["@dataclass RerankArguments"]
        TrainingArgs["TrainingArguments<br/>from transformers"]
    end
    
    subgraph "ModelArguments Fields"
        MA1["model_name_or_path: str"]
        MA2["normalize: bool = True"]
        MA3["instruction: str = 'Represent...'"]
    end
    
    subgraph "DataArguments Fields"
        DA1["dataset_config: str"]
        DA2["data_basedir: str"]
        DA3["encode_output_path: str"]
        DA4["rerank_output_path: str"]
    end
    
    subgraph "RerankArguments Fields"
        RA1["model_name_or_path: str"]
        RA2["instruction: str = 'Given a search...'"]
        RA3["topk: int = 100"]
    end
    
    TrainingArgs --> EvalArgs
    
    ModelArgs --- MA1
    ModelArgs --- MA2
    ModelArgs --- MA3
    
    DataArgs --- DA1
    DataArgs --- DA2
    DataArgs --- DA3
    DataArgs --- DA4
    
    RerankArgs --- RA1
    RerankArgs --- RA2
    RerankArgs --- RA3
```

#### ModelArguments

Defined at [src/evaluation/mmeb_v2/arguments.py:6-18](), this dataclass configures the embedding model:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `model_name_or_path` | `str` | Required | Path or Hub ID for model weights |
| `normalize` | `bool` | `True` | Apply L2 normalization to embeddings |
| `instruction` | `str` | `"Represent the user's input."` | Default instruction for queries |

#### DataArguments

Defined at [src/evaluation/mmeb_v2/arguments.py:20-38](), this dataclass configures dataset loading and output paths:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `dataset_config` | `str` | `None` | YAML file path with dataset configuration |
| `data_basedir` | `str` | `None` | Absolute path prepended to dataset paths |
| `encode_output_path` | `str` | `None` | Directory for saving embeddings |
| `rerank_output_path` | `str` | `None` | Directory for reranker outputs |

The `dataset_config` typically points to YAML files like `configs/image.yaml`, `configs/video.yaml`, or `configs/visdoc.yaml` that specify which datasets to evaluate.

#### EvalArguments

Defined at [src/evaluation/mmeb_v2/arguments.py:40-42](), this dataclass inherits from `transformers.TrainingArguments` and controls distributed execution parameters:
- `per_device_eval_batch_size`: Batch size per GPU
- `dataloader_num_workers`: Number of data loading workers
- `local_rank`: Process rank for DDP (set by `torchrun`)

#### RerankArguments

Defined at [src/evaluation/mmeb_v2/arguments.py:44-56](), this dataclass configures the reranking stage:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `model_name_or_path` | `str` | `None` | Path or Hub ID for reranker model |
| `instruction` | `str` | `"Given a search query..."` | Instruction for reranker |
| `topk` | `int` | `100` | Number of candidates to rerank |

#### Usage in Evaluation Scripts

Both [eval_embedding.py]() and [eval_reranker.py]() use `HfArgumentParser` to parse these dataclasses from command-line arguments or JSON files:

```python
from transformers import HfArgumentParser
parser = HfArgumentParser((ModelArguments, DataArguments, EvalArguments))
model_args, data_args, eval_args = parser.parse_args_into_dataclasses()
```

**Sources**: [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

## 7.3 Dataset Loader Development

The evaluation framework uses a registry pattern to manage 78+ dataset loaders. New datasets can be added by implementing the loader interface and registering it.

### Dataset Loader Architecture

```mermaid
graph TB
    subgraph "Registry System"
        Registry["AutoEvalPairDataset<br/>src/evaluation/mmeb_v2/data_loader.py"]
        Register["@register_dataset<br/>decorator"]
    end
    
    subgraph "Dataset Loader Implementation"
        LoaderFunc["data_prepare()<br/>function"]
        MetaHook["@add_metainfo_hook<br/>decorator"]
        Preprocess["Preprocessing<br/>frame extraction, path resolution"]
    end
    
    subgraph "Structured Output"
        QueryInput["query_input<br/>Dict[str, Any]"]
        CandInput["cand_input<br/>List[Dict[str, Any]]"]
        DatasetInfos["dataset_infos<br/>Dict[str, Any]"]
    end
    
    subgraph "Example Loaders"
        ImageCls["image_cls_dataset.py"]
        ImageQA["image_qa_dataset.py"]
        VideoQA["activitynetqa_dataset.py"]
        VideoRet["didemo_dataset.py"]
        MomentRet["moment_retrieval_datasets.py"]
    end
    
    Register --> LoaderFunc
    MetaHook --> LoaderFunc
    
    LoaderFunc --> Preprocess
    Preprocess --> QueryInput
    Preprocess --> CandInput
    Preprocess --> DatasetInfos
    
    Registry --> ImageCls
    Registry --> ImageQA
    Registry --> VideoQA
    Registry --> VideoRet
    Registry --> MomentRet
```

### Dataset Loader Interface

Each dataset loader must implement a `data_prepare()` function that returns a tuple of three elements:

```python
def data_prepare(
    data_dir: str,
    split: str = 'test',
    **kwargs
) -> Tuple[Dict, List[Dict], Dict]:
    """
    Args:
        data_dir: Base directory containing the dataset
        split: Dataset split ('train', 'test', 'val')
        **kwargs: Additional dataset-specific parameters
    
    Returns:
        query_input: Query specification
        cand_input: List of candidate documents
        dataset_infos: Metadata about the task
    """
    pass
```

### Output Format Specification

#### query_input Structure

Contains the query specification with optional multimodal content:

```python
query_input = {
    'text': str,              # Optional: text query
    'image': str | List[str], # Optional: image path(s) or URL(s)
    'video': str,             # Optional: video path
    'instruction': str,       # Task instruction
}
```

#### cand_input Structure

List of candidate documents, each with the same structure as `query_input`:

```python
cand_input = [
    {
        'text': str,
        'image': str | List[str],
        'video': str,
    },
    # ... more candidates
]
```

#### dataset_infos Structure

Metadata required for metric computation:

```python
dataset_infos = {
    'cand_names': List[str],  # Candidate identifiers for retrieval tasks
    'label_name': str,        # Ground truth label for classification tasks
    # Additional task-specific metadata
}
```

### Registration Pattern

Dataset loaders are registered using the `@register_dataset` decorator:

```python
from src.evaluation.mmeb_v2.data_loader import register_dataset

@register_dataset('my_dataset_name')
def data_prepare(data_dir, split='test', **kwargs):
    # Implementation
    return query_input, cand_input, dataset_infos
```

The registry is accessed via `AutoEvalPairDataset`:

```python
loader = AutoEvalPairDataset.get('my_dataset_name')
query, candidates, info = loader(data_dir='/path/to/data')
```

### Preprocessing Utilities

#### Path Resolution

For image datasets, resolve paths relative to the dataset directory:

```python
import os

def resolve_image_path(image_name: str, data_dir: str) -> str:
    """Resolve relative image path to absolute path."""
    return os.path.join(data_dir, 'images', image_name)
```

#### Video Frame Extraction

For video datasets, extract frames using OpenCV:

```python
import cv2

def extract_frames(video_path: str, num_frames: int = 8) -> List[str]:
    """Extract evenly-spaced frames from video."""
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
    
    frames = []
    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if ret:
            frame_path = f"/tmp/{video_path.stem}_frame_{idx}.jpg"
            cv2.imwrite(frame_path, frame)
            frames.append(frame_path)
    
    cap.release()
    return frames
```

#### Instruction Cleaning

Remove placeholder text from instructions:

```python
def clean_instruction(instruction: str) -> str:
    """Remove common placeholders from instruction text."""
    placeholders = ['<image>', '<video>', '{image}', '{video}']
    for placeholder in placeholders:
        instruction = instruction.replace(placeholder, '')
    return instruction.strip()
```

### Example: Image Classification Loader

A minimal image classification loader implementation:

```python
@register_dataset('image_cls_example')
def data_prepare(data_dir, split='test', **kwargs):
    import json
    
    # Load annotations
    anno_path = os.path.join(data_dir, f'{split}.json')
    with open(anno_path, 'r') as f:
        data = json.load(f)
    
    # Query input (typically empty for classification)
    query_input = {
        'image': resolve_image_path(data['image'], data_dir),
        'instruction': 'Classify this image.',
    }
    
    # Candidates (class labels as text)
    cand_input = [
        {'text': label}
        for label in data['classes']
    ]
    
    # Metadata
    dataset_infos = {
        'label_name': data['ground_truth_label'],
        'cand_names': data['classes'],
    }
    
    return query_input, cand_input, dataset_infos
```

### Example: Retrieval Loader

A minimal retrieval task loader:

```python
@register_dataset('retrieval_example')
def data_prepare(data_dir, split='test', **kwargs):
    import json
    
    # Load query and corpus
    with open(os.path.join(data_dir, f'{split}_query.json')) as f:
        query_data = json.load(f)
    with open(os.path.join(data_dir, 'corpus.json')) as f:
        corpus_data = json.load(f)
    
    # Query input
    query_input = {
        'text': query_data['text'],
        'instruction': 'Find relevant documents for this query.',
    }
    
    # Candidates (corpus documents)
    cand_input = [
        {
            'text': doc['text'],
            'image': resolve_image_path(doc['image'], data_dir)
        }
        for doc in corpus_data
    ]
    
    # Metadata
    dataset_infos = {
        'cand_names': [doc['id'] for doc in corpus_data],
        # Note: ground truth relevance is handled separately
    }
    
    return query_input, cand_input, dataset_infos
```

### Integration with Evaluation Pipeline

Once registered, dataset loaders are automatically discovered by the evaluation scripts. The YAML configuration files ([configs/image.yaml](), [configs/video.yaml](), etc.) specify which datasets to evaluate:

```yaml
datasets:
  - name: my_dataset_name
    type: classification  # or 'retrieval'
    data_dir: /path/to/dataset
    split: test
```

The evaluation script ([eval_embedding.py]()) iterates through configured datasets:

```python
# Load dataset configuration
with open(data_args.dataset_config) as f:
    config = yaml.safe_load(f)

# Process each dataset
for dataset_config in config['datasets']:
    loader = AutoEvalPairDataset.get(dataset_config['name'])
    query, candidates, info = loader(
        data_dir=dataset_config['data_dir'],
        split=dataset_config.get('split', 'test')
    )
    # ... encode and evaluate
```

**Sources**: System diagrams describing AutoEvalPairDataset registry pattern, inferred from evaluation framework architecture.

---

## Summary

This development guide covered three main areas:

1. **Repository Structure**: The modular organization with separate directories for models, evaluation, scripts, and examples
2. **Core Classes**: The `MMEBEmbeddingModel` wrapper for distributed training and configuration dataclasses for argument management
3. **Dataset Loaders**: The registry pattern for adding new evaluation datasets with standardized input/output formats

For implementing custom models or modifying existing architectures, refer to [Model Architecture](#3). For running evaluations with custom configurations, see [Running Evaluations](#5.4).

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document describes the physical organization of the Qwen3-VL-Embedding repository, including the directory layout, key files, and their purposes. This is a reference for developers who need to navigate the codebase, understand where different components are located, or contribute to the project.

For documentation on the core model classes and their APIs, see [Core Model Classes](#7.2). For guidance on implementing custom dataset loaders, see [Dataset Loader Development](#7.3).

---

## Overview

The repository follows a modular structure that separates source code, evaluation infrastructure, configuration files, examples, and data. The design emphasizes:

- **Clear separation of concerns**: Models, evaluation code, and examples are in distinct directories
- **Reproducibility**: Evaluation scripts and data loaders are self-contained
- **Extensibility**: Registry patterns and configuration files enable easy additions
- **Distribution support**: Shell scripts orchestrate distributed evaluation across multiple GPUs

---

## Top-Level Structure

The repository is organized into the following top-level directories and files:

```mermaid
graph TB
    ROOT["Repository Root"]
    
    ROOT --> SRC["src/<br/>Core source code"]
    ROOT --> SCRIPTS["scripts/<br/>Setup & evaluation scripts"]
    ROOT --> DATA["data/<br/>Evaluation datasets"]
    ROOT --> EXAMPLES["examples/<br/>Usage demonstrations"]
    ROOT --> MODELS["models/<br/>Downloaded model weights<br/>(gitignored)"]
    ROOT --> RESULTS["results/<br/>Evaluation outputs<br/>(gitignored)"]
    ROOT --> ASSETS["assets/<br/>Documentation resources"]
    ROOT --> README["README.md<br/>Main documentation"]
    ROOT --> GITIGNORE[".gitignore<br/>Exclusion rules"]
    
    SRC --> SRC_MODELS["models/<br/>Model implementations"]
    SRC --> SRC_EVAL["evaluation/<br/>Evaluation framework"]
    
    SCRIPTS --> SCRIPTS_SETUP["setup_environment.sh"]
    SCRIPTS --> SCRIPTS_EVAL["evaluation/mmeb_v2/<br/>Distributed eval launchers"]
    
    DATA --> DATA_EVAL["evaluation/mmeb_v2/<br/>Dataset configs & loaders"]
    DATA --> DATA_DL["evaluation/mmeb_v2/download_data.sh"]
    
    EXAMPLES --> EX_EMB["embedding.ipynb<br/>embedding_vllm.ipynb"]
    EXAMPLES --> EX_RERANK["reranker.ipynb<br/>reranker_vllm.ipynb"]
    EXAMPLES --> EX_RAG["Qwen3VL_Multimodal_RAG.ipynb"]
    
    style SRC fill:#e1f5ff
    style SCRIPTS fill:#fff5e1
    style DATA fill:#ffe1e1
    style EXAMPLES fill:#e1ffe1
```

**Sources:** [README.md:1-421](), [.gitignore:1-19]()

---

## Key Directories

### `src/` - Core Source Code

Contains the Python modules that implement the models and evaluation framework.

**Directory Structure: `src/`**

```mermaid
graph LR
    SRC["src/"]
    
    SRC --> MODELS["models/"]
    SRC --> EVAL["evaluation/"]
    
    MODELS --> EMB["qwen3_vl_embedding.py"]
    MODELS --> RERANK["qwen3_vl_reranker.py"]
    
    EMB --> EMB_CLASS["Qwen3VLEmbedder"]
    EMB_CLASS --> EMB_PROCESS["process() method"]
    
    RERANK --> RERANK_CLASS["Qwen3VLReranker"]
    RERANK_CLASS --> RERANK_PROCESS["process() method"]
    
    EVAL --> MMEB["mmeb_v2/"]
    
    MMEB --> EVAL_EMB["eval_embedding.py"]
    MMEB --> EVAL_RERANK_DIR["eval_reranker/"]
    MMEB --> LOADERS["dataset_loaders.py"]
    MMEB --> COLLATOR["collators.py"]
    MMEB --> ARGS["arguments.py"]
    
    EVAL_EMB --> MMEB_MODEL["MMEBEmbeddingModel"]
    EVAL_RERANK_DIR --> EVAL_RERANK_PY["eval_reranker.py"]
    
    LOADERS --> AUTO_EVAL["AutoEvalPairDataset"]
    AUTO_EVAL --> REGISTER["@register decorator"]
    
    COLLATOR --> COLLATOR_CLASS["MultimodalEvalDataCollator"]
    
    ARGS --> MODEL_ARGS["ModelArguments"]
    ARGS --> DATA_ARGS["DataArguments"]
    ARGS --> EVAL_ARGS["EvalArguments"]
```

**Key Components:**

| Path | Key Classes/Functions | Purpose |
|------|----------------------|---------|
| `src/models/qwen3_vl_embedding.py` | `Qwen3VLEmbedder`, `Qwen3VLEmbedder.process()` | Embedding model wrapper with unified multimodal processing |
| `src/models/qwen3_vl_reranker.py` | `Qwen3VLReranker`, `Qwen3VLReranker.process()` | Reranker model wrapper with query-document pair processing |
| `src/evaluation/mmeb_v2/eval_embedding.py` | `MMEBEmbeddingModel`, `encode_embeddings()`, `main()` | Distributed evaluation orchestration with PyTorch DDP |
| `src/evaluation/mmeb_v2/eval_reranker/` | `eval_reranker.py`, task-specific loaders | Reranker evaluation pipeline with dataset handlers |
| `src/evaluation/mmeb_v2/dataset_loaders.py` | `AutoEvalPairDataset`, `@register`, `data_prepare` functions | Registry pattern for pluggable dataset loaders (78+ datasets) |
| `src/evaluation/mmeb_v2/collators.py` | `MultimodalEvalDataCollator` | Batches multimodal inputs with tokenization and padding |
| `src/evaluation/mmeb_v2/arguments.py` | `ModelArguments`, `DataArguments`, `EvalArguments` | Configuration dataclasses for evaluation runs |

**Sources:** [README.md:162-169](), [README.md:198-206]()
</thinking>

---

### Registry Pattern for Dataset Loaders

Dataset loaders use a decorator-based registry pattern centered on `AutoEvalPairDataset`:

**Dataset Loader Registration Pattern**

```mermaid
graph TB
    REGISTRY["AutoEvalPairDataset<br/>class"]
    
    DECORATOR["@AutoEvalPairDataset.register()<br/>decorator"]
    
    BASE["data_prepare functions<br/>one per dataset"]
    
    BASE --> IMG_CLS["image_cls_prepare()"]
    BASE --> IMG_QA["image_qa_prepare()"]
    BASE --> IMG_I2T["image_i2t_prepare()"]
    BASE --> IMG_T2I["image_t2i_prepare()"]
    BASE --> VID_QA["activitynetqa_prepare()"]
    BASE --> VID_RET["didemo_prepare()"]
    BASE --> DOC["visdoc_prepare()"]
    BASE --> MORE["... 71+ more loaders"]
    
    DECORATOR --> |"wraps"| IMG_CLS
    DECORATOR --> |"wraps"| IMG_QA
    DECORATOR --> |"wraps"| IMG_I2T
    DECORATOR --> |"wraps"| IMG_T2I
    DECORATOR --> |"wraps"| VID_QA
    DECORATOR --> |"wraps"| VID_RET
    DECORATOR --> |"wraps"| DOC
    DECORATOR --> |"wraps"| MORE
    
    IMG_CLS & IMG_QA & IMG_I2T & IMG_T2I & VID_QA & VID_RET & DOC & MORE --> |"registered in"| REGISTRY
    
    REGISTRY --> |"get() method"| INSTANTIATE["Dataset instantiation<br/>in eval_embedding.py"]
    
    YAML["image.yaml<br/>video.yaml<br/>visdoc.yaml"] --> |"specifies task name"| INSTANTIATE
```

This pattern enables easy addition of new datasets without modifying core evaluation code. Each `data_prepare` function returns structured output with `query_input`, `cand_input`, and `dataset_infos` fields. See [Dataset Loader Development](#7.3) for implementation details.

**Sources:** [README.md:1-421]()

---

### `scripts/` - Setup and Evaluation Scripts

Shell scripts for environment setup and launching distributed evaluation jobs.

```mermaid
graph TB
    SCRIPTS["scripts/"]
    
    SCRIPTS --> SETUP["setup_environment.sh<br/>Install dependencies"]
    SCRIPTS --> EVAL_DIR["evaluation/mmeb_v2/"]
    
    EVAL_DIR --> EVAL_EMB["eval_embedding.sh<br/>Launch embedding evaluation"]
    EVAL_DIR --> EVAL_RERANK["eval_reranker.sh<br/>Launch reranker evaluation"]
    
    EVAL_EMB --> TORCHRUN["torchrun<br/>Multi-GPU/node spawning"]
    EVAL_RERANK --> TORCHRUN
    
    TORCHRUN --> PYTHON["Python eval modules<br/>src/evaluation/"]
```

**Key Scripts:**

| Script | Purpose | Key Actions |
|--------|---------|-------------|
| `scripts/setup_environment.sh` | Installs `uv` and all project dependencies | Creates `.venv/`, installs packages via `uv` |
| `scripts/evaluation/mmeb_v2/eval_embedding.sh` | Orchestrates distributed embedding evaluation | Calls `torchrun` → `eval_embedding.py` with DDP |
| `scripts/evaluation/mmeb_v2/eval_reranker.sh` | Orchestrates distributed reranker evaluation | Calls `torchrun` → `eval_reranker.py` with DDP |

**Script Execution Flow:**

```mermaid
graph LR
    SHELL["eval_embedding.sh<br/>eval_reranker.sh"]
    
    TORCHRUN["torchrun command"]
    
    PYTHON["Python evaluation<br/>entry point"]
    
    DDP["PyTorch DDP<br/>initialization"]
    
    MODEL["Model loading<br/>MMEBEmbeddingModel"]
    
    DATASET["Dataset loading<br/>AutoEvalPairDataset.get()"]
    
    EVAL_LOOP["Evaluation loop<br/>encode_embeddings()"]
    
    METRICS["Metric computation<br/>RankingMetrics"]
    
    RESULTS["Write results<br/>results/ directory"]
    
    SHELL --> TORCHRUN
    TORCHRUN --> PYTHON
    PYTHON --> DDP
    DDP --> MODEL
    DDP --> DATASET
    MODEL --> EVAL_LOOP
    DATASET --> EVAL_LOOP
    EVAL_LOOP --> METRICS
    METRICS --> RESULTS
```

**Sources:** [README.md:107-123](), [README.md:384-408]()

---

### `data/` - Evaluation Datasets and Configuration

Contains dataset configurations, download scripts, and dataset loaders for evaluation.

```mermaid
graph TB
    DATA["data/"]
    
    DATA --> EVAL_DATA["evaluation/mmeb_v2/"]
    
    EVAL_DATA --> DL_SCRIPT["download_data.sh<br/>Dataset acquisition"]
    EVAL_DATA --> CONFIGS["Dataset YAML configs"]
    EVAL_DATA --> TEMPLATES["Prompt templates"]
    EVAL_DATA --> DATASETS["Downloaded datasets<br/>(gitignored)"]
    
    CONFIGS --> IMG_YAML["image.yaml<br/>Image task configs"]
    CONFIGS --> VID_YAML["video.yaml<br/>Video task configs"]
    CONFIGS --> DOC_YAML["visdoc.yaml<br/>Visual doc configs"]
    
    TEMPLATES --> RERANK_TMPL["reranker_template.jinja<br/>Reranker prompt format"]
```

**Key Components:**

| Path | Purpose |
|------|---------|
| `data/evaluation/mmeb_v2/download_data.sh` | Downloads all MMEB v2 benchmark datasets |
| `data/evaluation/mmeb_v2/image.yaml` | Configuration for image classification, QA, and retrieval tasks |
| `data/evaluation/mmeb_v2/video.yaml` | Configuration for video QA, retrieval, and moment retrieval tasks |
| `data/evaluation/mmeb_v2/visdoc.yaml` | Configuration for visual document retrieval tasks |
| `data/evaluation/mmeb_v2/reranker_template.jinja` | Jinja2 template for formatting reranker model inputs |

**Note:** Downloaded datasets are excluded from version control via `.gitignore`, but `download_data.sh` is tracked to enable reproducible dataset acquisition.

**Sources:** [README.md:384-401](), [.gitignore:15-16]()

---

### `examples/` - Usage Demonstrations

Jupyter notebooks demonstrating different usage patterns and applications.

| Notebook | Key Components Demonstrated | Backend |
|----------|----------------------------|---------|
| `examples/embedding.ipynb` | `Qwen3VLEmbedder.process()` for text classification (AG News), image classification (CIFAR-10), text QA (SQuAD), image QA (VQAv2), text retrieval (MS MARCO), image retrieval (MS COCO) | Transformers |
| `examples/embedding_vllm.ipynb` | `LLM(runner='pooling')`, `llm.embed()` for high-throughput embedding generation | vLLM |
| `examples/reranker.ipynb` | `Qwen3VLReranker.process()` for text retrieval (MS MARCO), image retrieval (MS COCO) | Transformers |
| `examples/reranker_vllm.ipynb` | `LLM(hf_overrides)`, `llm.classify()` for high-throughput reranking | vLLM |
| `examples/Qwen3VL_Multimodal_RAG.ipynb` | `Qwen3VLEmbedder` + `Qwen3VLReranker` + `Qwen3VLForConditionalGeneration` in two-stage retrieval + generation pipeline | Transformers |

**Example Usage Patterns:**

```mermaid
graph TB
    subgraph "Transformers Backend Examples"
        EMB_NB["embedding.ipynb"]
        RRK_NB["reranker.ipynb"]
        RAG_NB["Qwen3VL_Multimodal_RAG.ipynb"]
        
        EMB_NB --> EMB_CLASS["Qwen3VLEmbedder(model_name_or_path)"]
        RRK_NB --> RRK_CLASS["Qwen3VLReranker(model_name_or_path)"]
        RAG_NB --> EMB_CLASS
        RAG_NB --> RRK_CLASS
        RAG_NB --> GEN_CLASS["Qwen3VLForConditionalGeneration"]
        
        EMB_CLASS --> EMB_PROC["process(inputs)"]
        RRK_CLASS --> RRK_PROC["process(query, documents)"]
    end
    
    subgraph "vLLM Backend Examples"
        EMB_VLLM["embedding_vllm.ipynb"]
        RRK_VLLM["reranker_vllm.ipynb"]
        
        EMB_VLLM --> VLLM_EMB["LLM(model, runner='pooling')"]
        RRK_VLLM --> VLLM_RRK["LLM(model, hf_overrides)"]
        
        VLLM_EMB --> VLLM_EMBED["llm.embed()"]
        VLLM_RRK --> VLLM_CLASS["llm.classify()"]
    end
```

**Sources:** [README.md:292-321](), [README.md:187-192](), [README.md:225-230]()

---

### `models/` - Downloaded Model Weights

This directory (excluded from version control) stores model weights downloaded from HuggingFace Hub or ModelScope:

```
models/
├── Qwen3-VL-Embedding-2B/
│   ├── config.json
│   ├── model.safetensors
│   ├── tokenizer.json
│   └── ...
├── Qwen3-VL-Embedding-8B/
├── Qwen3-VL-Reranker-2B/
└── Qwen3-VL-Reranker-8B/
```

Models can be downloaded using the commands documented in [Downloading Models](#2.2).

**Sources:** [README.md:126-150](), [.gitignore:14]()

---

### `results/` - Evaluation Outputs

This directory (excluded from version control) stores evaluation results including:

- **Cached embeddings**: `.pkl` files containing pre-computed embeddings
- **Evaluation scores**: `.json` files with task-specific metrics
- **Aggregated results**: Gathered outputs from distributed evaluation

The directory structure mirrors the task organization:

```
results/
├── embedding/
│   ├── image_cls/
│   ├── image_qa/
│   ├── video_ret/
│   └── ...
└── reranker/
    ├── image_ret/
    ├── video_ret/
    └── ...
```

**Sources:** [.gitignore:13]()

---

## Core File Types and Their Roles

The following diagram maps different file types to their roles in the system:

```mermaid
graph LR
    subgraph "Configuration & Templates"
        YAML["YAML files<br/>Dataset configs"]
        JINJA["Jinja templates<br/>Prompt formatting"]
    end
    
    subgraph "Python Modules"
        MODELS_PY["Model classes<br/>Qwen3VLEmbedder<br/>Qwen3VLReranker"]
        EVAL_PY["Evaluation modules<br/>eval_embedding.py<br/>eval_reranker"]
        LOADERS_PY["Dataset loaders<br/>AutoEvalPairDataset<br/>@register decorators"]
        ARGS_PY["Dataclasses<br/>ModelArguments<br/>EvalArguments"]
    end
    
    subgraph "Shell Scripts"
        SETUP_SH["setup_environment.sh<br/>Dependency installation"]
        EVAL_SH["eval_*.sh<br/>Distributed execution"]
        DL_SH["download_data.sh<br/>Dataset acquisition"]
    end
    
    subgraph "Notebooks"
        IPYNB["*.ipynb<br/>Usage examples"]
    end
    
    YAML --> LOADERS_PY
    JINJA --> MODELS_PY
    
    ARGS_PY --> EVAL_PY
    LOADERS_PY --> EVAL_PY
    MODELS_PY --> EVAL_PY
    
    SETUP_SH --> |"installs deps for"| MODELS_PY
    DL_SH --> |"downloads data for"| LOADERS_PY
    EVAL_SH --> |"launches"| EVAL_PY
    
    MODELS_PY --> IPYNB
```

**Sources:** [README.md:1-421]()

---

## Organizational Patterns

### Registry Pattern for Dataset Loaders

Dataset loaders use a decorator-based registry pattern centered on `AutoEvalPairDataset`:

```mermaid
graph TB
    REGISTRY["AutoEvalPairDataset<br/>Registry"]
    
    DECORATOR["@register decorator"]
    
    LOADERS["Dataset Loader Functions"]
    
    LOADERS --> IMG_CLS["image_cls_prepare"]
    LOADERS --> IMG_QA["image_qa_prepare"]
    LOADERS --> IMG_I2T["image_i2t_prepare"]
    LOADERS --> VID_QA["video_qa_prepare"]
    LOADERS --> DOC["visdoc_prepare"]
    
    DECORATOR --> |"registers"| IMG_CLS
    DECORATOR --> |"registers"| IMG_QA
    DECORATOR --> |"registers"| IMG_I2T
    DECORATOR --> |"registers"| VID_QA
    DECORATOR --> |"registers"| DOC
    
    IMG_CLS & IMG_QA & IMG_I2T & VID_QA & DOC --> |"added to"| REGISTRY
    
    REGISTRY --> |"instantiated by"| EVAL["eval_embedding.py<br/>eval_reranker"]
```

This pattern enables easy addition of new datasets without modifying core evaluation code. See [Dataset Loader Development](#7.3) for implementation details.

**Sources:** [README.md:1-421]()

---

### Configuration-Driven Evaluation

Evaluation tasks are configured through YAML files that specify:

- Dataset paths and download locations
- Task types (classification, QA, retrieval, grounding, moment retrieval)
- Modality-specific parameters (image resolution, video frame sampling)
- Metrics to compute (hit@k, ndcg@k, precision@k, recall@k)

**Evaluation Configuration Flow:**

```mermaid
graph TB
    YAML_CONFIG["data/evaluation/mmeb_v2/<br/>image.yaml<br/>video.yaml<br/>visdoc.yaml"]
    
    SHELL["eval_embedding.sh"]
    
    EVAL_PY["eval_embedding.py<br/>main() function"]
    
    PARSE["parse_yaml_config()<br/>load task definitions"]
    
    ARGS["EvalArguments dataclass<br/>ModelArguments dataclass<br/>DataArguments dataclass"]
    
    LOADER_CALL["AutoEvalPairDataset.get(task_name)"]
    
    DATASET["Dataset instance<br/>with data_prepare() output"]
    
    COLLATOR["MultimodalEvalDataCollator"]
    
    DATALOADER["torch.utils.data.DataLoader"]
    
    EVAL_LOOP["encode_embeddings()<br/>compute_metrics()"]
    
    YAML_CONFIG --> PARSE
    SHELL --> EVAL_PY
    EVAL_PY --> PARSE
    PARSE --> ARGS
    ARGS --> LOADER_CALL
    LOADER_CALL --> DATASET
    DATASET --> COLLATOR
    COLLATOR --> DATALOADER
    DATALOADER --> EVAL_LOOP
```

**YAML Configuration Structure:**

Each YAML file defines multiple task entries. For example, `image.yaml` contains:

- **Task identification**: `task_name`, `task_type` (e.g., `image_cls`, `image_qa`, `image_ret`)
- **Data location**: `data_path`, `image_root`
- **Processing parameters**: `max_length`, `min_pixels`, `max_pixels`
- **Evaluation settings**: `metrics`, `batch_size`

The evaluation scripts parse these configurations and pass them to `AutoEvalPairDataset.get()`, which returns the appropriate registered loader function.

**Sources:** [README.md:384-408]()

---

## Important Files Reference

### Documentation and Assets

| File | Purpose |
|------|---------|
| `README.md` | Main repository documentation with installation, usage, and performance benchmarks |
| `LICENSE` | Apache 2.0 license terms |
| `assets/qwen3vlembedding_technical_report.pdf` | Detailed technical report on model architecture and training |
| `.gitignore` | Specifies files and directories excluded from version control |

### Python Package Management

| File | Purpose |
|------|---------|
| `pyproject.toml` | Project metadata and dependency specifications (likely) |
| `.venv/` | Virtual environment directory (created by setup script, gitignored) |

**Sources:** [README.md:1-30](), [.gitignore:1-19]()

---

## Navigation Guidelines

When working with the codebase:

1. **To add a new model variant**: Modify or extend `src/models/qwen3_vl_embedding.py` or `src/models/qwen3_vl_reranker.py`

2. **To add a new evaluation task**: 
   - Add a loader function to `src/evaluation/mmeb_v2/dataset_loaders.py`
   - Register it with `@AutoEvalPairDataset.register()`
   - Update the corresponding YAML config in `data/evaluation/mmeb_v2/`

3. **To run distributed evaluation**:
   - Use shell scripts in `scripts/evaluation/mmeb_v2/`
   - Configure node/GPU allocation in the scripts
   - Results will be written to `results/`

4. **To create usage examples**:
   - Add Jupyter notebooks to `examples/`
   - Follow existing patterns for loading models and processing inputs

5. **To modify evaluation metrics**:
   - Update metric computation in `src/evaluation/mmeb_v2/eval_embedding.py`
   - Or in the reranker evaluation module

**Sources:** [README.md:1-421]()

---

# Page: Core Model Classes

# Core Model Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Qwen3VL_Multimodal_RAG.ipynb](examples/Qwen3VL_Multimodal_RAG.ipynb)
- [examples/embedding.ipynb](examples/embedding.ipynb)
- [src/evaluation/mmeb_v2/eval_embedding.py](src/evaluation/mmeb_v2/eval_embedding.py)
- [src/evaluation/mmeb_v2/models.py](src/evaluation/mmeb_v2/models.py)

</details>



This page provides reference documentation for the primary model classes in the Qwen3-VL-Embedding codebase. These classes implement the embedding, reranking, and evaluation functionality that forms the foundation of the system.

For usage examples and configuration options, see [Usage Guide](#4). For architectural explanations of how these models work together, see [System Architecture](#1.1). For detailed API documentation of specific classes, see [MMEBEmbeddingModel](#7.2.1) and [Configuration Classes](#7.2.2).

## Model Class Hierarchy

The codebase organizes model classes into three primary categories: core inference models, evaluation wrappers, and base models. The following diagram shows their relationships and locations in the codebase.

```mermaid
graph TB
    subgraph "Core Inference Models"
        EMB["Qwen3VLEmbedder<br/>src/models/qwen3_vl_embedding.py"]
        RRK["Qwen3VLReranker<br/>src/models/qwen3_vl_reranker.py"]
    end
    
    subgraph "Evaluation Wrappers"
        MMEB["MMEBEmbeddingModel<br/>src/evaluation/mmeb_v2/models.py"]
    end
    
    subgraph "Base Model Components"
        PROC["Qwen3VLProcessor<br/>transformers library"]
        BASE["Qwen3VLModel<br/>transformers library"]
        GEN["Qwen3VLForConditionalGeneration<br/>transformers library"]
    end
    
    EMB -->|"wraps"| BASE
    EMB -->|"uses"| PROC
    RRK -->|"wraps"| GEN
    RRK -->|"uses"| PROC
    MMEB -->|"wraps"| EMB
    MMEB -->|"adds DDP + pooling"| EMB
    
    BASE -->|"inherits from"| TF["transformers.PreTrainedModel"]
    GEN -->|"inherits from"| TF
```

**Sources:** [src/evaluation/mmeb_v2/models.py:1-155]()

## Class Overview

### Qwen3VLEmbedder

The `Qwen3VLEmbedder` class provides the primary interface for generating embeddings from multimodal inputs. Located in `src/models/qwen3_vl_embedding.py`, this class wraps a `Qwen3VLModel` instance and handles input preprocessing, encoding, and output normalization.

**Key Responsibilities:**
- Multimodal input processing (text, images, video)
- Instruction-aware encoding using default or custom instructions
- EOS token pooling to extract fixed-size embeddings
- Optional normalization of output embeddings
- Support for Matryoshka Representation Learning (MRL) dimension truncation

**Initialization Parameters:**
- `model_name_or_path`: Path or identifier for the pretrained model
- `default_instruction`: Default instruction prefix for queries (default: "Represent the user's input.")
- `attn_implementation`: Attention mechanism (e.g., "flash_attention_2")
- `torch_dtype`: Model precision (e.g., `torch.bfloat16`)
- `device_map`: Device placement strategy

**Core Methods:**
- `process(inputs, normalize=True)`: Main entry point for generating embeddings from a list of input dictionaries
- `forward(inputs)`: Low-level forward pass returning raw hidden states and attention masks

**Sources:** [src/evaluation/mmeb_v2/models.py:7](), [src/evaluation/mmeb_v2/models.py:46-50]()

### Qwen3VLReranker

The `Qwen3VLReranker` class implements the single-tower reranking model for computing relevance scores between queries and documents. Located in `src/models/qwen3_vl_reranker.py`, this class wraps a `Qwen3VLForConditionalGeneration` instance and uses a specialized prompt template to format inputs.

**Key Responsibilities:**
- Cross-attention computation between query and document pairs
- Relevance score extraction from yes/no token predictions
- Prompt template-based input formatting using Jinja2 templates
- Batch processing of query-document pairs

**Initialization Parameters:**
- `model_name_or_path`: Path or identifier for the pretrained reranker model
- `prompt_template_path`: Path to Jinja2 template for formatting inputs
- `attn_implementation`: Attention mechanism
- `torch_dtype`: Model precision
- `device_map`: Device placement strategy

**Core Methods:**
- `compute_score(pairs, normalize=True)`: Generate relevance scores for query-document pairs
- `forward(input_ids, attention_mask, pixel_values, vision_attention_mask)`: Low-level forward pass

**Sources:** Based on system architecture diagrams and repository structure

### MMEBEmbeddingModel

The `MMEBEmbeddingModel` class wraps `Qwen3VLEmbedder` to provide distributed evaluation capabilities with contrastive learning support. This class is specifically designed for use in the MMEB-V2 evaluation framework.

```mermaid
graph LR
    subgraph "MMEBEmbeddingModel Components"
        INIT["__init__(encoder, normalize, temperature)"]
        LOAD["load(model_name_or_path, **kwargs)<br/>classmethod"]
        ENCODE["encode_input(inputs)<br/>returns Tensor"]
        FORWARD["forward(qry, tgt)<br/>returns loss + reps"]
        SIM["compute_similarity(q_reps, p_reps)<br/>returns similarity matrix"]
    end
    
    subgraph "Internal Methods"
        POOL["_pooling_last(hidden_state, attention_mask)<br/>extracts last token"]
        GATHER["_dist_gather(t)<br/>DDP all_gather"]
    end
    
    subgraph "Properties"
        DEV["device property"]
        CFG["config property"]
        DDP["is_ddp flag"]
    end
    
    LOAD -->|"instantiates"| INIT
    ENCODE -->|"uses"| POOL
    FORWARD -->|"uses"| ENCODE
    FORWARD -->|"uses"| GATHER
    FORWARD -->|"computes"| SIM
    DEV & CFG -->|"delegate to"| ENCODER["self.encoder"]
```

**Key Features:**

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| **DDP Support** | Automatic detection and handling of PyTorch distributed training | [src/evaluation/mmeb_v2/models.py:24-27]() |
| **Contrastive Learning** | Built-in cross-entropy loss computation for training | [src/evaluation/mmeb_v2/models.py:86-109]() |
| **Flexible Pooling** | Last token pooling with attention mask handling | [src/evaluation/mmeb_v2/models.py:79-84]() |
| **Normalization** | Optional L2 normalization of embeddings | [src/evaluation/mmeb_v2/models.py:19-20](), [src/evaluation/mmeb_v2/models.py:70-71]() |
| **Temperature Scaling** | Configurable temperature for contrastive loss | [src/evaluation/mmeb_v2/models.py:20](), [src/evaluation/mmeb_v2/models.py:102]() |

**Initialization:**
```python
# Direct instantiation
model = MMEBEmbeddingModel(encoder=qwen3vl_embedder, normalize=True, temperature=0.02)

# Class method loading
model = MMEBEmbeddingModel.load(
    model_name_or_path="Qwen/Qwen3-VL-Embedding-2B",
    normalize=True,
    temperature=0.02,
    instruction="Custom instruction"
)
```

**Sources:** [src/evaluation/mmeb_v2/models.py:10-122]()

## Input Processing Flow

The following diagram maps the data flow from raw inputs through the model classes to final outputs, showing the concrete method names and data structures involved.

```mermaid
graph TB
    subgraph "Input Layer"
        RAW["Raw Input<br/>{text, image, video, instruction}"]
    end
    
    subgraph "Qwen3VLEmbedder Processing"
        PROC_IN["embedder.process(inputs)"]
        FWD["embedder.forward(preprocessed)"]
        HIDDEN["last_hidden_state Tensor<br/>shape: [batch, seq_len, hidden_dim]"]
        ATTN["attention_mask Tensor<br/>shape: [batch, seq_len]"]
    end
    
    subgraph "MMEBEmbeddingModel Processing"
        ENCODE["mmeb_model.encode_input(inputs)"]
        POOL["_pooling_last(hidden_state, attention_mask)"]
        NORM["torch.nn.functional.normalize(pooled)"]
        OUTPUT["Embeddings Tensor<br/>shape: [batch, embed_dim]"]
    end
    
    subgraph "Similarity Computation"
        SIM_METHOD["compute_similarity(q_reps, p_reps)"]
        MATMUL["torch.matmul(q_reps, p_reps.T)"]
        SCORES["Similarity Matrix<br/>shape: [num_queries, num_passages]"]
    end
    
    RAW -->|"dict or list of dicts"| PROC_IN
    PROC_IN --> FWD
    FWD --> HIDDEN
    FWD --> ATTN
    
    RAW -->|"alternative path"| ENCODE
    ENCODE -->|"calls process or forward"| HIDDEN
    HIDDEN --> POOL
    ATTN --> POOL
    POOL -->|"if normalize=True"| NORM
    NORM --> OUTPUT
    
    OUTPUT --> SIM_METHOD
    SIM_METHOD --> MATMUL
    MATMUL --> SCORES
```

**Sources:** [src/evaluation/mmeb_v2/models.py:57-77](), [src/evaluation/mmeb_v2/models.py:79-84](), [src/evaluation/mmeb_v2/models.py:119-121]()

## Distributed Training Support

The `MMEBEmbeddingModel` class provides built-in support for PyTorch Distributed Data Parallel (DDP) training and evaluation. The following table summarizes the distributed computing features:

| Feature | Implementation | Code Reference |
|---------|---------------|----------------|
| **Initialization Detection** | Checks `dist.is_initialized()` to enable DDP mode | [src/evaluation/mmeb_v2/models.py:24]() |
| **Rank and World Size** | Stores `process_rank` and `world_size` for coordination | [src/evaluation/mmeb_v2/models.py:26-27]() |
| **Tensor Gathering** | `_dist_gather()` performs all_gather across processes | [src/evaluation/mmeb_v2/models.py:111-117]() |
| **Loss Scaling** | Multiplies loss by world_size for gradient accumulation | [src/evaluation/mmeb_v2/models.py:108]() |
| **Contiguous Tensors** | Ensures tensor memory layout for NCCL communication | [src/evaluation/mmeb_v2/models.py:113]() |

**DDP Forward Pass Logic:**
1. Each process encodes its local batch of queries and targets [src/evaluation/mmeb_v2/models.py:90-91]()
2. If DDP is enabled, all embeddings are gathered across processes [src/evaluation/mmeb_v2/models.py:96-98]()
3. Similarity scores are computed using all gathered embeddings [src/evaluation/mmeb_v2/models.py:102]()
4. Target indices are adjusted for multiple passages per query [src/evaluation/mmeb_v2/models.py:103-104]()
5. Cross-entropy loss is computed and scaled by world_size [src/evaluation/mmeb_v2/models.py:105-108]()

**Sources:** [src/evaluation/mmeb_v2/models.py:24-27](), [src/evaluation/mmeb_v2/models.py:86-117]()

## Model Comparison

The following table compares the key characteristics of the core model classes:

| Aspect | Qwen3VLEmbedder | Qwen3VLReranker | MMEBEmbeddingModel |
|--------|----------------|-----------------|-------------------|
| **Base Model** | Qwen3VLModel | Qwen3VLForConditionalGeneration | Qwen3VLEmbedder |
| **Architecture** | Dual-tower encoder | Single-tower with cross-attention | Evaluation wrapper |
| **Output Type** | Dense embeddings (2048d or 4096d) | Scalar relevance scores | Dense embeddings |
| **Input Format** | Independent queries/documents | Query-document pairs | Same as Qwen3VLEmbedder |
| **Pooling Strategy** | EOS token extraction | Token prediction (yes/no) | Last token with attention mask |
| **Primary Use Case** | Fast retrieval and indexing | Precise reranking | Distributed evaluation |
| **DDP Support** | No | No | Yes |
| **Normalization** | Optional L2 | Not applicable | Optional L2 |
| **Temperature Scaling** | No | No | Yes (for contrastive loss) |

**Sources:** [src/evaluation/mmeb_v2/models.py:10-122](), system architecture diagrams

## Class Instantiation Patterns

### Pattern 1: Direct Embedder Usage

```python
from src.models.qwen3_vl_embedding import Qwen3VLEmbedder

embedder = Qwen3VLEmbedder(
    model_name_or_path="Qwen/Qwen3-VL-Embedding-2B",
    default_instruction="Represent the user's input.",
    attn_implementation="flash_attention_2",
    torch_dtype=torch.bfloat16,
    device_map="cuda"
)

embeddings = embedder.process([
    {"text": "Query text"},
    {"image": "path/to/image.jpg"}
])
```

### Pattern 2: Evaluation Wrapper

```python
from src.evaluation.mmeb_v2.models import MMEBEmbeddingModel

model = MMEBEmbeddingModel.load(
    model_name_or_path="Qwen/Qwen3-VL-Embedding-2B",
    normalize=True,
    temperature=0.02,
    instruction="Custom instruction"
)

qry_inputs = {"text": "query text"}
tgt_inputs = {"text": "document text"}
result = model.forward(qry=qry_inputs, tgt=tgt_inputs)
```

### Pattern 3: Reranker Usage

```python
from src.models.qwen3_vl_reranker import Qwen3VLReranker

reranker = Qwen3VLReranker(
    model_name_or_path="Qwen/Qwen3-VL-Reranker-2B",
    prompt_template_path="path/to/template.jinja",
    attn_implementation="flash_attention_2",
    torch_dtype=torch.bfloat16
)

pairs = [
    ({"text": "query"}, {"text": "document1"}),
    ({"text": "query"}, {"text": "document2"})
]
scores = reranker.compute_score(pairs)
```

**Sources:** [src/evaluation/mmeb_v2/models.py:38-51](), [src/evaluation/mmeb_v2/models.py:125-155]()

## Properties and Attributes

### MMEBEmbeddingModel Properties

| Property | Type | Description | Delegation Target |
|----------|------|-------------|-------------------|
| `device` | `torch.device` | Device where model is located | `self.encoder.model.device` [src/evaluation/mmeb_v2/models.py:30-31]() |
| `config` | `PretrainedConfig` | Model configuration object | `self.encoder.model.config` [src/evaluation/mmeb_v2/models.py:34-35]() |
| `is_ddp` | `bool` | Whether DDP is initialized | `dist.is_initialized()` [src/evaluation/mmeb_v2/models.py:24]() |
| `process_rank` | `int` | Current process rank in DDP | `dist.get_rank()` [src/evaluation/mmeb_v2/models.py:26]() |
| `world_size` | `int` | Total number of processes | `dist.get_world_size()` [src/evaluation/mmeb_v2/models.py:27]() |

### MMEBEmbeddingModel Attributes

| Attribute | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `encoder` | `Qwen3VLEmbedder` | Wrapped embedding model | Required |
| `normalize` | `bool` | Whether to L2 normalize embeddings | `True` [src/evaluation/mmeb_v2/models.py:15]() |
| `temperature` | `float` | Temperature for contrastive loss | `0.02` [src/evaluation/mmeb_v2/models.py:16]() |
| `cross_entropy` | `nn.CrossEntropyLoss` | Loss function for contrastive learning | `reduction='mean'` [src/evaluation/mmeb_v2/models.py:21]() |

**Sources:** [src/evaluation/mmeb_v2/models.py:13-35]()

## Method Signatures

### Core Encoding Methods

```python
# MMEBEmbeddingModel.encode_input
def encode_input(self, inputs: Dict) -> Tensor:
    """
    Args:
        inputs: Dict with 'text', 'image', 'video', 'instruction' keys
                or preprocessed tensors with 'input_ids' key
                Can be single dict or list of dicts
    Returns:
        Tensor of shape [batch_size, embedding_dim]
    """
```

Reference: [src/evaluation/mmeb_v2/models.py:57-77]()

```python
# MMEBEmbeddingModel.forward
def forward(self, qry: Dict[str, Tensor] = None, tgt: Dict[str, Tensor] = None) -> Dict:
    """
    Args:
        qry: Query input dictionary
        tgt: Target/document input dictionary
    Returns:
        Dict containing:
            - loss: Contrastive loss (if both qry and tgt provided)
            - qry_reps: Query embeddings
            - tgt_reps: Target embeddings
    """
```

Reference: [src/evaluation/mmeb_v2/models.py:86-109]()

```python
# MMEBEmbeddingModel.compute_similarity
def compute_similarity(self, q_reps: Tensor, p_reps: Tensor) -> Tensor:
    """
    Args:
        q_reps: Query embeddings [num_queries, embedding_dim]
        p_reps: Passage embeddings [num_passages, embedding_dim]
    Returns:
        Similarity matrix [num_queries, num_passages]
    """
```

Reference: [src/evaluation/mmeb_v2/models.py:119-121]()

### Model Persistence Methods

```python
# MMEBEmbeddingModel.load
@classmethod
def load(cls, model_name_or_path: str, normalize: bool = True, 
         temperature: float = 0.02, instruction: Optional[str] = None, 
         **kwargs) -> "MMEBEmbeddingModel":
    """
    Load model from pretrained checkpoint.
    
    Args:
        model_name_or_path: HuggingFace model ID or local path
        normalize: Whether to L2 normalize embeddings
        temperature: Temperature for contrastive loss
        instruction: Default instruction for queries
        **kwargs: Additional arguments passed to Qwen3VLEmbedder
    Returns:
        Initialized MMEBEmbeddingModel instance
    """
```

Reference: [src/evaluation/mmeb_v2/models.py:37-51]()

```python
# MMEBEmbeddingModel.save
def save(self, output_dir: str):
    """
    Save model and processor to directory.
    
    Args:
        output_dir: Directory path for saving
    """
```

Reference: [src/evaluation/mmeb_v2/models.py:53-55]()

**Sources:** [src/evaluation/mmeb_v2/models.py:37-121]()

## Usage in Evaluation Pipeline

The `MMEBEmbeddingModel` class integrates with the MMEB-V2 evaluation framework as shown in the following diagram:

```mermaid
graph TB
    subgraph "Evaluation Script"
        SHELL["eval_embedding.sh"]
        PYTHON["eval_embedding.py"]
    end
    
    subgraph "Model Loading"
        LOAD["MMEBEmbeddingModel.load()"]
        CONFIG["ModelArguments dataclass"]
    end
    
    subgraph "Data Processing"
        DATASET["AutoEvalPairDataset"]
        COLLATOR["MultimodalEvalDataCollator"]
        BATCH["Batched inputs"]
    end
    
    subgraph "Encoding Loop"
        ENCODE["model.encode_input(batch)"]
        CACHE["Save to .pkl file"]
    end
    
    subgraph "Similarity Computation"
        LOAD_EMB["Load cached embeddings"]
        COMPUTE["model.compute_similarity(q, p)"]
        METRICS["RankingMetrics calculation"]
    end
    
    SHELL -->|"launches torchrun"| PYTHON
    PYTHON --> CONFIG
    CONFIG --> LOAD
    LOAD -->|"returns model instance"| ENCODE
    
    PYTHON --> DATASET
    DATASET --> COLLATOR
    COLLATOR --> BATCH
    BATCH --> ENCODE
    
    ENCODE -->|"per-batch"| CACHE
    CACHE -->|"after all batches"| LOAD_EMB
    LOAD_EMB --> COMPUTE
    COMPUTE --> METRICS
```

**Integration Points:**

1. **Model Initialization**: The evaluation script calls `MMEBEmbeddingModel.load()` with arguments from `ModelArguments` dataclass
2. **Batch Encoding**: For each batch from the data loader, `encode_input()` is called to generate embeddings [src/evaluation/mmeb_v2/models.py:57-77]()
3. **Caching**: Embeddings are saved to pickle files for efficient reuse
4. **Similarity Computation**: After all embeddings are generated, `compute_similarity()` computes the similarity matrix [src/evaluation/mmeb_v2/models.py:119-121]()
5. **Metric Calculation**: The similarity matrix is passed to `RankingMetrics` for NDCG, MAP, MRR computation

**Sources:** [src/evaluation/mmeb_v2/models.py:10-122](), evaluation framework architecture diagram

---

# Page: MMEBEmbeddingModel

# MMEBEmbeddingModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/models.py](src/evaluation/mmeb_v2/models.py)

</details>



## Purpose and Scope

The `MMEBEmbeddingModel` class is a specialized wrapper around `Qwen3VLEmbedder` designed specifically for the MMEB-V2 evaluation framework. It provides a consistent interface for distributed evaluation, contrastive learning, and similarity computation. This class is primarily used by the evaluation pipeline to encode inputs and compute metrics.

For information about using the embedding model directly in production, see [Embedding Generation](#4.1.1). For details on the evaluation framework architecture, see [Evaluation Framework Architecture](#5.2.1). For the underlying embedder implementation, see [Qwen3-VL-Embedding Model](#3.1).

**Sources:** [src/evaluation/mmeb_v2/models.py:10-11]()

---

## Class Architecture

The `MMEBEmbeddingModel` is implemented as a PyTorch `nn.Module` that wraps a `Qwen3VLEmbedder` instance and adds evaluation-specific functionality including normalization, temperature scaling, distributed training support, and contrastive loss computation.

### Component Diagram

```mermaid
graph TB
    subgraph MMEBEmbeddingModel["MMEBEmbeddingModel (nn.Module)"]
        ENCODER["encoder: Qwen3VLEmbedder"]
        NORMALIZE["normalize: bool"]
        TEMP["temperature: float"]
        LOSS["cross_entropy: nn.CrossEntropyLoss"]
        DDP_STATE["DDP State:<br/>is_ddp, process_rank, world_size"]
    end
    
    subgraph CoreMethods["Core Methods"]
        LOAD["load(model_name_or_path, normalize, temperature, instruction)"]
        ENCODE["encode_input(inputs: Dict)"]
        FORWARD["forward(qry, tgt)"]
        SIMILARITY["compute_similarity(q_reps, p_reps)"]
    end
    
    subgraph InternalMethods["Internal Methods"]
        POOL["_pooling_last(hidden_state, attention_mask)"]
        GATHER["_dist_gather(t: Tensor)"]
    end
    
    subgraph Properties["Properties"]
        DEVICE["device property"]
        CONFIG["config property"]
    end
    
    ENCODER --> ENCODE
    NORMALIZE --> ENCODE
    TEMP --> FORWARD
    LOSS --> FORWARD
    DDP_STATE --> FORWARD
    DDP_STATE --> GATHER
    
    LOAD --> ENCODER
    ENCODE --> POOL
    FORWARD --> ENCODE
    FORWARD --> GATHER
    FORWARD --> LOSS
    
    ENCODER --> DEVICE
    ENCODER --> CONFIG
    
    style MMEBEmbeddingModel fill:#f9f9f9
    style CoreMethods fill:#e1f5ff
    style InternalMethods fill:#fff5e1
```

**Sources:** [src/evaluation/mmeb_v2/models.py:10-28]()

---

## Initialization and Configuration

### Constructor Parameters

The `MMEBEmbeddingModel` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `encoder` | `Qwen3VLEmbedder` | Required | The underlying embedding model |
| `normalize` | `bool` | `True` | Whether to L2-normalize embeddings |
| `temperature` | `float` | `0.02` | Temperature scaling for contrastive loss |

**Sources:** [src/evaluation/mmeb_v2/models.py:13-21]()

### Class Method: load()

The `load()` class method provides a convenient way to instantiate the model from a pretrained checkpoint:

```python
MMEBEmbeddingModel.load(
    model_name_or_path: str,
    normalize: bool = True,
    temperature: float = 0.02,
    instruction: Optional[str] = None,
    **kwargs
) -> MMEBEmbeddingModel
```

| Parameter | Description |
|-----------|-------------|
| `model_name_or_path` | HuggingFace model identifier or local path |
| `normalize` | Whether to normalize embeddings |
| `temperature` | Temperature for contrastive loss scaling |
| `instruction` | Default instruction for query encoding |
| `**kwargs` | Additional arguments passed to `Qwen3VLEmbedder` (e.g., `attn_implementation`, `torch_dtype`, `device_map`) |

The method creates a `Qwen3VLEmbedder` with the default instruction "Represent the user's input." unless overridden.

**Sources:** [src/evaluation/mmeb_v2/models.py:37-51]()

### Distributed Training Setup

During initialization, the class detects whether PyTorch Distributed Data Parallel (DDP) is active and stores relevant state:

```mermaid
graph LR
    INIT["__init__()"]
    CHECK["dist.is_initialized()"]
    RANK["dist.get_rank()"]
    WORLD["dist.get_world_size()"]
    
    INIT --> CHECK
    CHECK -->|True| RANK
    CHECK -->|True| WORLD
    CHECK -->|False| SINGLE["is_ddp = False"]
    
    RANK --> STATE["process_rank stored"]
    WORLD --> STATE2["world_size stored"]
```

This state is used later for distributed gradient gathering and loss scaling.

**Sources:** [src/evaluation/mmeb_v2/models.py:23-27]()

---

## Encoding Methods

### encode_input()

The `encode_input()` method is the primary interface for generating embeddings from multimodal inputs:

```python
def encode_input(inputs: Dict) -> Tensor
```

**Input Format:** The method accepts two input formats:

1. **Raw multimodal inputs** (dict or list of dicts) containing keys like `'text'`, `'image'`, `'video'`, `'instruction'`
2. **Pre-processed tensor inputs** containing keys like `'input_ids'`, `'attention_mask'`, `'pixel_values'`

**Processing Flow:**

```mermaid
graph TB
    INPUT["inputs: Dict"]
    CHECK{"Contains<br/>'input_ids'?"}
    
    PREPROC["Pre-processed path"]
    RAW["Raw input path"]
    
    FORWARD["encoder.forward(inputs)"]
    PROCESS["encoder.process(inputs)"]
    
    EXTRACT["Extract last_hidden_state<br/>and attention_mask"]
    POOL["_pooling_last()"]
    NORM_CHECK{"normalize<br/>enabled?"}
    NORM["F.normalize(pooled, p=2, dim=-1)"]
    
    LISTCHECK{"Is single dict?"}
    LISTIFY["Convert to [inputs]"]
    
    OUTPUT["Return embeddings"]
    
    INPUT --> CHECK
    CHECK -->|Yes| PREPROC
    CHECK -->|No| RAW
    
    PREPROC --> FORWARD
    FORWARD --> EXTRACT
    EXTRACT --> POOL
    POOL --> NORM_CHECK
    NORM_CHECK -->|Yes| NORM
    NORM_CHECK -->|No| OUTPUT
    NORM --> OUTPUT
    
    RAW --> LISTCHECK
    LISTCHECK -->|Yes| LISTIFY
    LISTCHECK -->|No| PROCESS
    LISTIFY --> PROCESS
    PROCESS --> OUTPUT
```

**Sources:** [src/evaluation/mmeb_v2/models.py:57-77]()

### _pooling_last()

This internal method extracts the representation from the last non-padded token in each sequence:

```python
def _pooling_last(hidden_state: Tensor, attention_mask: Tensor) -> Tensor
```

The implementation:
1. Flips the attention mask along the sequence dimension
2. Finds the first non-zero position (which corresponds to the last actual token)
3. Indexes into the hidden state to extract that token's representation

**Sources:** [src/evaluation/mmeb_v2/models.py:79-84]()

---

## Properties

The class exposes two properties that delegate to the underlying encoder:

| Property | Returns | Description |
|----------|---------|-------------|
| `device` | `torch.device` | The device of the underlying model |
| `config` | `PretrainedConfig` | The model configuration object |

**Sources:** [src/evaluation/mmeb_v2/models.py:29-35]()

---

## Distributed Processing

### Forward Pass with DDP Support

The `forward()` method implements contrastive learning with full DDP support:

```python
def forward(
    qry: Dict[str, Tensor] = None,
    tgt: Dict[str, Tensor] = None
) -> Dict
```

**Processing Pipeline:**

```mermaid
graph TB
    QRY["qry: Dict"]
    TGT["tgt: Dict"]
    
    ENC_Q["encode_input(qry)"]
    ENC_T["encode_input(tgt)"]
    
    QRY_REPS["qry_reps: Tensor"]
    TGT_REPS["tgt_reps: Tensor"]
    
    DDP_CHECK{"is_ddp?"}
    
    GATHER_Q["_dist_gather(qry_reps)"]
    GATHER_T["_dist_gather(tgt_reps)"]
    
    ALL_Q["all_qry: Tensor"]
    ALL_T["all_tgt: Tensor"]
    
    MATMUL["torch.matmul(all_qry, all_tgt.T)"]
    SCALE["scores / temperature"]
    
    TARGET["Create target indices:<br/>arange(scores.size(0)) * ratio"]
    
    LOSS["cross_entropy(scores, target)"]
    
    DDP_SCALE{"is_ddp?"}
    SCALE_LOSS["loss * world_size"]
    
    OUTPUT["Return dict with loss,<br/>qry_reps, tgt_reps"]
    
    QRY --> ENC_Q
    TGT --> ENC_T
    
    ENC_Q --> QRY_REPS
    ENC_T --> TGT_REPS
    
    QRY_REPS --> DDP_CHECK
    TGT_REPS --> DDP_CHECK
    
    DDP_CHECK -->|Yes| GATHER_Q
    DDP_CHECK -->|Yes| GATHER_T
    DDP_CHECK -->|No| ALL_Q
    DDP_CHECK -->|No| ALL_T
    
    GATHER_Q --> ALL_Q
    GATHER_T --> ALL_T
    
    ALL_Q --> MATMUL
    ALL_T --> MATMUL
    
    MATMUL --> SCALE
    SCALE --> LOSS
    
    TARGET --> LOSS
    
    LOSS --> DDP_SCALE
    DDP_SCALE -->|Yes| SCALE_LOSS
    DDP_SCALE -->|No| OUTPUT
    SCALE_LOSS --> OUTPUT
```

**Key Aspects:**

1. **Encoding:** Both query and target inputs are encoded independently
2. **Gathering:** If DDP is active, representations are gathered from all processes
3. **Similarity Matrix:** Computed as `matmul(all_qry, all_tgt.T) / temperature`
4. **Target Labels:** Created with stride to handle unequal batch sizes
5. **Loss Scaling:** Multiplied by `world_size` in DDP mode to account for averaging

**Sources:** [src/evaluation/mmeb_v2/models.py:86-109]()

### _dist_gather()

The distributed gathering method collects tensors from all processes:

```python
def _dist_gather(t: Tensor) -> Tensor
```

**Implementation Details:**
1. Makes the input tensor contiguous in memory
2. Creates placeholder tensors for each process
3. Calls `dist.all_gather()` to collect all tensors
4. Replaces the current process's placeholder with the actual local tensor
5. Concatenates all tensors along dimension 0

**Sources:** [src/evaluation/mmeb_v2/models.py:111-117]()

---

## Similarity Computation

The `compute_similarity()` method provides a simple interface for computing pairwise similarities:

```python
def compute_similarity(q_reps: Tensor, p_reps: Tensor) -> Tensor
```

This method performs a matrix multiplication `q_reps @ p_reps.T` to compute all pairwise dot products. When embeddings are normalized (the default), this is equivalent to cosine similarity.

**Output Shape:** `(num_queries, num_passages)`

**Sources:** [src/evaluation/mmeb_v2/models.py:119-121]()

---

## Model Persistence

### save()

The `save()` method persists the model to disk:

```python
def save(output_dir: str)
```

This saves both:
- The underlying transformer model weights
- The processor configuration

**Sources:** [src/evaluation/mmeb_v2/models.py:53-55]()

---

## Usage Example

The following example demonstrates loading and using the model for multimodal similarity computation:

```python
# Load model with Flash Attention 2
model = MMEBEmbeddingModel.load(
    model_name_or_path='path/to/model',
    attn_implementation='flash_attention_2',
    torch_dtype=torch.bfloat16,
    device_map='cuda'
)

# Prepare inputs
inputs = {
    'inputs': [
        {
            'text': "a woman breaks an egg",
            'instruction': 'Find images that corresponds to the given summary.',
        },
        {
            'image': 'https://example.com/image.jpg',
        },
    ],
}

# Generate embeddings
embeddings = model.encode_input(**inputs)

# Compute similarity matrix
scores = model.compute_similarity(embeddings, embeddings)
```

**Sources:** [src/evaluation/mmeb_v2/models.py:124-155]()

---

## Integration with Evaluation Pipeline

The `MMEBEmbeddingModel` is used by the evaluation scripts as follows:

```mermaid
graph TB
    SCRIPT["eval_embedding.py"]
    LOAD["MMEBEmbeddingModel.load()"]
    DDP_WRAP["Wrap with torch.nn.parallel.DistributedDataParallel"]
    
    DATASET["AutoEvalPairDataset"]
    COLLATOR["MultimodalEvalDataCollator"]
    DATALOADER["torch.utils.data.DataLoader"]
    
    BATCH["Batch of query/target pairs"]
    FORWARD["model.forward(qry, tgt)"]
    ENCODE["model.encode_input(inputs)"]
    
    CACHE["Cache embeddings to .pkl"]
    METRICS["Compute RankingMetrics"]
    
    SCRIPT --> LOAD
    LOAD --> DDP_WRAP
    
    SCRIPT --> DATASET
    DATASET --> COLLATOR
    COLLATOR --> DATALOADER
    
    DATALOADER --> BATCH
    BATCH --> FORWARD
    BATCH --> ENCODE
    
    ENCODE --> CACHE
    CACHE --> METRICS
```

The model serves as the core component that:
1. Encodes multimodal inputs into fixed-dimensional vectors
2. Computes contrastive loss during training/validation
3. Produces embeddings for similarity search and ranking metrics

**Sources:** [src/evaluation/mmeb_v2/models.py:1-123]()

---

## Key Design Decisions

### Why a Wrapper Class?

The `MMEBEmbeddingModel` wrapper exists to:

1. **Standardize the interface** for evaluation across different model architectures
2. **Add evaluation-specific logic** (normalization, temperature, loss computation) without modifying the base `Qwen3VLEmbedder`
3. **Handle distributed training** transparently with DDP support
4. **Separate concerns** between production usage (`Qwen3VLEmbedder`) and evaluation (`MMEBEmbeddingModel`)

### Normalization and Temperature

- **Normalization** converts embeddings to unit vectors, making cosine similarity equivalent to dot product
- **Temperature** (default 0.02) scales the similarity scores, controlling the sharpness of the softmax distribution in contrastive learning

Lower temperature values make the model focus more on hard negatives.

**Sources:** [src/evaluation/mmeb_v2/models.py:10-21]()

---

# Page: Configuration Classes

# Configuration Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/arguments.py](src/evaluation/mmeb_v2/arguments.py)

</details>



## Purpose and Scope

This page documents the configuration dataclasses used throughout the evaluation framework in the Qwen3-VL-Embedding system. These classes define the arguments and parameters for model initialization, data loading, distributed evaluation execution, and reranking operations. All configuration classes are defined in [src/evaluation/mmeb_v2/arguments.py]() and are used extensively by the evaluation scripts documented in [5.4](#5.4) Running Evaluations.

For information about the evaluation framework architecture that uses these configurations, see [5.2.1](#5.2.1) Evaluation Framework Architecture. For the model classes themselves, see [7.2.1](#7.2.1) MMEBEmbeddingModel.

---

## Configuration Classes Overview

The evaluation framework uses four primary configuration dataclasses, each serving a distinct purpose in the evaluation pipeline:

| Class | Location | Purpose | Key Responsibility |
|-------|----------|---------|-------------------|
| `ModelArguments` | [src/evaluation/mmeb_v2/arguments.py:7-18]() | Model configuration | Specifies the embedding model, normalization settings, and default instructions |
| `DataArguments` | [src/evaluation/mmeb_v2/arguments.py:21-38]() | Data and I/O configuration | Defines dataset locations, output paths, and data directory structure |
| `EvalArguments` | [src/evaluation/mmeb_v2/arguments.py:41-42]() | Distributed training settings | Extends `TrainingArguments` for DDP configuration |
| `RerankArguments` | [src/evaluation/mmeb_v2/arguments.py:45-56]() | Reranking configuration | Specifies reranker model, instruction, and top-K parameters |

All classes use Python's `@dataclass` decorator with `field()` definitions that include metadata for help text and default values.

**Sources:** [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

## Configuration Flow in Evaluation Pipeline

```mermaid
graph TB
    subgraph "Configuration Files"
        YAML["dataset YAML configs<br/>(image.yaml, video.yaml, visdoc.yaml)"]
        CLI["Command-line arguments<br/>(bash scripts)"]
    end
    
    subgraph "Configuration Dataclasses"
        ModelArgs["ModelArguments<br/>- model_name_or_path<br/>- normalize<br/>- instruction"]
        DataArgs["DataArguments<br/>- dataset_config<br/>- data_basedir<br/>- encode_output_path"]
        EvalArgs["EvalArguments<br/>(extends TrainingArguments)<br/>- per_device_eval_batch_size<br/>- output_dir<br/>- local_rank"]
        RerankArgs["RerankArguments<br/>- model_name_or_path<br/>- instruction<br/>- topk"]
    end
    
    subgraph "Evaluation Scripts"
        EMBED_PY["eval_embedding.py<br/>parse_arguments()"]
        RERANK_PY["eval_reranker module<br/>parse_arguments()"]
    end
    
    subgraph "Core Components"
        MODEL["MMEBEmbeddingModel<br/>initialization"]
        LOADER["AutoEvalPairDataset<br/>dataset loading"]
        DDP["PyTorch DDP<br/>distributed processing"]
        RERANKER["Qwen3VLReranker<br/>initialization"]
    end
    
    YAML --> DataArgs
    CLI --> ModelArgs
    CLI --> DataArgs
    CLI --> EvalArgs
    CLI --> RerankArgs
    
    ModelArgs --> EMBED_PY
    DataArgs --> EMBED_PY
    EvalArgs --> EMBED_PY
    
    RerankArgs --> RERANK_PY
    DataArgs --> RERANK_PY
    
    EMBED_PY --> MODEL
    EMBED_PY --> LOADER
    EMBED_PY --> DDP
    
    RERANK_PY --> RERANKER
    RERANK_PY --> LOADER
    
    ModelArgs -.instruction.-> MODEL
    ModelArgs -.normalize.-> MODEL
    DataArgs -.dataset_config.-> LOADER
    DataArgs -.data_basedir.-> LOADER
    EvalArgs -.per_device_eval_batch_size.-> DDP
    RerankArgs -.topk.-> RERANKER
```

**Diagram: Configuration Flow Through Evaluation Pipeline**  
This diagram shows how configuration classes are populated from YAML files and command-line arguments, then passed to evaluation scripts that instantiate models and datasets using these configurations.

**Sources:** [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

## ModelArguments

The `ModelArguments` dataclass configures embedding model settings for evaluation.

### Field Specifications

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model_name_or_path` | `str` | *required* | HuggingFace Hub repository ID or local path to the embedding model |
| `normalize` | `bool` | `True` | Whether to L2-normalize query and document embeddings before similarity computation |
| `instruction` | `str` | `"Represent the user's input."` | Default instruction prepended to inputs for instruction-aware embedding generation |

### Usage Context

The `model_name_or_path` field accepts either:
- A HuggingFace Hub repository ID (e.g., `"Qwen/Qwen3-VL-Embedding-2B"`)
- An absolute or relative path to a locally saved model directory

The `normalize` field controls whether embeddings are normalized to unit length. Normalization is standard practice for cosine similarity computations and is enabled by default [src/evaluation/mmeb_v2/arguments.py:11-14]().

The `instruction` field provides a default instruction that can be overridden on a per-task basis. Different retrieval tasks may benefit from task-specific instructions (e.g., "Retrieve documents that answer the question" vs. "Find visually similar images") [src/evaluation/mmeb_v2/arguments.py:15-18]().

### Code Example

```python
model_args = ModelArguments(
    model_name_or_path="Qwen/Qwen3-VL-Embedding-2B",
    normalize=True,
    instruction="Given a query, retrieve relevant documents."
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:7-18]()

---

## DataArguments

The `DataArguments` dataclass specifies dataset locations, directory structure, and output paths for evaluation results.

### Field Specifications

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `dataset_config` | `str` | `None` | Path to YAML file defining dataset configurations (e.g., `configs/image.yaml`) |
| `data_basedir` | `str` | `None` | Absolute path to base directory containing all evaluation datasets; prepended to dataset paths |
| `encode_output_path` | `str` | `None` | Directory where encoded embeddings and similarity scores are saved as `.pkl` and `.json` files |
| `rerank_output_path` | `str` | `None` | Directory for reranking results; defaults to `{encode_output_path}/rerank_output` if not specified |

### Dataset Configuration YAML Structure

The `dataset_config` YAML files follow this structure:

```yaml
datasets:
  - name: "image_classification"
    type: "image_cls"
    path: "image_datasets/classification"
    split: "test"
    # ... additional task-specific parameters
```

The `data_basedir` is prepended to each dataset's `path` field to construct the full dataset path [src/evaluation/mmeb_v2/arguments.py:26-29]().

### Output Path Conventions

- **encode_output_path**: Contains cached embeddings in pickle format (`.pkl`) and evaluation scores in JSON format (`.json`)
- **rerank_output_path**: Contains reranked candidate lists and final relevance scores after the two-stage retrieval process [src/evaluation/mmeb_v2/arguments.py:35-38]()

### Code Example

```python
data_args = DataArguments(
    dataset_config="configs/image.yaml",
    data_basedir="/data/mmeb_datasets",
    encode_output_path="./outputs/embeddings",
    rerank_output_path="./outputs/rerank_results"
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:21-38]()

---

## EvalArguments

The `EvalArguments` dataclass extends HuggingFace's `TrainingArguments` to provide distributed training and evaluation configuration.

### Architecture

```mermaid
graph LR
    TrainingArguments["transformers.TrainingArguments<br/>(Base Class)"]
    EvalArguments["EvalArguments<br/>(Inherits all fields)"]
    
    TrainingArguments --> EvalArguments
    
    subgraph "Inherited Fields (Partial List)"
        BS["per_device_eval_batch_size"]
        OUT["output_dir"]
        RANK["local_rank"]
        WORLD["world_size"]
        DDP_FIND["ddp_find_unused_parameters"]
        FP16["fp16"]
        BF16["bf16"]
    end
    
    EvalArguments -.uses.-> BS
    EvalArguments -.uses.-> OUT
    EvalArguments -.uses.-> RANK
    EvalArguments -.uses.-> WORLD
    EvalArguments -.uses.-> DDP_FIND
    EvalArguments -.uses.-> FP16
    EvalArguments -.uses.-> BF16
```

**Diagram: EvalArguments Inheritance Structure**  
`EvalArguments` is a thin wrapper that provides all distributed training capabilities from `TrainingArguments` without adding custom fields.

### Key Inherited Fields

The `EvalArguments` class inherits all fields from `transformers.TrainingArguments` [src/evaluation/mmeb_v2/arguments.py:41-42](). The most relevant inherited fields for distributed evaluation include:

| Inherited Field | Purpose in Evaluation Context |
|-----------------|-------------------------------|
| `per_device_eval_batch_size` | Batch size per GPU during evaluation |
| `output_dir` | Directory for saving checkpoints and logs |
| `local_rank` | GPU rank in distributed training (set by `torchrun`) |
| `world_size` | Total number of processes in distributed setup |
| `ddp_find_unused_parameters` | Whether to find unused parameters in DDP |
| `fp16` / `bf16` | Mixed precision training/evaluation flags |
| `dataloader_num_workers` | Number of subprocesses for data loading |
| `dataloader_pin_memory` | Whether to pin memory in data loaders |

### Usage in Distributed Evaluation

The `eval_embedding.sh` and `eval_reranker.sh` scripts use `torchrun` to launch distributed processes. The `TrainingArguments` infrastructure automatically handles:
- Process group initialization via NCCL backend
- Rank and world size assignment
- Gradient synchronization (though not used during inference)
- Output directory creation and management

### Code Example

```python
eval_args = EvalArguments(
    output_dir="./outputs",
    per_device_eval_batch_size=8,
    dataloader_num_workers=4,
    fp16=True,
    local_rank=-1  # Automatically set by torchrun
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:41-42]()

---

## RerankArguments

The `RerankArguments` dataclass configures the reranking stage of the two-stage retrieval pipeline.

### Field Specifications

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model_name_or_path` | `str` | `None` | Path or HuggingFace repository ID for the Qwen3-VL-Reranker model |
| `instruction` | `str` | `"Given a search query, retrieve relevant candidates that answer the query."` | Instruction prepended to query-document pairs for relevance scoring |
| `topk` | `int` | `100` | Number of top candidates from embedding-based retrieval to rerank |

### Two-Stage Retrieval Context

The `topk` parameter defines the cutoff between the two retrieval stages:

1. **Stage 1 (Embedding-based recall)**: Fast similarity search retrieves top-K candidates from the full corpus
2. **Stage 2 (Reranking)**: Expensive cross-attention reranker scores only the top-K candidates

The default value of `topk=100` balances recall (ensuring relevant documents are in the candidate set) against computational cost (reranking overhead is proportional to K) [src/evaluation/mmeb_v2/arguments.py:56]().

### Instruction Format

The `instruction` field is incorporated into the reranker prompt template (typically defined in a Jinja file). The reranker uses a different default instruction than the embedding model because it performs a different task:
- **Embedding instruction**: Describes the semantic space (e.g., "Represent the document")
- **Reranker instruction**: Frames the relevance judgment task (e.g., "Given a query, determine if the document is relevant")

[src/evaluation/mmeb_v2/arguments.py:50-53]()

### Code Example

```python
rerank_args = RerankArguments(
    model_name_or_path="Qwen/Qwen3-VL-Reranker-2B",
    instruction="Determine if the document answers the user's question.",
    topk=100
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:45-56]()

---

## Configuration Parsing and Integration

```mermaid
graph TB
    subgraph "Shell Script Layer"
        EMBED_SH["eval_embedding.sh"]
        RERANK_SH["eval_reranker.sh"]
    end
    
    subgraph "Python Argument Parsing"
        PARSER["HfArgumentParser<br/>from transformers"]
        PARSE_FUNC["parse_arguments()<br/>function"]
    end
    
    subgraph "Dataclass Instantiation"
        MA["ModelArguments<br/>instance"]
        DA["DataArguments<br/>instance"]
        EA["EvalArguments<br/>instance"]
        RA["RerankArguments<br/>instance"]
    end
    
    subgraph "Model and Pipeline Setup"
        EMBEDDER["MMEBEmbeddingModel"]
        RERANKER["Qwen3VLReranker"]
        DATASET["AutoEvalPairDataset"]
        DDP_SETUP["DDP initialization"]
    end
    
    EMBED_SH -->|"--model_name_or_path<br/>--dataset_config<br/>--per_device_eval_batch_size"| PARSER
    RERANK_SH -->|"--model_name_or_path<br/>--topk<br/>--instruction"| PARSER
    
    PARSER --> PARSE_FUNC
    
    PARSE_FUNC -->|"parse_args_into_dataclasses()"| MA
    PARSE_FUNC -->|"parse_args_into_dataclasses()"| DA
    PARSE_FUNC -->|"parse_args_into_dataclasses()"| EA
    PARSE_FUNC -->|"parse_args_into_dataclasses()"| RA
    
    MA -->|"model_name_or_path<br/>normalize<br/>instruction"| EMBEDDER
    RA -->|"model_name_or_path<br/>instruction"| RERANKER
    DA -->|"dataset_config<br/>data_basedir"| DATASET
    EA -->|"local_rank<br/>per_device_eval_batch_size"| DDP_SETUP
    
    EMBEDDER --> EVAL_LOOP["Evaluation Loop"]
    RERANKER --> EVAL_LOOP
    DATASET --> EVAL_LOOP
    DDP_SETUP --> EVAL_LOOP
```

**Diagram: Configuration Parsing and Model Initialization Flow**  
This diagram traces the complete path from shell script arguments through dataclass instantiation to model and pipeline component initialization.

### Parsing Mechanism

The evaluation scripts use `transformers.HfArgumentParser` to automatically parse command-line arguments into dataclass instances. The parser:

1. Inspects dataclass field definitions and types
2. Generates command-line argument names from field names (e.g., `model_name_or_path` becomes `--model_name_or_path`)
3. Uses field metadata `"help"` strings for argument help text
4. Applies default values from field definitions
5. Validates argument types and raises errors for invalid inputs

This approach eliminates boilerplate argument parsing code and ensures consistency between configuration definition and usage.

### Integration Pattern

The typical integration pattern in evaluation scripts follows this structure:

```python
# Parse arguments into dataclass instances
parser = HfArgumentParser((ModelArguments, DataArguments, EvalArguments))
model_args, data_args, eval_args = parser.parse_args_into_dataclasses()

# Use configurations to initialize components
model = MMEBEmbeddingModel(
    model_name_or_path=model_args.model_name_or_path,
    normalize=model_args.normalize,
    instruction=model_args.instruction
)

# Load datasets based on configuration
dataset_loader = AutoEvalPairDataset(
    config_path=data_args.dataset_config,
    base_dir=data_args.data_basedir
)
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

## Field Reference Summary

### Complete Field Listing

| Configuration Class | Field Name | Type | Required | Default Value |
|---------------------|------------|------|----------|---------------|
| `ModelArguments` | `model_name_or_path` | `str` | Yes | - |
| `ModelArguments` | `normalize` | `bool` | No | `True` |
| `ModelArguments` | `instruction` | `str` | No | `"Represent the user's input."` |
| `DataArguments` | `dataset_config` | `str` | No | `None` |
| `DataArguments` | `data_basedir` | `str` | No | `None` |
| `DataArguments` | `encode_output_path` | `str` | No | `None` |
| `DataArguments` | `rerank_output_path` | `str` | No | `None` |
| `EvalArguments` | *(inherits all)* | *(various)* | - | *(see TrainingArguments)* |
| `RerankArguments` | `model_name_or_path` | `str` | No | `None` |
| `RerankArguments` | `instruction` | `str` | No | `"Given a search query, retrieve relevant candidates that answer the query."` |
| `RerankArguments` | `topk` | `int` | No | `100` |

### Command-Line Usage Examples

**Embedding evaluation:**
```bash
python eval_embedding.py \
  --model_name_or_path Qwen/Qwen3-VL-Embedding-2B \
  --normalize true \
  --instruction "Represent the document for retrieval." \
  --dataset_config configs/image.yaml \
  --data_basedir /data/mmeb_v2 \
  --encode_output_path ./outputs/embeddings \
  --per_device_eval_batch_size 8 \
  --output_dir ./outputs
```

**Reranking evaluation:**
```bash
python eval_reranker.py \
  --model_name_or_path Qwen/Qwen3-VL-Reranker-2B \
  --instruction "Determine relevance between query and document." \
  --topk 100 \
  --dataset_config configs/image.yaml \
  --encode_output_path ./outputs/embeddings \
  --rerank_output_path ./outputs/rerank
```

**Sources:** [src/evaluation/mmeb_v2/arguments.py:1-57]()

---

# Page: Dataset Loader Development

# Dataset Loader Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py](src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py)
- [src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py](src/evaluation/mmeb_v2/data/datasets/image_qa_dataset.py)
- [src/evaluation/mmeb_v2/data/datasets/moment_retrieval_datasets.py](src/evaluation/mmeb_v2/data/datasets/moment_retrieval_datasets.py)

</details>



This document provides a comprehensive guide for implementing custom dataset loaders for the MMEB-V2 evaluation framework. Dataset loaders are pluggable components that transform raw evaluation datasets into the standard format expected by the evaluation pipeline. Understanding this system is essential for adding support for new benchmark datasets or evaluation tasks.

For information about using existing dataset loaders during evaluation, see [Running Evaluations](#5.4). For details about the overall evaluation framework architecture, see [MMEB-V2 Evaluation Framework](#5.2).

## Dataset Loader Architecture

The evaluation system uses a registry pattern to enable pluggable dataset loaders. Each loader is responsible for loading raw data, processing it according to task-specific requirements, and transforming it into a standardized format that the evaluation pipeline can consume.

### Registry Pattern Overview

```mermaid
graph TB
    subgraph "Registry System"
        AUTO["AutoEvalPairDataset<br/>(Registry Class)"]
        REG_DECORATOR["@AutoEvalPairDataset.register(name)"]
    end
    
    subgraph "Dataset Loaders"
        LOADER_IMG["load_image_cls_dataset()"]
        LOADER_VID["load_egoschema_dataset()"]
        LOADER_MR["load_moment_retrieval_dataset()"]
        LOADER_CUSTOM["load_custom_dataset()"]
    end
    
    subgraph "Data Preparation"
        DATA_PREP["data_prepare()"]
        HOOK["@add_metainfo_hook"]
    end
    
    subgraph "Output"
        DATASET["HuggingFace Dataset<br/>query_input, cand_input,<br/>dataset_infos"]
    end
    
    REG_DECORATOR -->|"registers"| LOADER_IMG
    REG_DECORATOR -->|"registers"| LOADER_VID
    REG_DECORATOR -->|"registers"| LOADER_MR
    REG_DECORATOR -->|"registers"| LOADER_CUSTOM
    
    LOADER_IMG --> DATA_PREP
    LOADER_VID --> DATA_PREP
    LOADER_MR --> DATA_PREP
    LOADER_CUSTOM --> DATA_PREP
    
    HOOK --> DATA_PREP
    DATA_PREP --> DATASET
    AUTO -->|"lookup by name"| LOADER_IMG
    AUTO -->|"lookup by name"| LOADER_VID
```

**Diagram: Dataset Loader Registry Pattern**

The `AutoEvalPairDataset` class maintains a registry of dataset loaders. Each loader function is decorated with `@AutoEvalPairDataset.register(DATASET_PARSER_NAME)` to register itself under a unique name. During evaluation, the framework looks up the appropriate loader by name and invokes it to load and process the dataset.

**Sources:** [src/evaluation/mmeb_v2/data/datasets/base_eval_dataset.py](), [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:48](), [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:92]()

## Standard Data Format

All dataset loaders must return data in a standardized format. The evaluation pipeline expects a HuggingFace Dataset object with three specific columns:

| Column | Type | Description |
|--------|------|-------------|
| `query_input` | List[Dict] | Query information including text, image paths, video frames, and instructions |
| `cand_input` | List[List[Dict]] | Candidate documents, where each query has a list of candidate dictionaries |
| `dataset_infos` | List[Dict] | Metadata including ground truth labels, candidate names, and additional info |

### Query Input Structure

Each element in `query_input` is a dictionary with the following optional keys:

| Key | Type | Description |
|-----|------|-------------|
| `text` | str | Text query or question |
| `image` | str | Path to image file |
| `video` | List[str] | List of frame paths for video input |
| `instruction` | str | Task-specific instruction for the model |

### Candidate Input Structure

Each element in `cand_input` is a list of dictionaries. Each candidate dictionary can contain:

| Key | Type | Description |
|-----|------|-------------|
| `text` | str | Candidate text content |
| `image` | str | Path to candidate image |
| `video` | List[str] | List of frame paths for candidate video |
| `instruction` | str | Optional instruction for candidate encoding |

### Dataset Info Structure

Each element in `dataset_infos` contains metadata required for evaluation:

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `cand_names` | List | Yes | List of candidate identifiers |
| `label_name` | Any | Yes | Ground truth label identifier |
| `answer_idx` | int | Optional | Index of correct answer (for classification tasks) |

Additional task-specific fields can be included in `dataset_infos` for analysis and debugging purposes.

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:32-35](), [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:71-80]()

## Implementing a Dataset Loader

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Step 1: Import Dependencies"
        IMP1["from .base_eval_dataset import AutoEvalPairDataset"]
        IMP2["from .base_eval_dataset import add_metainfo_hook"]
        IMP3["from ...utils.dataset_utils import load_hf_dataset"]
    end
    
    subgraph "Step 2: Define data_prepare()"
        DP_SIG["data_prepare(batch_dict, *args, **kwargs)"]
        DP_DECORATOR["@add_metainfo_hook"]
        DP_LOGIC["Transform batch_dict into<br/>query_input, cand_input, dataset_infos"]
    end
    
    subgraph "Step 3: Register Loader"
        CONST["DATASET_PARSER_NAME = 'my_dataset'"]
        LOADER_SIG["load_my_dataset(model_args, data_args, **kwargs)"]
        LOADER_DECORATOR["@AutoEvalPairDataset.register(DATASET_PARSER_NAME)"]
    end
    
    subgraph "Step 4: Load and Transform"
        LOAD["dataset = load_hf_dataset(...)"]
        MAP["dataset.map(data_prepare, batched=True)"]
        SELECT["dataset.select_columns([...])"]
        RETURN["return dataset, corpus"]
    end
    
    IMP1 --> DP_DECORATOR
    IMP2 --> DP_DECORATOR
    DP_DECORATOR --> DP_SIG
    DP_SIG --> DP_LOGIC
    
    DP_LOGIC --> CONST
    CONST --> LOADER_DECORATOR
    LOADER_DECORATOR --> LOADER_SIG
    
    LOADER_SIG --> LOAD
    LOAD --> MAP
    MAP --> SELECT
    SELECT --> RETURN
    
    IMP3 --> LOAD
```

**Diagram: Dataset Loader Implementation Flow**

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:1-73]()

### Step 1: Import Required Components

All dataset loaders must import the registry class and hook decorator:

```python
from .base_eval_dataset import AutoEvalPairDataset, add_metainfo_hook
```

Depending on the data source and modality, you may also need:

- `from ...constant import EVAL_DATASET_HF_PATH` - for HuggingFace dataset paths
- `from ...utils.dataset_utils import load_hf_dataset, sample_dataset` - for loading utilities
- `from ...utils.vision_utils.vision_utils import process_video_frames, load_frames, save_frames` - for video processing

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:1-5](), [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:1-7]()

### Step 2: Define the data_prepare Function

The `data_prepare` function transforms raw dataset batches into the standard format. It must:

1. Be decorated with `@add_metainfo_hook`
2. Accept `batch_dict` as the first parameter
3. Accept `*args` and `**kwargs` for additional configuration
4. Return a dictionary with keys: `query_input`, `cand_input`, `dataset_infos`

Example structure from image classification:

[src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:8-41]()

Key implementation details:

- **Batched Processing**: The function receives batches of examples, where each field in `batch_dict` is a list
- **Path Construction**: Build absolute paths to images/videos using configuration parameters from `kwargs`
- **Instruction Handling**: Extract and clean task instructions, removing legacy tokens if present
- **Multimodal Assembly**: Combine text, images, and videos into the standard input format

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:8-41](), [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:13-86]()

### Step 3: Define the Loader Function

The loader function orchestrates the complete loading and transformation pipeline:

1. Define a unique `DATASET_PARSER_NAME` constant
2. Decorate the loader with `@AutoEvalPairDataset.register(DATASET_PARSER_NAME)`
3. Load the raw dataset
4. Apply `data_prepare` via `dataset.map()`
5. Select required columns
6. Return the dataset and corpus (usually `None`)

Example from image classification:

[src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:44-73]()

**Important Configuration Parameters:**

| Parameter | Source | Description |
|-----------|--------|-------------|
| `model_args` | Function argument | Model configuration (not typically used in loaders) |
| `data_args` | Function argument | Data configuration (not typically used in loaders) |
| `dataset_name` | `kwargs` | Name of the specific dataset to load |
| `num_sample_per_subset` | `kwargs` | Limit on number of samples to process |
| `image_root` / `video_root` | `kwargs` | Root directories for media files |
| `frame_root` | `kwargs` | Directory for extracted video frames |

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:48-73]()

### Step 4: Configure Dataset Mapping

The `dataset.map()` call applies `data_prepare` to all examples. Recommended parameters:

```python
dataset = dataset.map(
    lambda x: data_prepare(x, **kwargs),
    batched=True,              # Process in batches for efficiency
    batch_size=256,            # Adjust based on memory and data size
    num_proc=1,                # Use 1 process to avoid multiprocessing issues
    drop_last_batch=False,     # Keep all data
    load_from_cache_file=False,# Disable caching for fresh processing
    keep_in_memory=True,       # Keep in memory for faster access
)
```

After mapping, select only the required columns:

```python
dataset = dataset.select_columns(["query_input", "cand_input", "dataset_infos"])
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:60-69](), [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:100-110]()

## Handling Different Modalities

### Image-Based Datasets

For datasets with static images, the data preparation is straightforward:

```mermaid
graph LR
    RAW["Raw Data<br/>image path, text, labels"]
    PATH["Construct Absolute Path<br/>os.path.join(image_root, path)"]
    QUERY["Assemble Query<br/>text, image, instruction"]
    CAND["Assemble Candidates<br/>text options"]
    OUTPUT["Output Format"]
    
    RAW --> PATH
    PATH --> QUERY
    QUERY --> OUTPUT
    RAW --> CAND
    CAND --> OUTPUT
```

**Diagram: Image Dataset Processing Flow**

Example from image classification:

[src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:14-28]()

Key considerations:
- Use `os.path.join(image_root, qry_img_path)` to build absolute paths
- Remove legacy image tokens like `<|image_1|>` from instructions
- Images can be provided as file paths (strings)

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:14-28]()

### Video-Based Datasets

Video datasets require frame extraction and sampling. The processing pipeline is more complex:

```mermaid
graph TB
    VIDEO["Video File<br/>.mp4"]
    CHECK["Check if frames<br/>already extracted"]
    EXTRACT["Extract Frames<br/>cv2.VideoCapture()"]
    SAVE["Save as JPEG<br/>frame_dir/0000.jpeg"]
    LOAD["Load Frame Paths<br/>load_frames()"]
    SAMPLE["Sample Frames<br/>process_video_frames()"]
    QUERY["Assemble Query<br/>text, video frames,<br/>instruction"]
    
    VIDEO --> CHECK
    CHECK -->|"not exists"| EXTRACT
    CHECK -->|"exists"| LOAD
    EXTRACT --> SAVE
    SAVE --> LOAD
    LOAD --> SAMPLE
    SAMPLE --> QUERY
```

**Diagram: Video Dataset Processing Flow**

Example from EgoSchema dataset:

[src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:33-59]()

**Frame Extraction Process:**

1. **Check for Existing Frames**: Use `load_frames(frame_dir)` to see if frames were previously extracted
2. **Extract if Missing**: Use OpenCV to extract frames at regular intervals
3. **Sample Strategy**: Extract `max_frames_saved` frames uniformly across the video
4. **Storage Format**: Save frames as JPEG with zero-padded filenames (e.g., `0000.jpeg`)

**Frame Processing Configuration:**

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `max_frames_saved` | Maximum frames to extract from source video | 32-64 |
| `num_frames` | Number of frames to sample for model input | 8-16 |
| `frame_root` | Root directory for storing extracted frames | Set in YAML config |

[src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:33-59]()

**Sources:** [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:15-59](), [src/evaluation/mmeb_v2/data/datasets/moment_retrieval_datasets.py:26-38]()

### Mixed Modality Datasets

Some datasets combine text with images and/or videos. The query may include video while candidates are text-only, or vice versa:

Example from EgoSchema (video query, text candidates):

[src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:61-69]()

Example from moment retrieval (text query, video candidates):

[src/evaluation/mmeb_v2/data/datasets/moment_retrieval_datasets.py:40-77]()

**Sources:** [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:61-69](), [src/evaluation/mmeb_v2/data/datasets/moment_retrieval_datasets.py:40-77]()

## Advanced Features

### The add_metainfo_hook Decorator

The `@add_metainfo_hook` decorator adds task metadata to the output. This decorator:

- Automatically adds `task_type` field to `dataset_infos`
- Can inject additional metadata from `kwargs`
- Ensures consistent metadata across all dataset loaders

Apply it to your `data_prepare` function:

[src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:8]()

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:8]()

### Dataset Sampling

Use `sample_dataset()` utility to limit the number of examples processed:

```python
from ...utils.dataset_utils import sample_dataset

dataset = load_hf_dataset(EVAL_DATASET_HF_PATH[dataset_name])
dataset = sample_dataset(dataset, **kwargs)
```

The function respects the `num_sample_per_subset` parameter in `kwargs` and can also handle sampling configuration from YAML files.

**Sources:** [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:94-95](), [src/evaluation/mmeb_v2/data/datasets/moment_retrieval_datasets.py:96-101]()

### Video Frame Caching Strategy

For video datasets, implement a two-level caching strategy to avoid redundant frame extraction:

1. **Check Frame Directory**: Before extracting, check if frames already exist using `load_frames(frame_dir)`
2. **Extract Once**: If missing, extract frames and save to disk
3. **Reuse Frames**: Subsequent runs load pre-extracted frames from disk

This approach is demonstrated in the EgoSchema loader:

[src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:35-57]()

**Benefits:**
- Significantly faster evaluation on repeated runs
- Reduces disk I/O during batch processing
- Allows different sampling strategies without re-extraction

**Sources:** [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:35-57]()

### Error Handling Best Practices

Implement robust error handling in your data preparation:

```python
# Example: Check video file exists before processing
assert os.path.exists(video_path), f"Video not found: {video_path}"

# Example: Verify frame extraction succeeded
if not frames:
    print(f'Extracting frames for: {video_path}')
    # Perform extraction
```

Log informative messages for debugging:

[src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:38-57]()

**Sources:** [src/evaluation/mmeb_v2/data/datasets/egoschema_dataset.py:38-57]()

## Complete Example: Custom Dataset Loader

Here's the complete structure of a dataset loader, mapping each component to its role:

```mermaid
graph TB
    subgraph "File: my_custom_dataset.py"
        IMP["Imports<br/>AutoEvalPairDataset,<br/>add_metainfo_hook,<br/>utilities"]
        
        PROMPT["TASK_PROMPT constant<br/>Task instruction template"]
        
        DP["data_prepare()<br/>@add_metainfo_hook"]
        DP_PARSE["Parse batch_dict fields"]
        DP_BUILD["Build query_input"]
        DP_CAND["Build cand_input"]
        DP_INFO["Build dataset_infos"]
        DP_RET["Return dict with 3 keys"]
        
        NAME["DATASET_PARSER_NAME<br/>Unique identifier"]
        
        LOADER["load_my_dataset()<br/>@AutoEvalPairDataset.register()"]
        LOADER_LOAD["Load raw dataset"]
        LOADER_SAMPLE["Sample if needed"]
        LOADER_MAP["Apply data_prepare"]
        LOADER_SELECT["Select columns"]
        LOADER_RET["Return dataset, corpus"]
    end
    
    IMP --> PROMPT
    PROMPT --> DP
    DP --> DP_PARSE
    DP_PARSE --> DP_BUILD
    DP_PARSE --> DP_CAND
    DP_PARSE --> DP_INFO
    DP_BUILD --> DP_RET
    DP_CAND --> DP_RET
    DP_INFO --> DP_RET
    
    DP_RET --> NAME
    NAME --> LOADER
    LOADER --> LOADER_LOAD
    LOADER_LOAD --> LOADER_SAMPLE
    LOADER_SAMPLE --> LOADER_MAP
    LOADER_MAP --> LOADER_SELECT
    LOADER_SELECT --> LOADER_RET
```

**Diagram: Complete Dataset Loader Structure**

### Minimal Template

```python
# my_custom_dataset.py

import os
from .base_eval_dataset import AutoEvalPairDataset, add_metainfo_hook

TASK_PROMPT = "Your task instruction here."

@add_metainfo_hook
def data_prepare(batch_dict, *args, **kwargs):
    query_inputs, cand_inputs, dataset_infos = [], [], []
    
    # Process each example in the batch
    for field1, field2 in zip(batch_dict['field1'], batch_dict['field2']):
        # Build query
        query_inputs.append({
            "text": field1,
            "instruction": TASK_PROMPT,
        })
        
        # Build candidates
        cand_inputs.append([{"text": cand} for cand in field2])
        
        # Build metadata
        dataset_infos.append({
            "cand_names": field2,
            "label_name": field2[0],  # Assuming first is correct
        })
    
    return {
        "query_input": query_inputs,
        "cand_input": cand_inputs,
        "dataset_infos": dataset_infos,
    }

DATASET_PARSER_NAME = "my_custom_dataset"

@AutoEvalPairDataset.register(DATASET_PARSER_NAME)
def load_my_custom_dataset(model_args, data_args, *args, **kwargs):
    from datasets import load_dataset
    
    # Load raw dataset
    dataset = load_dataset("path/to/dataset", split="test")
    
    # Apply transformation
    dataset = dataset.map(
        lambda x: data_prepare(x, **kwargs),
        batched=True,
        batch_size=256,
        num_proc=1,
        drop_last_batch=False,
        load_from_cache_file=False,
        keep_in_memory=True,
    )
    
    # Select required columns
    dataset = dataset.select_columns(["query_input", "cand_input", "dataset_infos"])
    
    corpus = None
    return dataset, corpus
```

**Sources:** [src/evaluation/mmeb_v2/data/datasets/image_cls_dataset.py:1-73]()

## Integration with Evaluation Pipeline

Once your dataset loader is implemented:

1. **Place the file** in `src/evaluation/mmeb_v2/data/datasets/`
2. **Register automatically** - the `@AutoEvalPairDataset.register()` decorator handles registration
3. **Configure in YAML** - add your dataset to the appropriate configuration file (e.g., `image.yaml`, `video.yaml`)
4. **Run evaluation** - use `eval_embedding.sh` or `eval_reranker.sh` with your dataset name

The evaluation framework will automatically discover and use your loader when the dataset name matches the registered `DATASET_PARSER_NAME`.

**Sources:** [src/evaluation/mmeb_v2/data/datasets/base_eval_dataset.py]()

## Summary

Dataset loader development follows a structured pattern:

| Component | Purpose | Key Elements |
|-----------|---------|--------------|
| `data_prepare()` | Transform raw data to standard format | `@add_metainfo_hook`, batched processing, return dict with 3 keys |
| `DATASET_PARSER_NAME` | Unique identifier for registry | String constant |
| `load_*_dataset()` | Orchestrate loading and transformation | `@AutoEvalPairDataset.register()`, dataset.map(), return dataset and corpus |

By following this pattern, you can extend the MMEB-V2 evaluation framework to support new datasets and benchmarks while maintaining compatibility with the existing infrastructure.