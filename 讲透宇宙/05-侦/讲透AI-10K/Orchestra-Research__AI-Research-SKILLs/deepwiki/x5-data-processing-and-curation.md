<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Data Processing and Curation · fetched 2026-11-19 -->

# Data Processing and Curation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-tokenization/huggingface-tokenizers/references/algorithms.md](02-tokenization/huggingface-tokenizers/references/algorithms.md)
- [02-tokenization/huggingface-tokenizers/references/integration.md](02-tokenization/huggingface-tokenizers/references/integration.md)
- [02-tokenization/huggingface-tokenizers/references/pipeline.md](02-tokenization/huggingface-tokenizers/references/pipeline.md)
- [02-tokenization/huggingface-tokenizers/references/training.md](02-tokenization/huggingface-tokenizers/references/training.md)
- [02-tokenization/sentencepiece/references/algorithms.md](02-tokenization/sentencepiece/references/algorithms.md)
- [02-tokenization/sentencepiece/references/training.md](02-tokenization/sentencepiece/references/training.md)
- [03-fine-tuning/unsloth/SKILL.md](03-fine-tuning/unsloth/SKILL.md)
- [05-data-processing/nemo-curator/SKILL.md](05-data-processing/nemo-curator/SKILL.md)
- [05-data-processing/nemo-curator/references/deduplication.md](05-data-processing/nemo-curator/references/deduplication.md)
- [05-data-processing/nemo-curator/references/filtering.md](05-data-processing/nemo-curator/references/filtering.md)
- [05-data-processing/ray-data/SKILL.md](05-data-processing/ray-data/SKILL.md)
- [06-post-training/grpo-rl-training/SKILL.md](06-post-training/grpo-rl-training/SKILL.md)
- [08-distributed-training/deepspeed/SKILL.md](08-distributed-training/deepspeed/SKILL.md)
- [08-distributed-training/ray-train/SKILL.md](08-distributed-training/ray-train/SKILL.md)

</details>



## Purpose and Scope

This page documents the data processing and curation tools available in the AI Research Skills library for preparing large-scale training datasets. It covers **Ray Data** for distributed data processing and transformation, and **NeMo Curator** for GPU-accelerated data quality improvement and deduplication. Additionally, it details skills related to **tokenization**, a crucial step in preparing text data for language models.

For distributed training orchestration that consumes processed data, see [Distributed Training](#5.3.5). For post-training workflows that may require additional data preparation, see [Post-Training and Alignment](#5.3.1).

---

## Overview

The repository provides two complementary skills for data processing:

| Tool | Primary Use Case | Key Strength | Scale |
|------|-----------------|--------------|-------|
| **Ray Data** | ETL, preprocessing, batch inference | Distributed execution, framework integration | 100GB-10TB+ |
| **NeMo Curator** | LLM data curation, quality filtering, deduplication | GPU acceleration, multi-modal support | 1TB-100TB+ |

**Decision Matrix:**

- **Use Ray Data when:** Building data pipelines, preprocessing for training, batch inference, multi-modal data loading
- **Use NeMo Curator when:** Curating LLM training data, deduplicating web scrapes, filtering low-quality content, PII redaction
- **Use both when:** Processing Common Crawl → Ray Data for extraction → NeMo Curator for curation

Sources: [05-data-processing/ray-data/SKILL.md:1-326](), [05-data-processing/nemo-curator/SKILL.md:1-383]()

---

## Ray Data: Distributed Processing Architecture

### Core Execution Model

Ray Data uses streaming execution with lazy evaluation to process datasets larger than memory. The fundamental abstraction is `ray.data.Dataset`, which represents a distributed collection of data blocks.

**Ray Data Processing Pipeline**

```mermaid
graph TB
    subgraph "Data Sources"
        Parquet["ray.data.read_parquet()"]
        CSV["ray.data.read_csv()"]
        JSON["ray.data.read_json()"]
        Images["ray.data.read_images()"]
        Range["ray.data.range()"]
    end
    
    subgraph "Dataset Object"
        DS["ray.data.Dataset"]
    end
    
    subgraph "Transformation Operations"
        MapBatch["ds.map_batches(fn, batch_size)"]
        MapRow["ds.map(fn)"]
        Filter["ds.filter(fn)"]
        GroupBy["ds.groupby(col).count()"]
        Repartition["ds.repartition(n)"]
    end
    
    subgraph "GPU Acceleration"
        GPUTransform["map_batches(fn, num_gpus=1)"]
        CUDATensor["torch.tensor().cuda()"]
    end
    
    subgraph "Framework Integration"
        RayTrain["ray.train.get_dataset_shard()"]
        TorchDS["ds.to_torch()"]
        TensorFlowDS["ds.to_tf()"]
    end
    
    subgraph "Output Sinks"
        WriteParquet["ds.write_parquet()"]
        WriteCSV["ds.write_csv()"]
        IterBatches["ds.iter_batches()"]
    end
    
    Parquet --> DS
    CSV --> DS
    JSON --> DS
    Images --> DS
    Range --> DS
    
    DS --> MapBatch
    DS --> MapRow
    DS --> Filter
    DS --> GroupBy
    DS --> Repartition
    
    MapBatch --> GPUTransform
    GPUTransform --> CUDATensor
    
    DS --> RayTrain
    DS --> TorchDS
    DS --> TensorFlowDS
    
    MapBatch --> WriteParquet
    Filter --> WriteCSV
    DS --> IterBatches
```

Sources: [05-data-processing/ray-data/SKILL.md:45-121]()

### Key Dataset Operations

Ray Data provides three primary transformation primitives, each with different performance characteristics:

| Operation | Function | Batch Processing | Use Case |
|-----------|----------|------------------|----------|
| **Vectorized batch** | `map_batches(fn, batch_size=1000)` | Yes | Fast transformations on batches (recommended) |
| **Row-by-row** | `map(fn)` | No | Per-row operations (slower, simpler) |
| **Filtering** | `filter(fn)` | Row-based | Remove unwanted data |
| **Aggregation** | `groupby(col).count()` | Group-based | Statistics, grouping |

**Example: Batch Processing Pattern**

```python
# Efficient batch transformation
def process_batch(batch):
    batch["doubled"] = batch["value"] * 2
    return batch

ds = ds.map_batches(process_batch, batch_size=1000)
```

The `batch_size` parameter controls memory usage and throughput. Larger batches (1000-10000) enable better vectorization but consume more memory.

Sources: [05-data-processing/ray-data/SKILL.md:122-162]()

### GPU-Accelerated Transformations

Ray Data supports GPU acceleration via the `num_gpus` parameter in `map_batches()`. The framework automatically handles device placement and tensor transfers.

**GPU Transform Workflow**

```mermaid
graph LR
    subgraph "CPU Node"
        CPUBatch["Batch in CPU Memory"]
        ReadData["ray.data.read_parquet()"]
    end
    
    subgraph "GPU Worker"
        AllocGPU["Allocate GPU<br/>num_gpus=1"]
        TransferToGPU["Transfer to GPU Memory"]
        GPUCompute["torch.tensor().cuda()<br/>GPU Preprocessing"]
        TransferToCPU["Transfer back to CPU"]
    end
    
    subgraph "Result"
        ProcessedBatch["Processed Batch"]
    end
    
    ReadData --> CPUBatch
    CPUBatch --> AllocGPU
    AllocGPU --> TransferToGPU
    TransferToGPU --> GPUCompute
    GPUCompute --> TransferToCPU
    TransferToCPU --> ProcessedBatch
```

**Implementation Example:**

The GPU preprocessing function receives batches as dictionaries and returns processed results:

```python
def preprocess_images_gpu(batch):
    import torch
    images = torch.tensor(batch["image"]).cuda()
    processed = images * 255  # GPU computation
    return {"processed": processed.cpu().numpy()}

ds = ds.map_batches(
    preprocess_images_gpu,
    batch_size=64,
    num_gpus=1
)
```

Sources: [05-data-processing/ray-data/SKILL.md:163-179]()

### Ray Train Integration

Ray Data integrates with Ray Train for distributed training workflows through dataset sharding. Each training worker receives a shard of the dataset via `ray.train.get_dataset_shard()`.

**Training Integration Pattern**

```mermaid
graph TB
    subgraph "Dataset Preparation"
        CreateDS["train_ds = ray.data.read_parquet()"]
        Transform["train_ds.map_batches(preprocess)"]
    end
    
    subgraph "TorchTrainer Configuration"
        Trainer["TorchTrainer(<br/>train_func,<br/>datasets={'train': train_ds},<br/>scaling_config=ScalingConfig(<br/>  num_workers=4, use_gpu=True<br/>))"]
    end
    
    subgraph "Training Function (per worker)"
        GetShard["shard = ray.train.get_dataset_shard('train')"]
        IterBatches["for batch in shard.iter_batches(batch_size=32)"]
        TrainStep["model.train_on_batch(batch)"]
    end
    
    subgraph "Distributed Execution"
        Worker1["Worker 1: Shard 1/4"]
        Worker2["Worker 2: Shard 2/4"]
        Worker3["Worker 3: Shard 3/4"]
        Worker4["Worker 4: Shard 4/4"]
    end
    
    CreateDS --> Transform
    Transform --> Trainer
    Trainer --> GetShard
    GetShard --> IterBatches
    IterBatches --> TrainStep
    
    GetShard --> Worker1
    GetShard --> Worker2
    GetShard --> Worker3
    GetShard --> Worker4
```

**Code Pattern:**

```python
def train_func(config):
    train_ds = ray.train.get_dataset_shard("train")
    
    for epoch in range(10):
        for batch in train_ds.iter_batches(batch_size=32):
            # Train on batch
            pass
```

Each worker automatically receives a non-overlapping shard of the dataset, eliminating manual data splitting logic.

Sources: [05-data-processing/ray-data/SKILL.md:59-85](), [08-distributed-training/ray-train/SKILL.md:62-84]()

### Performance Optimization Patterns

Ray Data provides several tuning mechanisms for optimizing throughput:

| Technique | Parameter | Impact | When to Use |
|-----------|-----------|--------|-------------|
| **Repartitioning** | `ds.repartition(n)` | Controls parallelism | Match cluster size (1 block per core) |
| **Batch size tuning** | `batch_size=10000` | Vectorization efficiency | Larger for compute-bound ops |
| **Streaming execution** | Automatic | Memory efficiency | Always enabled for large datasets |
| **Prefetching** | `prefetch_blocks=N` | I/O overlap | Slow storage systems |

**Scaling Benchmark (100GB data processing):**

```
1 node (16 cores):  30 minutes
4 nodes (64 cores):  8 minutes  (3.75x speedup)
16 nodes (256 cores): 2 minutes  (15x speedup)
```

Sources: [05-data-processing/ray-data/SKILL.md:194-218](), [05-data-processing/ray-data/SKILL.md:294-305]()

---

## NeMo Curator: GPU-Accelerated Curation

### Curation Pipeline Architecture

NeMo Curator provides a modular pipeline for transforming raw web data into high-quality training datasets. The core abstraction is `DocumentDataset`, a wrapper around Dask DataFrames with GPU acceleration via RAPIDS cuDF.

**NeMo Curator Processing Stages**

```mermaid
graph TB
    subgraph "Data Ingestion"
        LoadParquet["DocumentDataset.read_parquet()"]
        RawData["Raw Web Scrape<br/>(Common Crawl, RedPajama)"]
    end
    
    subgraph "Stage 1: Quality Filtering"
        WordCountFilter["WordCountFilter<br/>(min_words, max_words)"]
        RepeatedLinesFilter["RepeatedLinesFilter<br/>(max_repeated_line_fraction)"]
        UrlRatioFilter["UrlRatioFilter<br/>(max_url_ratio)"]
        NonAlphaNumericFilter["NonAlphaNumericFilter"]
        LanguageIDFilter["LanguageIdentificationFilter<br/>(target_languages)"]
    end
    
    subgraph "Stage 2: Deduplication"
        ExactDup["ExactDuplicates<br/>(id_field, text_field)"]
        FuzzyDup["FuzzyDuplicates<br/>(num_hashes=260, num_buckets=20)"]
        SemanticDup["SemanticDuplicates<br/>(embedding_model, threshold=0.8)"]
    end
    
    subgraph "Stage 3: Safety & Privacy"
        PIIRedactor["PIIRedactor<br/>(supported_entities, anonymize_action)"]
        NSFWClassifier["NSFWClassifier<br/>(threshold=0.8)"]
    end
    
    subgraph "Stage 4: Classifier Filtering"
        QualityClassifier["QualityClassifier<br/>(model_path, batch_size, device)"]
    end
    
    subgraph "Output"
        WriteParquet["dataset.to_parquet()"]
        CuratedData["Curated Training Data"]
    end
    
    RawData --> LoadParquet
    LoadParquet --> WordCountFilter
    WordCountFilter --> RepeatedLinesFilter
    RepeatedLinesFilter --> UrlRatioFilter
    UrlRatioFilter --> NonAlphaNumericFilter
    NonAlphaNumericFilter --> LanguageIDFilter
    
    LanguageIDFilter --> ExactDup
    ExactDup --> FuzzyDup
    FuzzyDup --> SemanticDup
    
    SemanticDup --> PIIRedactor
    PIIRedactor --> NSFWClassifier
    
    NSFWClassifier --> QualityClassifier
    QualityClassifier --> WriteParquet
    WriteParquet --> CuratedData
```

Sources: [05-data-processing/nemo-curator/SKILL.md:74-170](), [05-data-processing/nemo-curator/SKILL.md:263-303]()

### Quality Filtering System

NeMo Curator provides 30+ heuristic filters for removing low-quality content. Each filter extends a base class and operates on document fields.

**Available Filter Classes:**

| Filter Class | Purpose | Typical Parameters |
|--------------|---------|-------------------|
| `WordCountFilter` | Length constraints | `min_words=50, max_words=100000` |
| `RepeatedLinesFilter` | Detect repetitive content | `max_repeated_line_fraction=0.3` |
| `UrlRatioFilter` | Limit URL density | `max_url_ratio=0.2` |
| `SymbolToWordRatioFilter` | Detect non-textual content | `max_symbol_to_word_ratio=0.3` |
| `LanguageIdentificationFilter` | Language filtering | `target_languages=["en"]` |
| `NonAlphaNumericFilter` | Character validity | Auto-configured |

**Filter Application Pattern:**

```python
from nemo_curator.filters import (
    WordCountFilter, RepeatedLinesFilter, UrlRatioFilter
)

# Sequential filtering
dataset = dataset.filter(WordCountFilter(min_words=50, max_words=100000))
dataset = dataset.filter(RepeatedLinesFilter(max_repeated_line_fraction=0.3))
dataset = dataset.filter(UrlRatioFilter(max_url_ratio=0.2))
```

Filters are applied sequentially, with each stage reducing dataset size. Order matters: apply cheap filters (word count) before expensive ones (language detection).

Sources: [05-data-processing/nemo-curator/SKILL.md:76-97]()

### Deduplication Methods

NeMo Curator implements three deduplication strategies with different performance/accuracy tradeoffs:

**Deduplication Strategy Comparison**

```mermaid
graph TB
    subgraph "Input Dataset"
        Docs["Document Collection<br/>(id, text fields)"]
    end
    
    subgraph "Exact Deduplication"
        ExactHash["SHA256 hash of text_field"]
        ExactCompare["Hash-based equality check"]
        ExactResult["Remove exact duplicates"]
    end
    
    subgraph "Fuzzy Deduplication (MinHash LSH)"
        MinHash["Generate num_hashes MinHash signatures<br/>(default: 260 hashes)"]
        LSH["Locality-Sensitive Hashing<br/>(num_buckets bands)"]
        Candidates["Find candidate pairs in same buckets"]
        JaccardCheck["Jaccard similarity threshold"]
        FuzzyResult["Remove near-duplicates"]
    end
    
    subgraph "Semantic Deduplication"
        Embedding["Generate embeddings<br/>(sentence-transformers model)"]
        CosineSim["Cosine similarity matrix"]
        ThresholdFilter["Filter by threshold=0.8"]
        SemanticResult["Remove semantically similar"]
    end
    
    Docs --> ExactHash
    ExactHash --> ExactCompare
    ExactCompare --> ExactResult
    
    Docs --> MinHash
    MinHash --> LSH
    LSH --> Candidates
    Candidates --> JaccardCheck
    JaccardCheck --> FuzzyResult
    
    Docs --> Embedding
    Embedding --> CosineSim
    CosineSim --> ThresholdFilter
    ThresholdFilter --> SemanticResult
```

**Performance Characteristics:**

| Method | Speed | Accuracy | GPU Speedup | Use Case |
|--------|-------|----------|-------------|----------|
| **ExactDuplicates** | Fastest | 100% precision | 16× | Remove exact copies |
| **FuzzyDuplicates** | Fast | 95%+ precision | 16× | Near-duplicate detection |
| **SemanticDuplicates** | Slowest | High recall | 5× | Paraphrase detection |

**Implementation Examples:**

Exact deduplication uses document ID and text field:
```python
from nemo_curator.modules import ExactDuplicates
deduped = ExactDuplicates(id_field="id", text_field="text")(dataset)
```

Fuzzy deduplication uses MinHash with configurable parameters:
```python
from nemo_curator.modules import FuzzyDuplicates
fuzzy_dedup = FuzzyDuplicates(
    id_field="id",
    text_field="text",
    num_hashes=260,      # More hashes = higher accuracy
    num_buckets=20,      # More buckets = fewer candidates
    hash_method="md5"
)
deduped = fuzzy_dedup(dataset)
```

Semantic deduplication requires embedding model selection:
```python
from nemo_curator.modules import SemanticDuplicates
semantic_dedup = SemanticDuplicates(
    id_field="id",
    text_field="text",
    embedding_model="sentence-transformers/all-MiniLM-L6-v2",
    threshold=0.8  # Cosine similarity threshold
)
deduped = semantic_dedup(dataset)
```

Sources: [05-data-processing/nemo-curator/SKILL.md:99-139]()

### GPU Acceleration Performance

NeMo Curator achieves significant speedups through GPU-accelerated operations via RAPIDS cuDF. The performance gains are most pronounced for deduplication and filtering operations.

**GPU vs CPU Performance Comparison:**

| Operation | Dataset Size | CPU Time (cores) | GPU Time (GPUs) | Speedup |
|-----------|-------------|------------------|-----------------|---------|
| Fuzzy dedup | 8TB (RedPajama v2) | 120h (256 cores) | 7.5h (8×A100) | **16×** |
| Exact dedup | 1TB | 8h (64 cores) | 0.5h (4×A100) | **16×** |
| Quality filtering | 100GB | 2h (32 cores) | 0.2h (2×A100) | **10×** |

**Cost Analysis (AWS):**

Processing 8TB RedPajama v2:
- **CPU approach** (c5.18xlarge × 10): $36/hr × 120h = **$4,320**
- **GPU approach** (p4d.24xlarge × 2): $65.54/hr × 7.5h = **$491.55**
- **Savings:** 89% reduction ($3,828 saved)

Multi-GPU scaling is handled via Dask-CUDA cluster:

```python
from nemo_curator import get_client
from dask_cuda import LocalCUDACluster

# Initialize 8-GPU cluster
cluster = LocalCUDACluster(n_workers=8)
client = get_client(cluster=cluster)

# Process with GPU acceleration
dataset = DocumentDataset.read_parquet("s3://large_dataset/*.parquet")
deduped = FuzzyDuplicates(...)(dataset)

# Cleanup
client.close()
cluster.close()
```

Sources: [05-data-processing/nemo-curator/SKILL.md:171-193](), [05-data-processing/nemo-curator/SKILL.md:306-323](), [05-data-processing/nemo-curator/SKILL.md:345-357]()

### PII Redaction and Safety Filtering

NeMo Curator provides privacy and safety modules for production-ready datasets.

**PII Redaction:**

The `PIIRedactor` class uses named entity recognition to identify and redact personally identifiable information:

```python
from nemo_curator.modules import Modify
from nemo_curator.modifiers import PIIRedactor

pii_redactor = PIIRedactor(
    supported_entities=["EMAIL_ADDRESS", "PHONE_NUMBER", "PERSON", "LOCATION"],
    anonymize_action="replace"  # or "redact" to remove entirely
)

redacted = Modify(pii_redactor)(dataset)
```

**NSFW Detection:**

The `NSFWClassifier` uses trained models to filter unsafe content:

```python
from nemo_curator.classifiers import NSFWClassifier

nsfw_filter = NSFWClassifier(threshold=0.8)
safe_dataset = dataset.filter(lambda doc: nsfw_filter(doc["text"]) < 0.8)
```

Sources: [05-data-processing/nemo-curator/SKILL.md:140-154]()

### Multi-Modal Curation Support

Beyond text, NeMo Curator supports image, video, and audio curation pipelines.

**Image Curation Pipeline:**

```mermaid
graph LR
    ImageData["Image Dataset"]
    AestheticFilter["AestheticFilter<br/>(threshold=5.0)"]
    NSFWFilter["NSFWFilter<br/>(threshold=0.9)"]
    CLIPEmbedder["CLIPEmbedder<br/>(model='openai/clip-vit-base-patch32')"]
    Output["Curated Images + Embeddings"]
    
    ImageData --> AestheticFilter
    AestheticFilter --> NSFWFilter
    NSFWFilter --> CLIPEmbedder
    CLIPEmbedder --> Output
```

**Video Curation Pipeline:**

```mermaid
graph LR
    VideoData["Video Dataset"]
    SceneDetector["SceneDetector<br/>(threshold=27.0)"]
    ClipExtractor["ClipExtractor<br/>(min_duration=2.0, max_duration=10.0)"]
    VideoEmbedder["InternVideo2Embedder"]
    Output["Video Clips + Embeddings"]
    
    VideoData --> SceneDetector
    SceneDetector --> ClipExtractor
    ClipExtractor --> VideoEmbedder
    VideoEmbedder --> Output
```

**Audio Curation Pipeline:**

```mermaid
graph LR
    AudioData["Audio Dataset"]
    ASR["ASRInference<br/>(model='nvidia/stt_en_fastconformer_hybrid_large_pc')"]
    WERFilter["WERFilter<br/>(max_wer=0.3)"]
    DurationFilter["DurationFilter<br/>(min_duration=1.0, max_duration=30.0)"]
    Output["High-Quality Audio + Transcriptions"]
    
    AudioData --> ASR
    ASR --> WERFilter
    WERFilter --> DurationFilter
    DurationFilter --> Output
```

Sources: [05-data-processing/nemo-curator/SKILL.md:195-261]()

---

## Tokenization Skills

Tokenization is a critical preprocessing step for text-based ML models, especially LLMs. The repository includes skills for training and using custom tokenizers with Hugging Face `tokenizers` library and SentencePiece.

### Tokenization Pipeline Overview

A tokenizer transforms raw text into numerical representations (token IDs) that models can process. This typically involves several sequential steps:

**Full Tokenization Pipeline**

```mermaid
graph TD
    RawText["Raw Text"]
    Normalization["Normalization<br/>(Lowercase, Unicode, Strip Accents)"]
    PreTokenization["Pre-tokenization<br/>(Split into words/subwords)"]
    Model["Model<br/>(BPE, WordPiece, Unigram)"]
    PostProcessing["Post-processing<br/>(Add special tokens: [CLS], [SEP])"]
    TokenIDs["Token IDs"]

    RawText --> Normalization
    Normalization --> PreTokenization
    PreTokenization --> Model
    Model --> PostProcessing
    PostProcessing --> TokenIDs
```

Decoding reverses this process, converting token IDs back to human-readable text.

Sources: [02-tokenization/huggingface-tokenizers/references/pipeline.md:7-20]()

### Hugging Face `tokenizers` Library

The `tokenizers` library provides fast, Rust-based implementations of common tokenization algorithms and pipeline components.

#### Normalizers

Normalizers clean and standardize input text before tokenization.

**Common Normalizers:**

| Normalizer | Description | Example |
|---|---|---|
| `Lowercase()` | Converts text to lowercase. | "Hello WORLD" → "hello world" |
| `NFC()`, `NFD()`, `NFKC()`, `NFKD()` | Unicode normalization forms. `NFKC()` is most aggressive. | "café" → "cafe" (with `StripAccents`) |
| `StripAccents()` | Removes diacritics. | "café" → "cafe" |
| `Replace(pattern, value)` | Replaces patterns (e.g., newlines). | "hello\nworld" → "hello world" |
| `BertNormalizer()` | Combines several BERT-specific normalizations. | Handles Chinese characters, strips accents, lowercases. |

**Combining Normalizers:**

Normalizers can be chained using `Sequence`:
```python
from tokenizers.normalizers import Sequence, NFD, Lowercase, StripAccents

tokenizer.normalizer = Sequence([
    NFD(),           # Unicode decomposition
    Lowercase(),     # Convert to lowercase
    StripAccents()   # Remove accents
])
```

Sources: [02-tokenization/huggingface-tokenizers/references/pipeline.md:31-138]()

#### Pre-tokenizers

Pre-tokenizers split the normalized text into initial "word-like" units.

**Common Pre-tokenizers:**

| Pre-tokenizer | Description | Example |
|---|---|---|
| `Whitespace()` | Splits on whitespace. | "Hello world!" → ["Hello", "world!"] |
| `Punctuation()` | Isolates punctuation. | "Hello, world!" → ["Hello", ",", "world", "!"] |
| `ByteLevel()` | Splits into bytes, handles all Unicode. Used by GPT-2. | "Hello 🌍" → byte-level tokens |
| `Metaspace()` | Replaces spaces with a special character (e.g., ' '). Used by SentencePiece. | "Hello world" → [" Hello", " world"] |
| `BertPreTokenizer()` | BERT-specific, handles whitespace, punctuation, and CJK characters. | "Hello, 世界!" → ["Hello", ",", "世", "界", "!"] |

**Combining Pre-tokenizers:**

```python
from tokenizers.pre_tokenizers import Sequence, Whitespace, Punctuation

tokenizer.pre_tokenizer = Sequence([
    Whitespace(),     # Split on whitespace first
    Punctuation()     # Then isolate punctuation
])
```

Sources: [02-tokenization/huggingface-tokenizers/references/pipeline.md:149-253]()

#### Tokenization Models (Algorithms)

The core of tokenization, these models build a vocabulary from subword units.

**BPE (Byte-Pair Encoding):**
- Iteratively merges the most frequent adjacent token pairs.
- Used by GPT-2, RoBERTa.
- `ByteLevel BPE` handles all Unicode characters by operating on bytes.

**WordPiece:**
- Similar to BPE but merges pairs based on a likelihood score (frequency of pair / product of individual frequencies).
- Prioritizes semantically related subwords.
- Used by BERT, DistilBERT.

**Unigram:**
- Starts with a large vocabulary of substrings and iteratively removes tokens that cause the least loss in language model likelihood.
- Probabilistic, allows for subword regularization.
- Used by T5, ALBERT, XLNet.

**Comparison of Algorithms:**

| Feature | BPE | WordPiece | Unigram |
|---|---|---|---|
| **Merge Strategy** | Most frequent pair | Highest likelihood score | Least loss in LM likelihood |
| **Determinism** | Deterministic | Deterministic | Probabilistic (can sample) |
| **Unknown Tokens** | Can produce unknown tokens | Replaces with `[UNK]` | Replaces with `<unk>` |
| **Common Models** | GPT-2, RoBERTa | BERT, DistilBERT | T5, ALBERT, XLNet |

Sources: [02-tokenization/huggingface-tokenizers/references/algorithms.md:7-270](), [02-tokenization/sentencepiece/references/algorithms.md:7-120]()

#### Training Custom Tokenizers

The `tokenizers` library allows training custom tokenizers from scratch.

**Training Workflow:**

1. **Choose Algorithm:** Select BPE, WordPiece, or Unigram based on model type.
2. **Prepare Data:** Provide text data as files, Python lists, or dataset iterators.
3. **Initialize Tokenizer:** Configure `Tokenizer` with chosen model, normalizer, and pre-tokenizer.
4. **Configure Trainer:** Set `vocab_size`, `min_frequency`, `special_tokens`, etc.
5. **Train:** Call `tokenizer.train()` or `tokenizer.train_from_iterator()`.
6. **Add Post-processing:** Define how special tokens like `[CLS]`, `[SEP]` are added.
7. **Save:** Save the tokenizer to JSON or convert to Hugging Face `transformers` format.

**Example (BPE Training):**

```python
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import ByteLevel
from tokenizers.decoders import ByteLevel as ByteLevelDecoder

tokenizer = Tokenizer(BPE())
tokenizer.pre_tokenizer = ByteLevel()
tokenizer.decoder = ByteLevelDecoder()

trainer = BpeTrainer(
    vocab_size=50000,
    min_frequency=2,
    special_tokens=["<|endoftext|>", "<|padding|>"]
)

corpus = ["This is a sample corpus.", "Another sentence for training."]
tokenizer.train_from_iterator(corpus, trainer=trainer)
tokenizer.save("my-bpe-tokenizer.json")
```

Sources: [02-tokenization/huggingface-tokenizers/references/training.md:7-160]()

### SentencePiece

SentencePiece is a language-independent subword tokenizer that treats input as a raw stream of characters, including whitespace. It is commonly used for multilingual models.

#### Training Workflow

1. **Prepare Corpus:** Plain text file, one sentence per line.
2. **Train Model:** Use `spm.SentencePieceTrainer.train()` with parameters like `input`, `model_prefix`, `vocab_size`, and `model_type` (`unigram` or `bpe`).
3. **Load and Use:** Load the trained model (`.model` file) with `spm.SentencePieceProcessor`.

**Example (Unigram Training):**

```python
import sentencepiece as spm

spm.SentencePieceTrainer.train(
    input='corpus.txt',
    model_prefix='m',
    vocab_size=8000,
    model_type='unigram',
    character_coverage=0.9995
)

sp = spm.SentencePieceProcessor(model_file='m.model')
pieces = sp.encode('Test sentence', out_type=str)
```

Sources: [02-tokenization/sentencepiece/references/training.md:7-43]()

#### Training Parameters

Key parameters for `SentencePieceTrainer.train()`:

| Parameter | Description |
|---|---|
| `input` | Input corpus file(s). |
| `model_prefix` | Prefix for output model files (`.model`, `.vocab`). |
| `vocab_size` | Target vocabulary size. |
| `model_type` | `unigram`, `bpe`, `char`, `word`. Unigram is generally recommended. |
| `character_coverage` | Fraction of characters to cover. 0.9995 for most languages, 1.0 for CJK. |
| `normalization_rule_name` | `nmt_nfkc` (recommended), `nfkc`, `identity`. |
| `control_symbols`, `user_defined_symbols` | For special tokens. |

Sources: [02-tokenization/sentencepiece/references/training.md:53-103]()

#### Subword Regularization

SentencePiece's Unigram model supports subword regularization, which involves sampling different tokenizations during training. This improves model robustness and generalization.

**Enabling Sampling:**

```python
sp = spm.SentencePieceProcessor(model_file='m.model')

# Sample different tokenizations
for _ in range(5):
    pieces = sp.encode('tokenization', out_type=str, enable_sampling=True, alpha=0.1)
    print(pieces)
```

The `alpha` parameter controls the regularization strength.

Sources: [02-tokenization/sentencepiece/references/algorithms.md:122-165]()

---

## Integration Patterns

### Ray Data + Ray Train Pipeline

Ray Data integrates seamlessly with Ray Train for end-to-end training workflows.

**Complete Training Pipeline:**

```mermaid
graph TB
    subgraph "Data Preparation"
        RawFiles["Raw Parquet Files<br/>(S3/GCS/local)"]
        ReadData["ds = ray.data.read_parquet()"]
        Preprocess["ds = ds.map_batches(tokenize)"]
        Repartition["ds = ds.repartition(num_workers)"]
    end
    
    subgraph "Training Configuration"
        CreateTrainer["trainer = TorchTrainer(<br/>  train_func,<br/>  datasets={'train': ds},<br/>  scaling_config=ScalingConfig(<br/>    num_workers=4, use_gpu=True<br/>  )<br/>)"]
    end
    
    subgraph "Distributed Training"
        Worker1["Worker 1<br/>GetShard → IterBatches → Train"]
        Worker2["Worker 2<br/>GetShard → IterBatches → Train"]
        Worker3["Worker 3<br/>GetShard → IterBatches → Train"]
        Worker4["Worker 4<br/>GetShard → IterBatches → Train"]
    end
    
    subgraph "Training Loop (per worker)"
        GetShard["train_ds = ray.train.get_dataset_shard('train')"]
        IterBatch["for batch in train_ds.iter_batches(batch_size=32)"]
        TrainStep["loss = model(batch)<br/>loss.backward()<br/>optimizer.step()"]
        Report["train.report({'loss': loss.item()})"]
    end
    
    RawFiles --> ReadData
    ReadData --> Preprocess
    Preprocess --> Repartition
    Repartition --> CreateTrainer
    
    CreateTrainer --> Worker1
    CreateTrainer --> Worker2
    CreateTrainer --> Worker3
    CreateTrainer --> Worker4
    
    Worker1 --> GetShard
    GetShard --> IterBatch
    IterBatch --> TrainStep
    TrainStep --> Report
```

**Key Integration Points:**

1. **Dataset Registration:** Pass Ray Data dataset to `TorchTrainer` via `datasets` parameter
2. **Automatic Sharding:** Ray Train splits dataset across workers automatically
3. **Shard Access:** Workers retrieve their shard with `ray.train.get_dataset_shard()`
4. **Streaming Consumption:** Use `iter_batches()` for memory-efficient iteration

Sources: [05-data-processing/ray-data/SKILL.md:59-85](), [08-distributed-training/ray-train/SKILL.md:22-70]()

### NeMo Curator → Ray Data → Training

For LLM training pipelines, combine NeMo Curator for curation with Ray Data for final preprocessing.

**Hybrid Pipeline Pattern:**

```python
# Stage 1: Curation with NeMo Curator (GPU-accelerated)
from nemo_curator.datasets import DocumentDataset
from nemo_curator.modules import ExactDuplicates, FuzzyDuplicates
from nemo_curator.filters import WordCountFilter

dataset = DocumentDataset.read_parquet("common_crawl/*.parquet")
dataset = dataset.filter(WordCountFilter(min_words=100))
dataset = ExactDuplicates()(dataset)
dataset = FuzzyDuplicates(num_hashes=260)(dataset)
dataset.to_parquet("curated/")

# Stage 2: Preprocessing with Ray Data
import ray
from ray.train import ScalingConfig
from ray.train.torch import TorchTrainer

# Assume tokenize_batch is a defined function that tokenizes a batch
def tokenize_batch(batch):
    # Example: using a pre-trained Hugging Face tokenizer
    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
    return tokenizer(batch["text"].tolist(), truncation=True, padding="max_length")

ds = ray.data.read_parquet("curated/*.parquet")
ds = ds.map_batches(tokenize_batch, batch_size=1000)
# Repartition based on the number of GPUs across nodes for optimal distribution
num_gpus_per_node = 8 # Example
num_nodes = 2 # Example
ds = ds.repartition(num_gpus_per_node * num_nodes)

# Stage 3: Training with Ray Train
def train_func(config):
    # Access dataset in training
    train_ds = ray.train.get_dataset_shard("train")
    # ... training logic ...

trainer = TorchTrainer(
    train_func,
    datasets={"train": ds},
    scaling_config=ScalingConfig(num_workers=num_gpus_per_node * num_nodes, use_gpu=True)
)
trainer.fit()
```

This pattern leverages:
- NeMo Curator's GPU-accelerated deduplication (16× faster)
- Ray Data's distributed preprocessing and framework integration
- Ray Train's multi-node orchestration

Sources: [05-data-processing/nemo-curator/SKILL.md:263-303](), [05-data-processing/ray-data/SKILL.md:59-85]()

---

## Performance Benchmarks

### Ray Data Scaling

**Batch Inference Performance (vLLM):**

Using Ray Data for distributed batch inference with language models:

```
Dataset: 1M documents, 256 tokens/doc average
Model: Llama-3.1-8B

1 GPU (A100):     1,000 docs/sec
4 GPUs (A100):    3,500 docs/sec (3.5× speedup)
8 GPUs (A100):    6,500 docs/sec (6.5× speedup)
16 GPUs (A100):  11,000 docs/sec (11× speedup)
```

Near-linear scaling up to 8 GPUs, then diminishing returns due to data loading bottlenecks.

Sources: [05-data-processing/ray-data/SKILL.md:294-305]()

### NeMo Curator Scaling

**Fuzzy Deduplication at Scale (8TB RedPajama v2):**

| Configuration | Time | Cost | Throughput |
|---------------|------|------|------------|
| 256 CPU cores (64 nodes) | 120h | $4,320 | 67 GB/h |
| 32 GPUs (8×4 A100) | 14h | $914 | 571 GB/h |
| 8 GPUs (2×4 A100) | 7.5h | $492 | 1,067 GB/h |

The 8-GPU configuration achieves optimal cost-performance ratio due to reduced network communication overhead.

**Near-Linear GPU Scaling:**

```
Fuzzy Deduplication (8TB):
2 GPUs:  30h  (267 GB/h)
4 GPUs:  15h  (533 GB/h, 2.0× speedup)
8 GPUs:  7.5h (1067 GB/h, 4.0× speedup)
16 GPUs: 4h   (2000 GB/h, 7.5× speedup)
```

Sources: [05-data-processing/nemo-curator/SKILL.md:325-343](), [05-data-processing/nemo-curator/SKILL.md:345-357]()

---

## Decision Framework

### When to Use Ray Data

**Optimal Use Cases:**
- Distributed ETL pipelines for structured data
- Batch inference across GPU clusters
- Multi-modal data loading (images, audio, video)
- Integration with Ray Train for training workflows
- Data preprocessing requiring custom transformations

**Key Strengths:**
- Seamless PyTorch/TensorFlow integration via `to_torch()` / `to_tf()`
- GPU-accelerated transforms with automatic device management
- Streaming execution for datasets larger than memory
- Direct integration with Ray Train's distributed training

**Limitations:**
- No built-in quality filtering heuristics
- No specialized deduplication algorithms
- Limited GPU acceleration for CPU-bound operations

Sources: [05-data-processing/ray-data/SKILL.md:15-34]()

### When to Use NeMo Curator

**Optimal Use Cases:**
- LLM training data preparation from web scrapes
- Large-scale deduplication (exact, fuzzy, semantic)
- Multi-modal dataset curation (text, image, video, audio)
- Quality filtering with 30+ heuristics
- PII redaction and NSFW content filtering

**Key Strengths:**
- 16× faster fuzzy deduplication on GPUs (MinHash + LSH)
- Production-ready quality filters tuned for Common Crawl
- Multi-modal support with specialized filters per modality
- 40% lower TCO vs CPU alternatives

**Limitations:**
- Primarily designed for curation, not general ETL
- Less flexibility for custom transformations vs Ray Data
- Requires GPU cluster for optimal performance

Sources: [05-data-processing/nemo-curator/SKILL.md:15-33](), [05-data-processing/nemo-curator/SKILL.md:345-357]()

### Combined Usage Pattern

For LLM training pipelines, the recommended approach combines both tools:

```python
# Phase 1: Curation (NeMo Curator on GPU cluster)
# - Quality filtering
# - Deduplication
# - PII redaction
# Output: Curated Parquet files

# Phase 2: Preprocessing (Ray Data)
# - Tokenization
# - Formatting for training
# - Integration with Ray Train
# Output: Training-ready datasets

# Phase 3: Training (Ray Train)
# - Distributed training
# - Dataset sharding
# - Checkpointing
```

This separation of concerns optimizes for:
- GPU utilization (NeMo Curator for compute-heavy deduplication)
- Flexibility (Ray Data for custom preprocessing logic)
- Integration (Ray Train for training orchestration)

Sources: [05-data-processing/ray-data/SKILL.md:1-326](), [05-data-processing/nemo-curator/SKILL.md:1-383]()

---

## Common Patterns

### Pattern 1: Batch Inference with Ray Data

```python
import ray

# Load model once per worker
class BatchInference:
    def __init__(self):
        self.model = load_model()
    
    def __call__(self, batch):
        predictions = self.model(batch["input"])
        return {"prediction": predictions}

# Run distributed inference
ds = ray.data.read_parquet("s3://data/")
predictions = ds.map_batches(
    BatchInference,
    batch_size=32,
    num_gpus=1,
    batch_format="pandas"
)
predictions.write_parquet("s3://output/")
```

Sources: [05-data-processing/ray-data/SKILL.md:219-244]()

### Pattern 2: Common Crawl Curation with NeMo Curator

```python
from nemo_curator import ScoreFilter
from nemo_curator.filters import *
from nemo_curator.modules import *
from nemo_curator.datasets import DocumentDataset

# Load Common Crawl data
dataset = DocumentDataset.read_parquet("common_crawl/*.parquet")

# Complete curation pipeline
pipeline = [
    # Quality filtering
    WordCountFilter(min_words=100, max_words=50000),
    RepeatedLinesFilter(max_repeated_line_fraction=0.2),
    SymbolToWordRatioFilter(max_symbol_to_word_ratio=0.3),
    UrlRatioFilter(max_url_ratio=0.3),
    
    # Language filtering
    LanguageIdentificationFilter(target_languages=["en"]),
    
    # Deduplication
    ExactDuplicates(id_field="id", text_field="text"),
    FuzzyDuplicates(id_field="id", text_field="text", num_hashes=260),
    
    # Privacy & safety
    PIIRedactor(),
    NSFWClassifier(threshold=0.8)
]

# Execute sequential pipeline
for stage in pipeline:
    dataset = stage(dataset)

# Save curated data
dataset.to_parquet("curated_common_crawl/")
```

Sources: [05-data-processing/nemo-curator/SKILL.md:263-303]()

### Pattern 3: Multi-GPU Distributed Processing

```python
from dask_cuda import LocalCUDACluster
from nemo_curator import get_client

# Initialize multi-GPU cluster
cluster = LocalCUDACluster(n_workers=8)
client = get_client(cluster=cluster)

# Process large dataset with GPU acceleration
dataset = DocumentDataset.read_parquet("s3://large_dataset/*.parquet")
deduped = FuzzyDuplicates(
    id_field="id",
    text_field="text",
    num_hashes=260,
    num_buckets=20
)(dataset)

# Cleanup
client.close()
cluster.close()
```

Sources: [05-data-processing/nemo-curator/SKILL.md:306-323]()

---

## Resources

### Ray Data
- **Documentation:** [https://docs.ray.io/en/latest/data/data.html](references/ray-data-docs.md)
- **GitHub:** https://github.com/ray-project/ray (36,000+ stars)
- **Version:** Ray 2.40.0+
- **Examples:** [https://docs.ray.io/en/latest/data/examples/overview.html](references/ray-data-examples.md)

### NeMo Curator
- **Documentation:** [https://docs.nvidia.com/nemo-framework/user-guide/latest/datacuration/](references/nemo-curator-docs.md)
- **GitHub:** https://github.com/NVIDIA/NeMo-Curator (500+ stars)
- **Version:** 0.4.0+
- **License:** Apache 2.0

### Tokenization
- **Hugging Face `tokenizers` Documentation:** [https://huggingface.co/docs/tokenizers/index](02-tokenization/huggingface-tokenizers/references/integration.md)
- **SentencePiece Documentation:** [https://github.com/google/sentencepiece](02-tokenization/sentencepiece/references/training.md)

Sources: [05-data-processing/ray-data/SKILL.md:318-324](), [05-data-processing/nemo-curator/SKILL.md:375-381]()

---

