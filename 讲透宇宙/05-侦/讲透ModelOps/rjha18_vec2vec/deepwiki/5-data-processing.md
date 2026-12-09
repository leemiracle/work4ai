<!-- source: DeepWiki mcp.deepwiki.com · repo rjha18/vec2vec · page 5 Data Processing · fetched 2026-11-28 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/streaming_utils.py](utils/streaming_utils.py)

</details>



The data processing system handles the loading, preprocessing, and preparation of text datasets for embedding translation training and evaluation. This system supports multiple dataset formats including HuggingFace datasets, BeIR retrieval benchmarks, and streaming data sources. The processing pipeline handles multi-encoder tokenization and embedding generation to prepare data for the GAN-based translation framework.

For information about specific data collation and multi-encoder batching strategies, see [Data Collation and Multi-Encoder Handling](#5.1). For guidance on creating custom datasets and preprocessing pipelines, see [Dataset Creation and Custom Data](#5.2).

## Dataset Loading System

The core dataset loading functionality is provided by the `load_streaming_embeddings()` function, which supports a variety of text datasets commonly used in embedding and retrieval research.

### Supported Datasets

| Dataset Category | Dataset Names | Purpose |
|-----------------|---------------|---------|
| **Retrieval Corpora** | `nq`, `nq-corpus` | Natural Questions corpus for retrieval evaluation |
| **Web Text** | `fineweb`, `fineweb-medium`, `fineweb-tiny` | Large-scale web text from FineWeb |
| **BeIR Benchmarks** | `arguana`, `fiqa`, `quora`, `trec-covid`, `fever`, `scifact`, `msmarco` | Information retrieval evaluation datasets |
| **Specialized** | `retrieval` | Combined supervised/unsupervised retrieval data |

```mermaid
graph TD
    LoadFunc["load_streaming_embeddings()"] --> DatasetSwitch{"Dataset Name"}
    
    DatasetSwitch -->|"nq"| NQ["HuggingFace: jxm/nq_corpus_dpr"]
    DatasetSwitch -->|"fineweb"| FineWeb["HuggingFace: HuggingFaceFW/fineweb"]
    DatasetSwitch -->|"fineweb-medium"| FineWebMed["HuggingFace: fineweb sample-350BT"]
    DatasetSwitch -->|"fineweb-tiny"| FineWebTiny["HuggingFace: fineweb sample-10BT"]
    
    DatasetSwitch -->|"BeIR datasets"| BeirLoad["BeIR corpus/queries loading"]
    BeirLoad --> ArgCorp["BeIR/arguana corpus"]
    BeirLoad --> FiqaCorp["BeIR/fiqa corpus"] 
    BeirLoad --> QuoraCorp["BeIR/quora corpus"]
    BeirLoad --> TrecCorp["BeIR/trec-covid corpus"]
    BeirLoad --> FeverCorp["BeIR/fever corpus"]
    BeirLoad --> ScifactCorp["BeIR/scifact corpus"]
    BeirLoad --> MsmarcoCorp["BeIR/msmarco corpus"]
    
    DatasetSwitch -->|"retrieval"| RetrievalData["_load_retrieval_dataset()"]
    RetrievalData --> SupData["jxm/nomic_embed_supervised"]
    RetrievalData --> UnsupData["jxm/nomic_embed_unsupervised"]
    RetrievalData --> PrepRetrieval["_prepare_retrieval_dataset()"]
    
    NQ --> TorchFormat["with_format('torch')"]
    FineWeb --> TorchFormat
    FineWebMed --> TorchFormat
    FineWebTiny --> TorchFormat
    BeirLoad --> TorchFormat
    PrepRetrieval --> TorchFormat
```

**Dataset Loading Architecture**

The system uses HuggingFace's `datasets` library with streaming support and parallel processing. Most datasets are loaded with `num_proc=8` for efficient parallel processing and `streaming=streaming` to support both streaming and disk-based loading modes.

**Sources:** [utils/streaming_utils.py:37-85]()

## Embedding Generation Pipeline

The embedding generation system processes raw text through encoder models to produce dense vector representations. This pipeline supports both traditional transformer encoders and sentence transformer models.

### Core Embedding Functions

The system provides two main approaches for embedding generation:

```mermaid
graph LR
    TextInput["Text Input"] --> EmbedType{"Embedding Type"}
    
    EmbedType -->|"Standard Transformers"| GetEmb["get_embeddings()"]
    GetEmb --> Tokenize["tokenizer(text, max_length, padding)"]
    Tokenize --> EncoderForward["encoder(**inputs)"]
    EncoderForward --> MeanPool["vec2text.model_utils.mean_pool()"]
    MeanPool --> EmbOut1["Embeddings Output"]
    
    EmbedType -->|"Sentence Transformers"| ForwardST["forward_embedding_sentence_transformers()"]
    ForwardST --> AutocastCtx["torch.autocast context"]
    AutocastCtx --> STForward["enc.forward(features)"]
    STForward --> Normalize["F.normalize(embeddings, p=2, dim=1)"]
    Normalize --> EmbOut2["Normalized Embeddings"]
    
    EmbOut1 --> TorchFloat32["Convert to torch.float32"]
    EmbOut2 --> TorchFloat32
```

**Embedding Generation Pipeline**

The `get_embeddings()` function handles standard transformer models with manual mean pooling, while `forward_embedding_sentence_transformers()` supports sentence transformer models with built-in pooling and normalization. Both functions support mixed precision training with `bf16` and `fp16` modes.

**Sources:** [utils/streaming_utils.py:88-133]()

## Multi-Encoder Processing

The system supports simultaneous processing with multiple encoders through the `process_batch()` function, which is essential for the translation framework that requires embeddings from different encoder models.

### Batch Processing Architecture

```mermaid
graph TD
    BatchInput["Batch Input"] --> ExtractEncoders["Extract encoder names from *_input_ids keys"]
    ExtractEncoders --> EncLoop["For each encoder"]
    
    EncLoop --> MoveDevice["encoders[emb].to(device)"]
    MoveDevice --> ExtractInputs["Extract encoder-specific inputs"]
    ExtractInputs --> CreateInputDict["Create input dict with stripped prefixes"]
    CreateInputDict --> ForwardST["forward_embedding_sentence_transformers()"]
    ForwardST --> StoreResult["ins[emb] = embeddings"]
    
    StoreResult --> MoreEncoders{"More encoders?"}
    MoreEncoders -->|"Yes"| EncLoop
    MoreEncoders -->|"No"| ReturnDict["Return encoder_name -> embeddings dict"]
```

**Multi-Encoder Batch Processing**

The function dynamically identifies encoders based on input key patterns (keys ending with `_input_ids`) and processes each encoder's inputs separately. Each encoder is moved to the specified device before processing, and results are collected in a dictionary mapping encoder names to their respective embeddings.

**Sources:** [utils/streaming_utils.py:135-146]()

## BeIR Dataset Integration

The system includes specialized handling for BeIR (Benchmarking Information Retrieval) datasets, which are standard benchmarks for evaluating retrieval systems.

### BeIR Data Loader Override

```mermaid
graph LR
    BeirLoad["load_beir_style_dataset()"] --> DatasetCheck{"Dataset contains 'nano'?"}
    
    DatasetCheck -->|"Yes"| NanoLoader["NanoBeirHFDataLoaderOverride"]
    DatasetCheck -->|"No"| StandardLoader["HFDataLoader"]
    
    NanoLoader --> NanoRepo["zeta-alpha-ai/{dataset}"]
    StandardLoader --> BeirRepo["BeIR/{dataset}"]
    
    NanoLoader --> LoadQrels["_load_qrels() override"]
    LoadQrels --> AddScores["Add score column with 1s"]
    AddScores --> CastFeatures["Cast to proper Features schema"]
    
    NanoRepo --> ReturnTriple["Return (corpus, queries, qrels)"]
    BeirRepo --> ReturnTriple
    CastFeatures --> ReturnTriple
```

**BeIR Integration Architecture**

The `NanoBeirHFDataLoaderOverride` class extends the standard BeIR data loader to handle nano-sized datasets with modified qrels loading. The override adds a default score of 1 for all query-document pairs and ensures proper feature typing for compatibility with the evaluation pipeline.

**Sources:** [utils/streaming_utils.py:148-179]()

## Data Flow Architecture

The complete data processing pipeline integrates with the broader vec2vec system through a unified interface that supports both training and evaluation workflows.

### System Integration

```mermaid
graph TB
    subgraph "Dataset Sources"
        HF["HuggingFace Datasets<br/>fineweb, nq, retrieval"]
        BeIR["BeIR Benchmarks<br/>arguana, fiqa, quora, etc."]
        Custom["Custom Datasets<br/>nano variants"]
    end
    
    subgraph "Loading Layer"
        StreamUtils["streaming_utils.py"]
        LoadStream["load_streaming_embeddings()"]
        LoadBeir["load_beir_style_dataset()"]
    end
    
    subgraph "Processing Layer"
        GetEmb["get_embeddings()"]
        ProcessBatch["process_batch()"]
        ForwardST["forward_embedding_sentence_transformers()"]
    end
    
    subgraph "Output Interface"
        TorchFormat["torch.format datasets"]
        EmbedDict["encoder -> embeddings mapping"]
        BeirTriple["(corpus, queries, qrels) tuples"]
    end
    
    HF --> LoadStream
    BeIR --> LoadBeir
    Custom --> LoadBeir
    
    LoadStream --> StreamUtils
    LoadBeir --> StreamUtils
    
    StreamUtils --> GetEmb
    StreamUtils --> ProcessBatch
    ProcessBatch --> ForwardST
    
    GetEmb --> TorchFormat
    ProcessBatch --> EmbedDict
    LoadBeir --> BeirTriple
    
    TorchFormat --> TrainingPipeline["Training Pipeline"]
    EmbedDict --> TrainingPipeline
    BeirTriple --> EvaluationPipeline["Evaluation Pipeline"]
```

**Complete Data Processing Flow**

The data processing system serves as the interface between external datasets and the vec2vec training/evaluation pipelines. It handles format conversion, multi-encoder processing, and provides consistent output formats regardless of the input data source.

**Sources:** [utils/streaming_utils.py:1-179]()

### Key Features

- **Streaming Support**: All dataset loading functions support streaming mode for memory-efficient processing of large datasets
- **Parallel Processing**: Uses `num_proc=8` for efficient parallel data loading
- **Mixed Precision**: Supports `bf16` and `fp16` mixed precision for memory optimization
- **Format Consistency**: All outputs use PyTorch tensors through `.with_format("torch")`
- **Multi-Encoder Ready**: Built-in support for processing multiple encoders simultaneously
- **BeIR Compatibility**: Full integration with BeIR evaluation benchmarks including custom nano variants

The data processing system forms the foundation for the embedding translation framework by providing clean, consistent interfaces to diverse text datasets and ensuring compatibility with the multi-encoder adversarial training approach used throughout the vec2vec system.

---

