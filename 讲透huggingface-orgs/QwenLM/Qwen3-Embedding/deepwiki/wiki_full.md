# Page: Overview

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

# Page: Qwen3 Models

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

# Page: Text Embedding Models

# Text Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the Qwen3 text embedding models, their architecture, processing pipeline, and implementation details. These models convert text into dense vector representations for tasks like retrieval, classification, and similarity computation. For information about text reranking models, see [Text Reranking Models](#2.2). For practical usage examples and API documentation, see [Model Usage and API Examples](#2.3).

## Model Architecture Overview

The Qwen3 embedding model family consists of three variants with different parameter counts and capabilities:

| Model | Parameters | Layers | Embedding Dimension | Sequence Length |
|-------|------------|--------|-------------------|----------------|
| `Qwen3-Embedding-0.6B` | 0.6B | 28 | 1024 | 32K |
| `Qwen3-Embedding-4B` | 4B | 36 | 2560 | 32K |
| `Qwen3-Embedding-8B` | 8B | 36 | 4096 | 32K |

### Model Architecture Diagram

```mermaid
graph TB
    subgraph "Qwen3-Embedding Models"
        A[Qwen3-Embedding-0.6B]
        B[Qwen3-Embedding-4B] 
        C[Qwen3-Embedding-8B]
    end
    
    subgraph "Architecture Details"
        A1["28 layers<br/>1024 dimensions"]
        B1["36 layers<br/>2560 dimensions"]
        C1["36 layers<br/>4096 dimensions"]
    end
    
    subgraph "Shared Capabilities"
        D1["32K sequence length"]
        D2["MRL Support"]
        D3["Instruction Aware"]
        D4["100+ languages"]
    end
    
    A --> A1
    B --> B1
    C --> C1
    
    A1 --> D1
    B1 --> D1 
    C1 --> D1
    
    A1 --> D2
    B1 --> D2
    C1 --> D2
    
    A1 --> D3
    B1 --> D3
    C1 --> D3
    
    A1 --> D4
    B1 --> D4
    C1 --> D4
```

Sources: [README.md:26-33]()

## Processing Pipeline

### Text-to-Embedding Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        A["Raw Text Input"]
        B["get_detailed_instruct()"]
        C["Instruction + Query"]
    end
    
    subgraph "Tokenization"
        D["AutoTokenizer.from_pretrained()"]
        E["tokenize()"]
        F["Add eod_id token"]
        G["Padding and batching"]
    end
    
    subgraph "Model Processing"
        H["AutoModel.from_pretrained()"]
        I["model(**batch_dict)"]
        J["outputs.last_hidden_state"]
    end
    
    subgraph "Embedding Generation"
        K["last_token_pool()"]
        L["F.normalize()"]
        M["Final Embeddings"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

Sources: [README.md:61-116]()

### Core Processing Functions

The embedding generation process relies on several key functions:

#### Tokenization Pipeline
The `tokenize()` function handles input preprocessing:
- Truncates input to `max_length - 2` tokens
- Appends `eod_id` token (`<|endoftext|>`)
- Applies padding for batch processing

#### Last Token Pooling
The `last_token_pool()` function extracts the final embedding:
- Handles both left and right padding scenarios
- Extracts the last meaningful token's representation
- Accounts for variable sequence lengths in batches

#### Instruction Formatting
The `get_detailed_instruct()` function creates task-specific prompts:
- Combines task description with query text
- Format: `"Instruct: {task_description}\nQuery:{query}"`

Sources: [README.md:61-82](), [README.md:75-81](), [README.md:72-73]()

## Key Features

### Matryoshka Representation Learning (MRL)

All Qwen3 embedding models support MRL, allowing flexible embedding dimensions:

```mermaid
graph TB
    subgraph "Full Dimension Embeddings"
        A["Qwen3-Embedding-0.6B<br/>1024 dimensions"]
        B["Qwen3-Embedding-4B<br/>2560 dimensions"] 
        C["Qwen3-Embedding-8B<br/>4096 dimensions"]
    end
    
    subgraph "MRL Truncation"
        D["Truncate to smaller dimensions"]
        E["Maintain representation quality"]
        F["Reduce storage/computation"]
    end
    
    subgraph "Use Cases"
        G["Memory-constrained environments"]
        H["Fast similarity computation"]
        I["Hierarchical clustering"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    
    E --> G
    F --> H
    E --> I
```

Sources: [README.md:36]()

### Instruction Awareness

The models support task-specific instructions to improve performance:

| Instruction Type | Use Case | Performance Gain |
|-----------------|----------|------------------|
| Task Description | Query understanding | 1-5% improvement |
| Language Specification | Multilingual scenarios | Recommended |
| Domain Context | Specialized retrieval | Variable |

**Important**: Instructions should be written in English for optimal performance, as most training instructions were in English.

Sources: [README.md:38](), [README.md:83-89]()

## Implementation Details

### Model Loading and Configuration

```python
# Basic model loading
tokenizer = AutoTokenizer.from_pretrained('Qwen/Qwen3-Embedding-8B', padding_side='left')
model = AutoModel.from_pretrained('Qwen/Qwen3-Embedding-8B')

# Optimized configuration
model = AutoModel.from_pretrained(
    'Qwen/Qwen3-Embedding-8B', 
    attn_implementation="flash_attention_2", 
    torch_dtype=torch.float16
).cuda()
```

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `eod_id` | `tokenizer.convert_tokens_to_ids("<\|endoftext\|>")` | End-of-document marker |
| `max_length` | 8192 | Maximum sequence length for processing |
| `padding_side` | 'left' | Tokenizer padding configuration |

### Embedding Normalization

Final embeddings are L2-normalized for optimal similarity computation:
```python
embeddings = F.normalize(embeddings, p=2, dim=1)
scores = (embeddings[:2] @ embeddings[2:].T)
```

Sources: [README.md:97-115](), [README.md:103-104](), [README.md:112-114]()

### Performance Optimizations

The models support several optimization techniques:

```mermaid
graph LR
    subgraph "Memory Optimizations"
        A["flash_attention_2"]
        B["torch.float16"]
        C["GPU acceleration"]
    end
    
    subgraph "Processing Optimizations"
        D["Batch processing"]
        E["Left padding strategy"]
        F["Efficient tokenization"]
    end
    
    subgraph "Benefits"
        G["Reduced memory usage"]
        H["Faster inference"]
        I["Better throughput"]
    end
    
    A --> G
    B --> G
    C --> H
    
    D --> I
    E --> H
    F --> H
    
    G --> I
    H --> I
```

Sources: [README.md:100-101]()

---

# Page: Text Reranking Models

# Text Reranking Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the Qwen3 text reranking models, which are designed to score the relevance between query-document pairs in retrieval scenarios. The reranking models complement the embedding models by providing fine-grained relevance scoring for candidate documents retrieved through dense retrieval. For information about the embedding models used for initial retrieval, see [Text Embedding Models](#2.1). For practical usage examples combining both systems, see [Model Usage and API Examples](#2.3).

The Qwen3 reranking models operate as binary classifiers that output relevance scores between 0 and 1, indicating how well a document matches a given query and instruction context.

## Model Architecture Overview

The Qwen3 reranker family consists of three model sizes built on causal language model architectures:

| Model | Parameters | Layers | Sequence Length | Architecture |
|-------|------------|---------|-----------------|--------------|
| `Qwen3-Reranker-0.6B` | 0.6B | 28 | 32K | Decoder-only transformer |
| `Qwen3-Reranker-4B` | 4B | 36 | 32K | Decoder-only transformer |
| `Qwen3-Reranker-8B` | 8B | 36 | 32K | Decoder-only transformer |

### Reranking Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        A["format_instruction()"] --> B["Input Formatting"]
        B --> C["Tokenization"]
        C --> D["process_inputs()"]
    end
    
    subgraph "Model Inference"
        D --> E["AutoModelForCausalLM"]
        E --> F["Forward Pass"]
        F --> G["Final Layer Logits"]
    end
    
    subgraph "Score Computation"
        G --> H["compute_logits()"]
        H --> I["Extract yes/no tokens"]
        I --> J["Log Softmax"]
        J --> K["Relevance Score"]
    end
    
    subgraph "Token Processing"
        L["token_true_id"] --> I
        M["token_false_id"] --> I
    end
    
    L -.-> N["tokenizer.convert_tokens_to_ids('yes')"]
    M -.-> O["tokenizer.convert_tokens_to_ids('no')"]
```

Sources: [README.md:122-188]()

## Input Format and Instruction Framework

### Chat Template Structure

The reranking models use a structured chat template format that incorporates system instructions, user queries, and candidate documents:

```mermaid
graph LR
    subgraph "Input Components"
        A["System Message"] --> D["Chat Template"]
        B["User Content"] --> D
        C["Generation Prompt"] --> D
    end
    
    subgraph "User Content Structure"
        E["<Instruct>: task_description"] --> B
        F["<Query>: user_query"] --> B
        G["<Document>: candidate_doc"] --> B
    end
    
    subgraph "Processing Chain"
        D --> H["tokenizer.apply_chat_template()"]
        H --> I["Token Sequence"]
        I --> J["prefix_tokens + content + suffix_tokens"]
    end
    
    subgraph "Special Tokens"
        K["prefix_tokens"] --> J
        L["suffix_tokens"] --> J
    end
```

The system message instructs the model to judge document relevance with binary "yes" or "no" responses, while the user content follows the `<Instruct>`, `<Query>`, `<Document>` structure.

Sources: [README.md:127-131](), [README.md:165-168]()

## Transformers Usage Implementation

### Core Processing Functions

The transformers implementation relies on several key functions for input processing and score computation:

```mermaid
graph TB
    subgraph "Input Preparation"
        A["format_instruction()"] --> B["Structured Input"]
        B --> C["process_inputs()"]
        C --> D["Tokenized Batch"]
    end
    
    subgraph "Tokenization Details"
        E["tokenizer()"] --> F["Truncation: longest_first"]
        F --> G["prefix_tokens + content + suffix_tokens"]
        G --> H["Padding: left-aligned"]
    end
    
    subgraph "Model Inference"
        D --> I["AutoModelForCausalLM.forward()"]
        I --> J["outputs.logits[:, -1, :]"]
        J --> K["Extract token logits"]
    end
    
    subgraph "Score Calculation"
        K --> L["batch_scores[:, token_true_id]"]
        K --> M["batch_scores[:, token_false_id]"]
        L --> N["torch.stack([false_vector, true_vector])"]
        M --> N
        N --> O["torch.nn.functional.log_softmax()"]
        O --> P["Final Relevance Score"]
    end
    
    C --> E
```

The `process_inputs()` function handles tokenization with specific parameters including `truncation='longest_first'` and dynamic sequence length management based on prefix and suffix token lengths.

Sources: [README.md:133-143](), [README.md:145-153]()

## vLLM Usage Implementation

### vLLM Processing Pipeline

The vLLM implementation provides optimized inference for production scenarios:

```mermaid
graph TB
    subgraph "Input Processing"
        A["format_instruction()"] --> B["Chat Messages"]
        B --> C["tokenizer.apply_chat_template()"]
        C --> D["Token Sequences"]
    end
    
    subgraph "vLLM Configuration"
        E["LLM()"] --> F["Model Loading"]
        F --> G["SamplingParams"]
        G --> H["Inference Configuration"]
    end
    
    subgraph "Message Processing"
        D --> I["TokensPrompt"]
        I --> J["model.generate()"]
        J --> K["Output Generation"]
    end
    
    subgraph "Score Extraction"
        K --> L["outputs[i].outputs[0].logprobs[-1]"]
        L --> M["Extract true_token/false_token logits"]
        M --> N["math.exp() normalization"]
        N --> O["score = true_score / (true_score + false_score)"]
    end
    
    subgraph "Sampling Parameters"
        P["temperature=0"] --> G
        Q["max_tokens=1"] --> G
        R["allowed_token_ids=[true_token, false_token]"] --> G
        S["logprobs=20"] --> G
    end
```

The vLLM implementation uses `TokensPrompt` objects and constrains generation to only "yes" and "no" tokens through the `allowed_token_ids` parameter.

Sources: [README.md:216-243](), [README.md:255-259]()

## Token Management and Special Formatting

### Token ID Extraction

Both implementations rely on extracting specific token IDs for binary classification:

| Component | Transformers Implementation | vLLM Implementation |
|-----------|----------------------------|-------------------|
| True Token | `tokenizer.convert_tokens_to_ids("yes")` | `tokenizer("yes", add_special_tokens=False).input_ids[0]` |
| False Token | `tokenizer.convert_tokens_to_ids("no")` | `tokenizer("no", add_special_tokens=False).input_ids[0]` |
| Prefix Format | Manual string construction | Chat template application |
| Suffix Format | Manual token encoding | Manual token encoding |

### Prefix and Suffix Templates

The models use specific formatting templates that frame the classification task:

- **Prefix**: `<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>\n<|im_start|>user\n`
- **Suffix**: `<|im_end|>\n<|im_start|>assistant\n\n\n`

These templates enable the model to operate in a structured reasoning framework where it considers the query-document relationship before producing a binary response.

Sources: [README.md:161-162](), [README.md:165-168](), [README.md:250-252](), [README.md:253-254]()

## Performance Characteristics and Deployment

### Model Size and Computational Requirements

The reranking models are designed for different deployment scenarios:

- **Qwen3-Reranker-0.6B**: Optimized for edge deployment and real-time inference
- **Qwen3-Reranker-4B**: Balanced performance for production workloads  
- **Qwen3-Reranker-8B**: Maximum accuracy for quality-critical applications

### Memory and Acceleration Optimizations

Both implementations support performance optimizations:

```mermaid
graph LR
    subgraph "Optimization Options"
        A["flash_attention_2"] --> B["Memory Efficiency"]
        C["torch.float16"] --> D["Reduced Precision"]
        E["CUDA Device"] --> F["GPU Acceleration"]
    end
    
    subgraph "vLLM Specific"
        G["tensor_parallel_size"] --> H["Multi-GPU Scaling"]
        I["enable_prefix_caching"] --> J["Inference Speed"]
        K["gpu_memory_utilization=0.8"] --> L["Memory Management"]
    end
    
    subgraph "Production Benefits"
        B --> M["Lower Memory Usage"]
        D --> N["Faster Inference"]
        F --> O["Hardware Acceleration"]
        H --> P["Horizontal Scaling"]
        J --> Q["Cache Optimization"]
    end
```

Sources: [README.md:158-159](), [README.md:247]()

---

# Page: Model Usage and API Examples

# Model Usage and API Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides practical implementation examples and API usage patterns for the Qwen3 embedding and reranking models. It covers instruction formatting, tokenization pipelines, embedding generation, similarity computation, and reranking score calculation using both Transformers and vLLM frameworks.

For architectural details of the models themselves, see [Text Embedding Models](#2.1) and [Text Reranking Models](#2.2). For evaluation methodology and benchmarks, see [Evaluation Framework](#3).

## Embedding Model Processing Pipeline

The Qwen3 embedding models follow a specific processing pipeline that includes instruction formatting, tokenization, and embedding extraction.

### Core Processing Functions

```mermaid
graph TB
    subgraph "Input Processing"
        A["get_detailed_instruct()"] --> B["tokenize()"]
        B --> C["AutoTokenizer"]
    end
    
    subgraph "Model Inference"
        C --> D["AutoModel.forward()"]
        D --> E["last_token_pool()"]
    end
    
    subgraph "Output Processing"
        E --> F["F.normalize()"]
        F --> G["Similarity Computation"]
    end
    
    subgraph "Key Variables"
        H["eod_id"] --> B
        I["max_length"] --> B
        J["attention_mask"] --> E
    end
    
    H -.-> C
    I -.-> C
    D --> J
```

**Sources:** [README.md:72-116]()

The embedding pipeline centers around three core functions defined in the codebase:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `get_detailed_instruct()` | Format task instructions | `task_description`, `query` | Formatted instruction string |
| `tokenize()` | Process text with special tokens | `input_texts`, `eod_id`, `max_length` | Tokenized batch dictionary |
| `last_token_pool()` | Extract embeddings from model output | `last_hidden_states`, `attention_mask` | Pooled embeddings |

### Instruction Formatting Pattern

The `get_detailed_instruct()` function implements a specific instruction template:

```
Instruct: {task_description}
Query: {query}
```

This pattern is crucial for optimal model performance, as the models are instruction-aware and benefit from task-specific guidance.

**Sources:** [README.md:72-73](), [README.md:83-89]()

### Tokenization with Special Tokens

The `tokenize()` function handles special token insertion and padding:

```mermaid
graph LR
    A["input_texts"] --> B["tokenizer()"]
    B --> C["append eod_id"]
    C --> D["append attention=1"] 
    D --> E["tokenizer.pad()"]
    E --> F["batch_dict"]
    
    G["eod_id"] --> C
    H["max_length-2"] --> B
```

**Sources:** [README.md:75-81](), [README.md:103-104]()

Key aspects of the tokenization process:
- Uses `padding_side='left'` for proper sequence alignment
- Appends `<|endoftext|>` token (`eod_id`) to each sequence
- Reserves 2 tokens in `max_length` for special token handling
- Updates attention masks accordingly

## Reranker Model Usage Patterns

Reranker models use a different processing approach focused on binary classification between query-document pairs.

### Transformers Implementation

```mermaid
graph TB
    subgraph "Input Formatting"
        A["format_instruction()"] --> B["process_inputs()"]
    end
    
    subgraph "Model Components"
        B --> C["AutoModelForCausalLM"]
        D["token_true_id"] --> E["compute_logits()"]
        F["token_false_id"] --> E
    end
    
    subgraph "Processing Pipeline"
        C --> E
        E --> G["log_softmax()"]
        G --> H["exp()"]
        H --> I["scores"]
    end
    
    subgraph "Template Variables"
        J["prefix_tokens"] --> B
        K["suffix_tokens"] --> B
    end
```

**Sources:** [README.md:127-188]()

The reranker uses a structured template with system and user roles:

| Component | Content | Purpose |
|-----------|---------|---------|
| System Message | Judge document relevance | Set task context |
| User Content | `<Instruct>`, `<Query>`, `<Document>` | Provide input data |
| Assistant Prefix | `<think>` reasoning section | Enable chain-of-thought |

### vLLM Implementation

The vLLM implementation provides optimized inference for larger-scale deployments:

```mermaid
graph TB
    subgraph "vLLM Processing"
        A["format_instruction()"] --> B["apply_chat_template()"]
        B --> C["TokensPrompt"]
        C --> D["LLM.generate()"]
    end
    
    subgraph "Configuration"
        E["SamplingParams"] --> D
        F["tensor_parallel_size"] --> G["LLM()"]
        H["max_model_len"] --> G
    end
    
    subgraph "Output Processing"
        D --> I["outputs.logprobs"]
        I --> J["compute_logits()"]
        J --> K["true_score/(true_score + false_score)"]
    end
    
    G --> D
```

**Sources:** [README.md:190-277]()

Key vLLM configuration parameters:
- `tensor_parallel_size`: GPU parallelization
- `max_model_len`: Maximum sequence length
- `enable_prefix_caching`: Optimization for repeated prefixes
- `allowed_token_ids`: Restrict to "yes"/"no" tokens

## Token Processing and Score Computation

### Binary Classification Tokens

Both Transformers and vLLM implementations rely on specific token IDs for binary decisions:

```mermaid
graph LR
    A["tokenizer"] --> B["convert_tokens_to_ids('yes')"]
    A --> C["convert_tokens_to_ids('no')"]
    B --> D["token_true_id"]
    C --> E["token_false_id"]
    
    F["model.logits"] --> G["logits[:, -1, :]"]
    G --> H["true_vector = logits[:, token_true_id]"]
    G --> I["false_vector = logits[:, token_false_id]"]
    
    H --> J["log_softmax([false_vector, true_vector])"]
    I --> J
    J --> K["exp(log_probs[:, 1])"]
```

**Sources:** [README.md:161-162](), [README.md:253-254]()

### Similarity Computation for Embeddings

Embedding similarity uses cosine similarity through normalized dot products:

```mermaid
graph LR
    A["embeddings"] --> B["F.normalize(p=2, dim=1)"]
    B --> C["normalized_embeddings"]
    C --> D["query_embeddings"]
    C --> E["doc_embeddings"]
    D --> F["scores = query @ doc.T"]
    E --> F
```

**Sources:** [README.md:112-115]()

## Model Loading and Device Configuration

### Flash Attention Optimization

Both model types support Flash Attention 2 for improved performance:

```python
# Embedding models
model = AutoModel.from_pretrained(
    'Qwen/Qwen3-Embedding-8B', 
    attn_implementation="flash_attention_2", 
    torch_dtype=torch.float16
).cuda()

# Reranker models  
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen3-Reranker-0.6B", 
    torch_dtype=torch.float16, 
    attn_implementation="flash_attention_2"
).cuda().eval()
```

**Sources:** [README.md:101](), [README.md:159]()

### Multi-GPU Configuration

vLLM automatically detects and utilizes available GPUs:

```python
number_of_gpu = torch.cuda.device_count()
model = LLM(
    model='Qwen/Qwen3-Reranking-0.6B', 
    tensor_parallel_size=number_of_gpu,
    gpu_memory_utilization=0.8
)
```

**Sources:** [README.md:245-247]()

## Task-Specific Instruction Guidelines

The models are instruction-aware and benefit from task-specific instructions. Performance typically improves by 1-5% when using appropriate instructions compared to no instructions.

### Best Practices

- Write instructions in English for optimal performance
- Customize instructions for specific tasks, languages, and scenarios
- Apply instructions only to queries, not to retrieval documents
- Use the `get_detailed_instruct()` pattern for consistent formatting

**Sources:** [README.md:38](), [README.md:280]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/README.md](evaluation/README.md)

</details>



This document covers the comprehensive evaluation infrastructure for the Qwen3-Embedding repository, including MTEB benchmark integration, evaluation scripts, performance measurement workflows, and results organization. The evaluation framework provides standardized benchmarking capabilities for both embedding and reranking models across multiple languages and tasks.

For information about the models being evaluated, see [Qwen3 Models](#2). For details about the underlying data infrastructure supporting evaluations, see [Data Infrastructure](#4).

## Overview

The evaluation framework is built around the Massive Text Embedding Benchmark (MTEB) and provides automated evaluation pipelines for measuring model performance across diverse text embedding and reranking tasks. The framework supports multilingual evaluation scenarios and handles dependencies between embedding and reranking model assessments.

### Framework Components

```mermaid
graph TB
    subgraph "Evaluation Infrastructure"
        A[run_mteb.sh]
        B[run_mteb_reranking.sh] 
        C[summary.py]
    end
    
    subgraph "MTEB Integration"
        D["MTEB Framework"]
        E["BelebeleRetrieval"]
        F["Task Categories"]
    end
    
    subgraph "Benchmark Categories"
        G["MTEB(eng, v2)"]
        H["MTEB(cmn, v1)"]
        I["MTEB(Code, v1)"]
        J["MTEB(Multilingual, v2)"]
    end
    
    subgraph "Model Evaluation"
        K["Qwen3-Embedding Models"]
        L["Qwen3-Reranker Models"]
    end
    
    subgraph "Results Organization"
        M["results/${model_name}/"]
        N["JSON Task Results"]
        O["Performance Metrics"]
    end
    
    A --> D
    A --> K
    B --> L
    B --> M
    C --> M
    C --> O
    D --> E
    D --> F
    E --> G
    E --> H
    E --> I
    E --> J
    G --> N
    H --> N
    I --> N
    J --> N
    K --> M
    L --> M
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
    style C fill:#f3e5f5
    style D fill:#e8f5e8
```

Sources: [README.md:284-350](), [evaluation/README.md:1-30]()

## Evaluation Workflow

The evaluation system implements a two-stage workflow where embedding model evaluation must precede reranking evaluation, as reranking models require retrieval candidates generated by embedding models.

### Workflow Dependencies and Execution

```mermaid
graph LR
    subgraph "Stage 1: Embedding Evaluation"
        A["run_mteb.sh"]
        B["${model_path}"]
        C["${model_name}"]
        D["${benchmark_name}"]
    end
    
    subgraph "Intermediate Results"
        E["results/${model_name}/${model_name}/no_revision_available"]
        F["Task JSON Files"]
        G["Retrieval Candidates"]
    end
    
    subgraph "Stage 2: Reranking Evaluation"
        H["run_mteb_reranking.sh"]
        I["${retrieval_path}"]
        J["Reranker Model"]
    end
    
    subgraph "Results Aggregation"
        K["summary.py"]
        L["Performance Summary"]
        M["Benchmark Metrics"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
    G --> I
    H --> I
    H --> J
    J --> E
    K --> E
    K --> L
    K --> M
    
    style A fill:#4caf50
    style H fill:#ff9800
    style K fill:#2196f3
```

Sources: [evaluation/README.md:3-30]()

### Script Parameters and Usage

The evaluation scripts require specific parameters for proper execution:

**Embedding Model Evaluation** via `run_mteb.sh`:
- `model_path`: Path or Hugging Face model identifier (e.g., "Qwen/Qwen3-Embedding-0.6B")
- `model_name`: Identifier for result directory naming
- `benchmark_name`: Target benchmark from supported categories

**Reranking Model Evaluation** via `run_mteb_reranking.sh`:
- `model_path`: Path to reranking model (e.g., "Qwen/Qwen3-Reranker-0.6B")
- `model_name`: Model identifier for results
- `retrieval_path`: Path to embedding model results (typically `results/${embedding_model_name}`)
- `benchmark`: Target benchmark category

Sources: [evaluation/README.md:5-24]()

## Benchmark Categories and Task Coverage

The framework supports four primary benchmark categories, each targeting specific evaluation scenarios and language coverage:

| Benchmark Category | Language Focus | Task Coverage | Description |
|-------------------|----------------|---------------|-------------|
| `MTEB(eng, v2)` | English | 7 task types | Comprehensive English text embedding evaluation |
| `MTEB(cmn, v1)` | Chinese | 6 task types | Chinese-specific embedding benchmarks |
| `MTEB(Code, v1)` | Programming | Code retrieval | Code understanding and retrieval tasks |
| `MTEB(Multilingual, v2)` | 100+ languages | 9 task types | Cross-lingual and multilingual scenarios |

### Task Type Distribution

```mermaid
graph TD
    subgraph "MTEB Task Categories"
        A["Classification"]
        B["Clustering"] 
        C["Pair Classification"]
        D["Reranking"]
        E["Retrieval"]
        F["STS (Semantic Similarity)"]
        G["Summarization"]
        H["BitextMining"]
        I["Instruction Retrieval"]
    end
    
    subgraph "Performance Metrics"
        J["Mean Task Score"]
        K["Mean Type Score"]
        L["Individual Task Scores"]
    end
    
    subgraph "Language-Specific Evaluation"
        M["Monolingual Tasks"]
        N["Cross-lingual Tasks"]
        O["Code Tasks"]
    end
    
    A --> J
    B --> J
    C --> J
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K
    K --> L
    
    M --> A
    M --> E
    N --> H
    N --> E
    O --> E
    
    style J fill:#4caf50
    style K fill:#2196f3
```

Sources: [README.md:290-344]()

## Results Organization and Storage

The evaluation framework generates structured results in a hierarchical directory organization:

### Directory Structure

```mermaid
graph TB
    subgraph "Results Hierarchy"
        A["results/"]
        B["${model_name}/"]
        C["${model_name}/no_revision_available/"]
        D["no_model_name_available/no_revision_available/"]
    end
    
    subgraph "Result File Types"
        E["Individual Task JSON"]
        F["Performance Metrics"]
        G["Summary Statistics"]
    end
    
    subgraph "Summary Generation"
        H["summary.py"]
        I["results/${embedding_model_name}/${embedding_model_name}/no_version_available"]
        J["results/${reranking_model_name}/no_model_name/no_version_available"]
        K["benchmark_name parameter"]
    end
    
    A --> B
    B --> C
    C --> E
    D --> E
    E --> F
    F --> G
    
    H --> I
    H --> J
    H --> K
    I --> G
    J --> G
    K --> G
    
    style A fill:#e1f5fe
    style H fill:#f3e5f5
```

Sources: [evaluation/README.md:12-29]()

### Performance Results Integration

The evaluation framework produces comprehensive performance metrics that are integrated into the main repository documentation. Key performance indicators include:

**MTEB Multilingual Results**: The Qwen3-Embedding-8B model achieves a mean score of 70.58 across multilingual tasks, ranking first on the MTEB multilingual leaderboard as of the evaluation date.

**Task-Specific Performance**: Models demonstrate strong performance across task categories:
- **Bitext Mining**: 80.89 (Qwen3-Embedding-8B)
- **Classification**: 74.00 (Qwen3-Embedding-8B) 
- **Clustering**: 57.65 (Qwen3-Embedding-8B)
- **Retrieval**: 70.88 (Qwen3-Embedding-8B)

**Reranking Performance**: The reranking models show complementary performance with scores ranging from 65.80 (0.6B model) to 69.76 (4B model) on MTEB-R benchmarks.

Sources: [README.md:290-349]()

## Integration with Model Systems

The evaluation framework interfaces directly with the Qwen3 model architecture through standardized APIs and supports both embedding and reranking model variants across different parameter scales (0.6B, 4B, 8B).

### Model Integration Points

```mermaid
graph LR
    subgraph "Model Variants"
        A["Qwen3-Embedding-0.6B"]
        B["Qwen3-Embedding-4B"] 
        C["Qwen3-Embedding-8B"]
        D["Qwen3-Reranker-0.6B"]
        E["Qwen3-Reranker-4B"]
        F["Qwen3-Reranker-8B"]
    end
    
    subgraph "Evaluation Scripts"
        G["run_mteb.sh"]
        H["run_mteb_reranking.sh"]
    end
    
    subgraph "MTEB Framework"
        I["MTEB Tasks"]
        J["BelebeleRetrieval"]
        K["Performance Measurement"]
    end
    
    subgraph "Results Output"
        L["Task-specific JSON"]
        M["Aggregated Metrics"]
        N["Leaderboard Scores"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> H
    E --> H
    F --> H
    
    G --> I
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    
    style G fill:#4caf50
    style H fill:#ff9800
    style I fill:#2196f3
```

Sources: [README.md:24-38](), [evaluation/README.md:1-30]()

The evaluation framework provides essential benchmarking capabilities that validate the performance claims made in the repository documentation and enable comparative analysis against other state-of-the-art embedding and reranking models in the field.

---

# Page: MTEB Integration and Benchmarks

# MTEB Integration and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/README.md](evaluation/README.md)

</details>



This document covers the integration of Qwen3 Embedding and Reranking models with the MTEB (Multilingual Text Embedding Benchmark) evaluation framework, including comprehensive benchmark results across multiple languages and tasks. It details the evaluation infrastructure, supported benchmark categories, and performance achievements of the Qwen3 model series.

For information about running specific evaluations, see [Running Evaluations](#3.2). For details about the evaluation scripts and workflow, see [Evaluation Scripts and Workflow](#3.3).

## MTEB Framework Architecture

The Qwen3 models integrate with MTEB through a comprehensive evaluation pipeline that supports multiple benchmark categories and languages. The framework enables systematic evaluation of both embedding and reranking capabilities across diverse tasks.

### Integration Overview

```mermaid
graph TB
    subgraph "Qwen3_Models" ["Qwen3 Model Variants"]
        A[Qwen3-Embedding-0.6B]
        B[Qwen3-Embedding-4B] 
        C[Qwen3-Embedding-8B]
        D[Qwen3-Reranker-0.6B]
        E[Qwen3-Reranker-4B]
        F[Qwen3-Reranker-8B]
    end
    
    subgraph "MTEB_Framework" ["MTEB Evaluation Framework"]
        G[run_mteb.sh]
        H[run_mteb_reranking.sh]
        I[summary.py]
    end
    
    subgraph "Benchmark_Categories" ["Benchmark Categories"]
        J["MTEB(eng, v2)"]
        K["MTEB(cmn, v1)"]
        L["MTEB(Code, v1)"]
        M["MTEB(Multilingual, v2)"]
    end
    
    subgraph "Results_Structure" ["Results Directory Structure"]
        N["results/${model_name}/${model_name}/no_revision_available"]
        O["results/${model_name}/no_model_name_available/no_revision_available"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> H
    E --> H
    F --> H
    
    G --> J
    G --> K
    G --> L
    G --> M
    H --> J
    H --> K
    H --> L
    H --> M
    
    G --> N
    H --> O
    I --> N
    I --> O
```

Sources: [README.md:284-349](), [evaluation/README.md:1-30]()

## Benchmark Categories and Coverage

The MTEB integration supports four primary benchmark categories, each targeting different aspects of text embedding and retrieval performance:

| Benchmark Category | Focus Area | Language Coverage | Task Types |
|---|---|---|---|
| `MTEB(eng, v2)` | English performance | English only | Classification, Clustering, Pair Classification, Reranking, Retrieval, STS, Summarization |
| `MTEB(cmn, v1)` | Chinese performance | Chinese only | Classification, Clustering, Pair Classification, Reranking, Retrieval, STS |
| `MTEB(Code, v1)` | Code understanding | Programming languages | Code retrieval and classification |
| `MTEB(Multilingual, v2)` | Cross-lingual capabilities | 100+ languages | Bitext Mining, Classification, Clustering, Instruction Retrieval, Multilingual Classification, Pair Classification, Reranking, Retrieval, STS |

### Task Type Distribution

```mermaid
graph LR
    subgraph "Core_Tasks" ["Core MTEB Task Categories"]
        A[Classification]
        B[Clustering] 
        C[PairClassification]
        D[Reranking]
        E[Retrieval]
        F[STS]
        G[Summarization]
        H[BitextMining]
        I[InstructionRetrieval]
        J[MultilingualClassification]
    end
    
    subgraph "Embedding_Tasks" ["Embedding Model Tasks"]
        A
        B
        C
        E
        F
        G
        H
        I
        J
    end
    
    subgraph "Reranking_Tasks" ["Reranking Model Tasks"]
        D
        E
    end
    
    subgraph "Language_Specific" ["Language-Specific Variants"]
        K["MTEB-R (English Reranking)"]
        L["CMTEB-R (Chinese Reranking)"]
        M["MMTEB-R (Multilingual Reranking)"]
        N["MTEB-Code (Code Tasks)"]
    end
    
    D --> K
    D --> L
    D --> M
    E --> N
```

Sources: [README.md:288-349](), [evaluation/README.md:11]()

## Evaluation Workflow

The evaluation process follows a structured workflow that handles dependencies between embedding and reranking evaluations:

### Evaluation Pipeline

```mermaid
graph TB
    subgraph "Input_Parameters" ["Input Parameters"]
        A[model_path]
        B[model_name]
        C[benchmark_name]
        D[retrieval_path]
    end
    
    subgraph "Embedding_Evaluation" ["Embedding Model Evaluation"]
        E[run_mteb.sh]
        F["results/${model_name}/${model_name}/no_revision_available"]
        G["Individual Task JSON Files"]
    end
    
    subgraph "Reranking_Evaluation" ["Reranking Model Evaluation"]
        H[run_mteb_reranking.sh]
        I["results/${model_name}/no_model_name_available/no_revision_available"]
        J["Reranking Results JSON Files"]
    end
    
    subgraph "Results_Aggregation" ["Results Processing"]
        K[summary.py]
        L["Aggregated Performance Metrics"]
        M["Benchmark Comparison Tables"]
    end
    
    A --> E
    B --> E
    C --> E
    E --> F
    F --> G
    
    A --> H
    B --> H
    D --> H
    F --> H
    H --> I
    I --> J
    
    F --> K
    I --> K
    K --> L
    K --> M
```

Sources: [evaluation/README.md:3-30]()

## Performance Results Analysis

The Qwen3 models demonstrate exceptional performance across MTEB benchmarks, with the 8B variant achieving state-of-the-art results in multiple categories.

### Multilingual MTEB Leadership

The Qwen3-Embedding-8B model achieves the **#1 position** on the MTEB multilingual leaderboard with a score of **70.58** as of June 2025:

| Model | Size | Mean (Task) | Mean (Type) | Key Strengths |
|---|---|---|---|---|
| **Qwen3-Embedding-8B** | 8B | **70.58** | **61.69** | Bitext Mining (80.89), Classification (74.00), Pair Classification (86.40), Retrieval (70.88) |
| **Qwen3-Embedding-4B** | 4B | 69.45 | 60.86 | Instruction Retrieval (11.56), Retrieval (69.60) |
| **Qwen3-Embedding-0.6B** | 0.6B | 64.33 | 56.00 | Efficient performance for resource-constrained scenarios |

### Cross-Language Performance Matrix

```mermaid
graph LR
    subgraph "English_Performance" ["English (MTEB v2)"]
        A["Mean Task: 75.22"]
        B["Classification: 90.43"]
        C["Retrieval: 69.44"]
        D["STS: 88.58"]
    end
    
    subgraph "Chinese_Performance" ["Chinese (C-MTEB)"]
        E["Mean Task: 73.84"]
        F["Classification: 76.97"]
        G["Clustering: 80.08"]
        H["Retrieval: 78.21"]
    end
    
    subgraph "Multilingual_Performance" ["Multilingual MTEB"]
        I["Mean Task: 70.58"]
        J["Bitext Mining: 80.89"]
        K["Pair Classification: 86.40"]
        L["Retrieval: 70.88"]
    end
    
    subgraph "Code_Performance" ["Code Tasks"]
        M["MTEB-Code: 81.22"]
        N["Code Retrieval Excellence"]
    end
```

Sources: [README.md:288-349]()

### Reranking Model Excellence

The Qwen3 Reranker models demonstrate superior performance across specialized reranking benchmarks:

| Model | Size | MTEB-R | CMTEB-R | MMTEB-R | MLDR | MTEB-Code | FollowIR |
|---|---|---|---|---|---|---|---|
| **Qwen3-Reranker-8B** | 8B | 69.02 | **77.45** | **72.94** | **70.19** | **81.22** | 8.05 |
| **Qwen3-Reranker-4B** | 4B | **69.76** | 75.94 | 72.74 | 69.97 | 81.20 | **14.84** |
| **Qwen3-Reranker-0.6B** | 0.6B | 65.80 | 71.31 | 66.36 | 67.28 | 73.42 | 5.41 |

### Performance Scaling Analysis

The model series demonstrates consistent performance scaling across sizes:

```mermaid
graph LR
    subgraph "Model_Scaling" ["Performance vs Model Size"]
        A["0.6B Models"]
        B["4B Models"] 
        C["8B Models"]
    end
    
    subgraph "Embedding_Scaling" ["Embedding Performance"]
        D["MTEB Multilingual: 64.33"]
        E["MTEB Multilingual: 69.45"]
        F["MTEB Multilingual: 70.58"]
    end
    
    subgraph "Efficiency_Trade_offs" ["Efficiency Considerations"]
        G["High Efficiency"]
        H["Balanced Performance"]
        I["Maximum Capability"]
    end
    
    A --> D --> G
    B --> E --> H
    C --> F --> I
```

Sources: [README.md:290-349]()

## Benchmark Infrastructure Integration

The evaluation framework integrates seamlessly with existing MTEB infrastructure while providing specialized handling for the Qwen3 model family:

### Key Integration Features

- **Automatic result organization**: Results are systematically stored in `results/${model_name}/${model_name}/no_revision_available` for embedding models
- **Dependency management**: Reranking evaluation requires prior embedding results via `retrieval_path` parameter
- **Multi-benchmark support**: Single scripts handle multiple benchmark categories through `benchmark_name` parameter
- **Result aggregation**: The `summary.py` script provides consolidated performance metrics across all evaluated tasks

### Evaluation Command Structure

The framework uses standardized command patterns for consistent evaluation:

```bash
# Embedding evaluation
bash run_mteb.sh ${model_path} ${model_name} ${benchmark_name}

# Reranking evaluation (requires embedding results)
bash run_mteb_reranking.sh ${model_path} ${model_name} ${retrieval_path} ${benchmark}
```

Sources: [evaluation/README.md:5-24]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/README.md](evaluation/README.md)

</details>



This document provides step-by-step instructions for executing MTEB evaluations on Qwen3 embedding and reranking models. It covers the evaluation workflow, script usage, parameter configurations, and result processing procedures.

For details about the MTEB framework integration and benchmark datasets, see [MTEB Integration and Benchmarks](#3.1). For information about the evaluation scripts' internal implementation and workflow dependencies, see [Evaluation Scripts and Workflow](#3.3).

## Evaluation Workflow Overview

The evaluation system consists of three main components that must be executed in sequence due to dependencies between embedding and reranking evaluations.

### Evaluation Pipeline Flow

```mermaid
graph TD
    A["run_mteb.sh"] --> B["Embedding Model Evaluation"]
    B --> C["Retrieval Results Generation"]
    C --> D["results/${embedding_model_name}/"]
    D --> E["run_mteb_reranking.sh"]
    E --> F["Reranking Model Evaluation"]
    F --> G["results/${reranking_model_name}/"]
    D --> H["summary.py"]
    G --> H
    H --> I["Performance Metrics Summary"]
    
    J["MTEB Benchmark Datasets"] --> B
    J --> F
    K["Model Weights"] --> B
    L["Reranking Model Weights"] --> F
```

Sources: [evaluation/README.md:1-30]()

### Script Dependencies and Data Flow

```mermaid
graph LR
    subgraph "Input Parameters"
        A1["model_path"]
        A2["model_name"] 
        A3["benchmark_name"]
        A4["retrieval_path"]
    end
    
    subgraph "Evaluation Scripts"
        B1["run_mteb.sh"]
        B2["run_mteb_reranking.sh"]
        B3["summary.py"]
    end
    
    subgraph "Output Directories"
        C1["results/${model_name}/${model_name}/no_revision_available"]
        C2["results/${model_name}/no_model_name_available/no_revision_available"]
        C3["Performance Summary"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> C1
    
    A1 --> B2
    A2 --> B2
    A4 --> B2
    A3 --> B2
    B2 --> C2
    
    C1 --> B3
    C2 --> B3
    B3 --> C3
```

Sources: [evaluation/README.md:5-29]()

## Embedding Model Evaluation

### Basic Usage

Execute embedding model evaluation using the `run_mteb.sh` script:

```bash
bash run_mteb.sh ${model_path} ${model_name} ${benchmark_name}
```

### Parameter Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `model_path` | Path or name of model weights file | `"Qwen/Qwen3-Embedding-0.6B"` |
| `model_name` | Model identifier for result directory naming | `"Qwen3-Embedding-0.6B"` |
| `benchmark_name` | Target benchmark specification | `"MTEB(eng, v2)"` |

### Supported Benchmarks

The evaluation system supports the following benchmark configurations:

- `"MTEB(eng, v2)"` - English language tasks, version 2
- `"MTEB(cmn, v1)"` - Chinese language tasks, version 1  
- `"MTEB(Code, v1)"` - Code retrieval tasks, version 1
- `"MTEB(Multilingual, v2)"` - Multilingual tasks, version 2

### Output Structure

Evaluation results are stored in: `results/${model_name}/${model_name}/no_revision_available/`

Each task generates a separate JSON file containing performance metrics and detailed results.

Sources: [evaluation/README.md:3-12]()

## Reranking Model Evaluation

### Basic Usage

Execute reranking model evaluation using the `run_mteb_reranking.sh` script:

```bash
bash run_mteb_reranking.sh ${model_path} ${model_name} ${retrieval_path} ${benchmark}
```

### Parameter Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `model_path` | Path to reranking model weights | `"Qwen/Qwen3-Reranker-0.6B"` |
| `model_name` | Model identifier for result directory | `"Qwen3-Reranker-0.6B"` |
| `retrieval_path` | Path to embedding evaluation results | `results/${embedding_model_name}` |
| `benchmark` | Target benchmark specification | `"MTEB(eng, v2)"` |

### Dependency Requirements

Reranking evaluation requires completed embedding evaluation results as input. The `retrieval_path` parameter should point to the output directory from a previous embedding model evaluation:

```bash
# Typical retrieval_path structure
results/${embedding_model_name}
```

### Output Structure

Reranking results are stored in: `results/${model_name}/no_model_name_available/no_revision_available/`

Sources: [evaluation/README.md:14-24]()

## Results Summarization

### Summary Script Usage

Process evaluation results using the `summary.py` script to generate performance summaries:

```bash
# Summarize embedding model results
python3 summary.py results/${embedding_model_name}/${embedding_model_name}/no_version_available benchmark_name

# Summarize reranking model results  
python3 summary.py results/${reranking_model_name}/no_model_name/no_version_available benchmark_name
```

### Summary Parameters

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `results_path` | Path to evaluation results directory | Specifies which results to summarize |
| `benchmark_name` | Benchmark identifier | Filters results by benchmark type |

### Complete Evaluation Example

Here's a complete workflow example for evaluating both embedding and reranking models:

```bash
# Step 1: Evaluate embedding model
bash run_mteb.sh "Qwen/Qwen3-Embedding-4B" "Qwen3-Embedding-4B" "MTEB(eng, v2)"

# Step 2: Evaluate reranking model (using embedding results)
bash run_mteb_reranking.sh "Qwen/Qwen3-Reranker-4B" "Qwen3-Reranker-4B" "results/Qwen3-Embedding-4B" "MTEB(eng, v2)"

# Step 3: Summarize embedding results
python3 summary.py results/Qwen3-Embedding-4B/Qwen3-Embedding-4B/no_version_available "MTEB(eng, v2)"

# Step 4: Summarize reranking results
python3 summary.py results/Qwen3-Reranker-4B/no_model_name/no_version_available "MTEB(eng, v2)"
```

Sources: [evaluation/README.md:26-29]()

---

# Page: Evaluation Scripts and Workflow

# Evaluation Scripts and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/README.md](evaluation/README.md)

</details>



This document provides detailed technical documentation of the evaluation scripts, their parameters, workflow dependencies, and output structure. It covers the three core evaluation scripts (`run_mteb.sh`, `run_mteb_reranking.sh`, and `summary.py`) and how they work together to execute comprehensive MTEB evaluations.

For step-by-step instructions on running evaluations, see [Running Evaluations](#3.2). For information about MTEB integration and benchmark results, see [MTEB Integration and Benchmarks](#3.1).

## Core Evaluation Scripts Overview

The evaluation framework consists of three primary scripts that work in sequence to evaluate both embedding and reranking models:

| Script | Purpose | Dependencies |
|--------|---------|--------------|
| `run_mteb.sh` | Evaluate embedding models on MTEB benchmarks | None |
| `run_mteb_reranking.sh` | Evaluate reranking models using embedding results | Requires embedding evaluation results |
| `summary.py` | Aggregate and summarize evaluation results | Requires completed evaluations |

### Evaluation Workflow Dependencies

```mermaid
graph TD
    A["run_mteb.sh"] --> B["Embedding Results<br/>results/${model_name}/${model_name}/no_revision_available"]
    B --> C["run_mteb_reranking.sh"]
    C --> D["Reranking Results<br/>results/${model_name}/no_model_name_available/no_revision_available"]
    B --> E["summary.py<br/>(Embedding Summary)"]
    D --> F["summary.py<br/>(Reranking Summary)"]
    
    G["Embedding Model"] --> A
    H["Reranking Model"] --> C
    I["Benchmark Dataset"] --> A
    I --> C
```

Sources: [evaluation/README.md:1-30]()

## Embedding Model Evaluation Script

The `run_mteb.sh` script executes MTEB evaluations for embedding models and serves as the foundation for the entire evaluation pipeline.

### Script Parameters

The script accepts three required parameters in the following order:

```bash
bash run_mteb.sh ${model_path} ${model_name} ${benchmark_name}
```

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `model_path` | Path or HuggingFace model identifier | `"Qwen/Qwen3-Embedding-0.6B"` |
| `model_name` | Identifier used for result directory naming | `"Qwen3-Embedding-0.6B"` |
| `benchmark_name` | MTEB benchmark specification | `"MTEB(eng, v2)"`, `"MTEB(cmn, v1)"`, `"MTEB(Code, v1)"`, `"MTEB(Multilingual, v2)"` |

### Output Structure

Embedding evaluation results follow a standardized directory structure:

```mermaid
graph TD
    A["results/"] --> B["${model_name}/"]
    B --> C["${model_name}/"]
    C --> D["no_revision_available/"]
    D --> E["Task1.json"]
    D --> F["Task2.json"]
    D --> G["TaskN.json"]
    
    H["Each Task JSON contains:<br/>- Scores by metric<br/>- Task metadata<br/>- Evaluation timestamp"] --> E
    H --> F
    H --> G
```

Sources: [evaluation/README.md:3-13]()

## Reranking Model Evaluation Script

The `run_mteb_reranking.sh` script evaluates reranking models by leveraging retrieval results from the embedding evaluation phase.

### Script Parameters and Dependencies

```bash
bash run_mteb_reranking.sh ${model_path} ${model_name} ${retrieval_path} ${benchmark}
```

| Parameter | Description | Dependency |
|-----------|-------------|------------|
| `model_path` | Path to reranking model | None |
| `model_name` | Reranking model identifier | None |
| `retrieval_path` | Path to embedding evaluation results | Must point to `results/${embedding_model_name}` |
| `benchmark` | Benchmark specification | Same as embedding evaluation |

### Retrieval Path Dependency

The reranking evaluation requires recall results from embedding model evaluation:

```mermaid
graph LR
    A["Embedding Evaluation<br/>run_mteb.sh"] --> B["Retrieval Results<br/>results/${embedding_model_name}"]
    B --> C["Reranking Input<br/>${retrieval_path}"]
    C --> D["Reranking Evaluation<br/>run_mteb_reranking.sh"]
    D --> E["Reranking Results<br/>results/${model_name}/no_model_name_available/no_revision_available"]
```

### Reranking Output Structure

Reranking results use a slightly different directory naming convention:

- Base path: `results/${model_name}/`
- Model subdirectory: `no_model_name_available/`
- Revision subdirectory: `no_revision_available/`

Sources: [evaluation/README.md:14-25]()

## Result Summarization Script

The `summary.py` script aggregates evaluation results and provides consolidated performance metrics across tasks and benchmarks.

### Usage Patterns

The summarization script supports both embedding and reranking result analysis:

```bash
# Summarize embedding model results
python3 summary.py results/${embedding_model_name}/${embedding_model_name}/no_version_available benchmark_name

# Summarize reranking model results  
python3 summary.py results/${reranking_model_name}/no_model_name/no_version_available benchmark_name
```

### Parameter Mapping

| Model Type | Results Path Pattern | Notes |
|------------|---------------------|-------|
| Embedding | `results/${model_name}/${model_name}/no_version_available` | Consistent model name in path |
| Reranking | `results/${model_name}/no_model_name/no_version_available` | Uses placeholder `no_model_name` |

Sources: [evaluation/README.md:26-30]()

## Complete Evaluation Workflow

The following diagram illustrates the complete evaluation workflow with all script dependencies and data flow:

```mermaid
graph TB
    subgraph "Input Models and Data"
        A["Embedding Model<br/>(e.g., Qwen3-Embedding-0.6B)"]
        B["Reranking Model<br/>(e.g., Qwen3-Reranker-0.6B)"]
        C["MTEB Benchmark<br/>(e.g., MTEB(eng, v2))"]
    end
    
    subgraph "Phase 1: Embedding Evaluation"
        D["run_mteb.sh<br/>${model_path} ${model_name} ${benchmark_name}"]
        E["Embedding Results<br/>results/${model_name}/${model_name}/no_revision_available/*.json"]
    end
    
    subgraph "Phase 2: Reranking Evaluation"
        F["run_mteb_reranking.sh<br/>${model_path} ${model_name} ${retrieval_path} ${benchmark}"]
        G["Reranking Results<br/>results/${model_name}/no_model_name_available/no_revision_available/*.json"]
    end
    
    subgraph "Phase 3: Result Analysis"
        H["summary.py<br/>Embedding Summary"]
        I["summary.py<br/>Reranking Summary"]
    end
    
    A --> D
    C --> D
    D --> E
    E --> F
    B --> F
    F --> G
    E --> H
    G --> I
```

### Execution Dependencies

The evaluation workflow enforces strict dependencies to ensure data consistency:

1. **Embedding First**: Embedding evaluation must complete before reranking evaluation
2. **Path Matching**: Reranking `retrieval_path` must match embedding output directory
3. **Benchmark Consistency**: Same benchmark specification should be used across phases
4. **Result Availability**: Summarization requires completed evaluation phases

Sources: [evaluation/README.md:1-30]()

---

# Page: Data Infrastructure

# Data Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [evaluation/README.md](evaluation/README.md)

</details>



This document covers the data management strategy and infrastructure for the Qwen3-Embedding repository, including Git LFS configuration for handling large evaluation datasets, storage organization patterns, and the relationship between data management and evaluation workflows. For information about the actual evaluation framework and benchmarks, see [Evaluation Framework](#3). For details about specific datasets and examples, see [Dataset Architecture and Organization](#4.2) and [BelebeleRetrieval Dataset Examples](#4.3).

## Git LFS Configuration System

The repository uses Git Large File Storage (LFS) to efficiently manage large evaluation datasets. This system prevents repository bloat while maintaining version control for substantial JSON and JSONL files containing test corpora, queries, and relevance judgments.

### LFS Filter Configuration

The core LFS configuration is defined in [.gitattributes:1-2](), which automatically routes specific file types through the LFS system:

```
*.json filter=lfs diff=lfs merge=lfs -text
*.jsonl filter=lfs diff=lfs merge=lfs -text
```

This configuration ensures that all JSON and JSONL files are stored as LFS objects rather than direct repository content, enabling efficient handling of evaluation datasets that can range from 18KB to 400KB per file.

### LFS Processing Pipeline

```mermaid
graph TB
    A["Repository Clone"] --> B["LFS Pointer Files"]
    B --> C["git lfs pull"]
    C --> D["Actual Dataset Files"]
    
    E["Dataset Commit"] --> F[".gitattributes Filter"]
    F --> G["LFS Server Upload"]
    G --> H["SHA-256 Hash Storage"]
    
    I["evaluation/mtebdata/"] --> J["*.json Files"]
    I --> K["*.jsonl Files"]
    J --> F
    K --> F
    
    D --> L["Evaluation Scripts"]
    L --> M["run_mteb.sh"]
    L --> N["run_mteb_reranking.sh"]
```

Sources: [.gitattributes:1-2]()

## Data Storage Architecture

The repository organizes evaluation data across multiple directory structures, each serving specific purposes in the evaluation pipeline.

### Evaluation Results Organization

Evaluation outputs follow a standardized directory hierarchy as defined in the evaluation workflow:

```mermaid
graph TD
    A["results/"] --> B["${model_name}/"]
    B --> C["${model_name}/"]
    C --> D["no_revision_available/"]
    
    B2["${reranking_model_name}/"] --> C2["no_model_name_available/"]
    C2 --> D2["no_revision_available/"]
    
    A --> B2
    
    D --> E["Task JSON Files"]
    D2 --> F["Reranking Results"]
    
    G["${retrieval_path}"] --> H["results/${embedding_model_name}"]
    H --> B2
```

The `results` directory structure accommodates both embedding and reranking model outputs, with reranking evaluations depending on retrieval results from embedding models as specified in [evaluation/README.md:20-23]().

Sources: [evaluation/README.md:12](), [evaluation/README.md:24]()

### Dataset Storage Patterns

Large evaluation datasets are organized within the `evaluation/mtebdata/` directory structure, with LFS management ensuring efficient storage and retrieval:

```mermaid
graph LR
    A["evaluation/mtebdata/"] --> B["BelebeleRetrieval/"]
    B --> C["Language Pair Directories"]
    
    C --> D["test_corpus.json"]
    C --> E["test_queries.jsonl"] 
    C --> F["test_relevant_docs.json"]
    
    G[".gitattributes"] --> H["LFS Filter Processing"]
    H --> D
    H --> E
    H --> F
    
    I["Git Repository"] --> J["LFS Pointers"]
    J --> K["LFS Server"]
    K --> L["Actual File Content"]
```

Sources: [.gitattributes:1-2]()

## Evaluation Data Organization

The evaluation system processes data through a structured pipeline that integrates with the Git LFS infrastructure to handle large multilingual datasets efficiently.

### Benchmark Data Flow

```mermaid
graph TB
    A["Benchmark Selection"] --> B["MTEB(eng, v2)"]
    A --> C["MTEB(cmn, v1)"]
    A --> D["MTEB(Code, v1)"]
    A --> E["MTEB(Multilingual, v2)"]
    
    F["run_mteb.sh"] --> G["${model_path}"]
    F --> H["${model_name}"]
    F --> I["${benchmark_name}"]
    
    B --> J["Dataset Loading"]
    C --> J
    D --> J
    E --> J
    
    J --> K["LFS File Retrieval"]
    K --> L["evaluation/mtebdata/"]
    
    M["Evaluation Execution"] --> N["results/${model_name}/${model_name}/no_revision_available/"]
    
    G --> M
    H --> M
    I --> M
    L --> M
```

The evaluation scripts in [evaluation/README.md:6]() coordinate between model processing and dataset access, with LFS ensuring that large datasets are available when needed without impacting repository performance.

Sources: [evaluation/README.md:6](), [evaluation/README.md:11]()

### Reranking Data Dependencies

Reranking evaluations require specific data flow patterns that depend on embedding model results:

```mermaid
graph TD
    A["run_mteb.sh Execution"] --> B["Embedding Results Generation"]
    B --> C["results/${embedding_model_name}/"]
    
    D["run_mteb_reranking.sh"] --> E["${retrieval_path}"]
    E --> C
    
    F["${model_path}"] --> D
    G["${model_name}"] --> D
    H["${benchmark}"] --> D
    
    D --> I["Reranking Evaluation"]
    I --> J["results/${model_name}/no_model_name_available/no_revision_available/"]
    
    K["LFS Dataset Access"] --> L["evaluation/mtebdata/"]
    L --> A
    L --> I
```

The reranking workflow defined in [evaluation/README.md:16]() explicitly depends on retrieval results from embedding models, creating a data dependency chain that the infrastructure must support.

Sources: [evaluation/README.md:16](), [evaluation/README.md:20-23]()

## Data Management Strategy

The repository implements a comprehensive data management strategy that balances storage efficiency with evaluation performance requirements.

### LFS Integration Benefits

The Git LFS configuration provides several key advantages for managing evaluation datasets:

| Benefit | Implementation | Impact |
|---------|----------------|--------|
| Repository Efficiency | Pointer files instead of large datasets | Faster clones and reduced repository size |
| Version Control | SHA-256 hash tracking | Complete dataset versioning |
| Selective Download | On-demand file retrieval | Reduced bandwidth for partial evaluations |
| Storage Deduplication | Content-based addressing | Efficient storage of similar datasets |

### File Type Management

The [.gitattributes:1-2]() configuration specifically targets JSON and JSONL files, which represent the primary data formats used throughout the evaluation infrastructure:

- **JSON files**: Store structured test corpora and relevance judgments
- **JSONL files**: Contain query collections in line-delimited format
- **LFS filters**: Automatically route these files through Git LFS without manual intervention

### Summary Script Integration

The data infrastructure supports result aggregation through standardized paths that the `summary.py` script can process:

```bash
python3 summary.py results/${embedding_model_name}/${embedding_model_name}/no_version_available benchmark_name
python3 summary.py results/${reranking_model_name}/no_model_name/no_version_available benchmark_name
```

This integration ensures that the data storage patterns align with analysis workflows defined in [evaluation/README.md:27-29]().

Sources: [.gitattributes:1-2](), [evaluation/README.md:27-29]()

---

# Page: Git LFS Configuration and Management

# Git LFS Configuration and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)

</details>



## Purpose and Scope

This document covers the Git Large File Storage (LFS) configuration and management strategy implemented in the Qwen3-Embedding repository. It explains how large evaluation datasets are efficiently stored and versioned using Git LFS, focusing on the automated file filtering rules and repository optimization benefits.

For information about the actual dataset structure and organization, see [Dataset Architecture and Organization](#4.2). For specific examples of the datasets managed by LFS, see [BelebeleRetrieval Dataset Examples](#4.3).

## LFS Configuration Overview

The repository implements Git LFS through a centralized configuration file that automatically manages large JSON and JSONL files. This approach ensures that evaluation datasets, which can range from 18KB to 400KB per file, are stored efficiently without bloating the Git repository.

### Git LFS Filter Configuration

```mermaid
graph LR
    subgraph "Repository_Root"
        A[".gitattributes"]
    end
    
    subgraph "LFS_Rules"
        B["*.json_filter"]
        C["*.jsonl_filter"]
    end
    
    subgraph "LFS_Operations"
        D["filter=lfs"]
        E["diff=lfs"]
        F["merge=lfs"]
        G["-text"]
    end
    
    subgraph "File_Types"
        H["test_corpus.json"]
        I["test_queries.json"]
        J["test_relevant_docs.json"]
        K["queries.jsonl"]
        L["corpus.jsonl"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    B --> F
    B --> G
    C --> D
    C --> E
    C --> F
    C --> G
    
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
```

**Sources:** [.gitattributes:1-2]()

The configuration defines two primary file pattern rules that automatically route JSON and JSONL files through Git LFS processing.

### File Type Filtering Rules

| File Pattern | LFS Filter | Diff Driver | Merge Driver | Text Mode |
|-------------|------------|-------------|--------------|-----------|
| `*.json` | `lfs` | `lfs` | `lfs` | `-text` |
| `*.jsonl` | `lfs` | `lfs` | `lfs` | `-text` |

The filter configuration at [.gitattributes:1-2]() establishes that:

- **Filter Operations**: All JSON and JSONL files are processed through the `lfs` filter during add/checkout operations
- **Diff Operations**: Git diff operations on these files use LFS-aware diff drivers
- **Merge Operations**: Merge conflicts involving these files are handled by LFS merge drivers
- **Binary Treatment**: The `-text` flag ensures these files are treated as binary content

**Sources:** [.gitattributes:1-2]()

## LFS Workflow and Operations

```mermaid
graph TB
    subgraph "Developer_Workflow"
        A["git_add_file.json"]
        B["git_commit"]
        C["git_push"]
    end
    
    subgraph "LFS_Processing"
        D[".gitattributes_check"]
        E["lfs_filter_clean"]
        F["SHA256_hash_generation"]
        G["LFS_pointer_creation"]
    end
    
    subgraph "Storage_Layer"
        H["Git_Repository"]
        I["LFS_Server"]
        J["Pointer_Files"]
        K["Actual_Content"]
    end
    
    subgraph "Clone_Workflow"
        L["git_clone"]
        M["lfs_filter_smudge"]
        N["Content_Download"]
    end
    
    A --> D
    D --> E
    E --> F
    F --> G
    G --> J
    G --> K
    B --> H
    C --> I
    
    L --> M
    M --> N
    N --> K
    
    J --> H
    K --> I
```

**Sources:** [.gitattributes:1-2]()

### LFS Filter Operations

The LFS configuration implements several key operations:

1. **Clean Filter** (`filter=lfs`): During `git add`, JSON/JSONL files are processed through the LFS clean filter, which:
   - Calculates SHA-256 hashes of file content
   - Uploads content to LFS storage
   - Creates pointer files in the Git repository

2. **Smudge Filter** (`filter=lfs`): During `git checkout`, pointer files are processed through the LFS smudge filter to:
   - Download actual content from LFS storage
   - Replace pointer files with real content in the working directory

3. **Diff Driver** (`diff=lfs`): LFS-aware diff operations that can handle pointer files appropriately

4. **Merge Driver** (`merge=lfs`): Specialized merge handling for LFS-tracked files

**Sources:** [.gitattributes:1-2]()

## Repository Efficiency Benefits

### Storage Optimization

The LFS configuration provides significant repository management advantages:

| Metric | Without LFS | With LFS |
|--------|-------------|----------|
| Repository Clone Size | ~50-100MB+ | ~1-5MB |
| Clone Time | 30-60 seconds | 5-10 seconds |
| History Navigation | Slow (large blobs) | Fast (pointer files) |
| Selective Download | Not possible | Available |

### Data Integrity Features

```mermaid
graph LR
    subgraph "Content_Integrity"
        A["SHA256_Hashing"]
        B["Content_Verification"]
        C["Corruption_Detection"]
    end
    
    subgraph "Version_Control"
        D["Pointer_File_Versioning"]
        E["Content_Deduplication"]
        F["Branch_Efficiency"]
    end
    
    subgraph "Access_Control"
        G["Selective_Download"]
        H["Bandwidth_Optimization"]
        I["Storage_Scalability"]
    end
    
    A --> B
    B --> C
    D --> E
    E --> F
    G --> H
    H --> I
```

**Sources:** [.gitattributes:1-2]()

The LFS configuration ensures:

- **Content Integrity**: SHA-256 hashing prevents data corruption
- **Deduplication**: Identical files across branches share storage
- **Selective Access**: Users can clone without downloading all evaluation data
- **Version Control**: Full Git history for large files without repository bloat

## Data Management Strategy

### Automatic File Classification

The configuration at [.gitattributes:1-2]() automatically classifies files based on extension patterns, ensuring that:

- **Evaluation Datasets**: All `*.json` files containing test corpora, queries, and relevance judgments are LFS-managed
- **Query Files**: All `*.jsonl` files containing query collections are automatically tracked by LFS
- **Consistency**: No manual intervention required for LFS classification

### Integration with Evaluation Pipeline

The LFS configuration supports the evaluation workflow by:

1. **Automatic Handling**: Evaluation scripts can access LFS files transparently
2. **Version Control**: Changes to evaluation datasets are tracked with full Git history
3. **Collaborative Development**: Multiple developers can work with large datasets efficiently
4. **CI/CD Support**: Automated evaluation pipelines can selectively download required datasets

**Sources:** [.gitattributes:1-2]()

---

# Page: Dataset Architecture and Organization

# Dataset Architecture and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/README.md](evaluation/README.md)
- [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_corpus.json](evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_corpus.json)
- [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_queries.json](evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_queries.json)
- [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_relevant_docs.json](evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_relevant_docs.json)

</details>



This document describes the structure and organization of evaluation datasets within the Qwen3-Embedding repository. It covers the directory hierarchy, file naming conventions, and the three-component dataset architecture used for the BelebeleRetrieval evaluation task.

For information about Git LFS configuration that manages these datasets, see [Git LFS Configuration and Management](#4.1). For concrete examples of dataset content and structure, see [BelebeleRetrieval Dataset Examples](#4.3).

## Directory Structure Overview

The evaluation datasets are organized under a standardized directory hierarchy within the repository:

```mermaid
graph TD
    A["evaluation/"] --> B["mtebdata/"]
    B --> C["BelebeleRetrieval/"]
    C --> D["Language Pair Datasets"]
    
    D --> E["acm_Arab-acm_Arab_test_corpus.json"]
    D --> F["acm_Arab-acm_Arab_test_queries.json"] 
    D --> G["acm_Arab-acm_Arab_test_relevant_docs.json"]
    D --> H["acm_Arab-eng_Latn_test_corpus.json"]
    D --> I["acm_Arab-eng_Latn_test_queries.json"]
    D --> J["acm_Arab-eng_Latn_test_relevant_docs.json"]
    D --> K["... (other language pairs)"]
```

The primary dataset location is `evaluation/mtebdata/BelebeleRetrieval/`, which contains all language-specific retrieval datasets used for multilingual evaluation benchmarks.

Sources: [evaluation/README.md:1-30](), [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_corpus.json:1-4]()

## File Naming Convention Pattern

Dataset files follow a systematic naming convention that encodes language pair information and component type:

```mermaid
graph LR
    A["File Name Pattern"] --> B["{source_lang}-{target_lang}_{component}.json"]
    
    B --> C["Language Code Components"]
    B --> D["Component Types"]
    
    C --> E["source_lang: Query language<br/>(e.g., acm_Arab, eng_Latn)"]
    C --> F["target_lang: Document language<br/>(e.g., acm_Arab, eng_Latn)"]
    
    D --> G["test_corpus: Document collection"]
    D --> H["test_queries: Query collection"] 
    D --> I["test_relevant_docs: Relevance judgments"]
```

### Language Code Format

Language codes use the pattern `{language}_{script}`:
- `acm_Arab`: Levantine Arabic in Arabic script
- `eng_Latn`: English in Latin script  
- `afr_Latn`: Afrikaans in Latin script
- `als_Latn`: Albanian in Latin script

### Dataset Types by Language Pairing

| Pattern | Type | Example |
|---------|------|---------|
| `{lang}-{lang}` | Monolingual | `acm_Arab-acm_Arab` |
| `{lang1}-{lang2}` | Cross-lingual | `acm_Arab-eng_Latn` |

Sources: [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_queries.json:1-4]()

## Three-Component Dataset Architecture

Each language pair dataset consists of exactly three JSON files that together define a complete retrieval evaluation scenario:

```mermaid
graph TB
    subgraph "Dataset Components for Language Pair"
        A["test_corpus.json<br/>Document Collection"]
        B["test_queries.json<br/>Query Collection"] 
        C["test_relevant_docs.json<br/>Relevance Judgments"]
    end
    
    subgraph "Evaluation Process"
        D["Embedding Model"]
        E["Similarity Computation"]
        F["Relevance Scoring"]
    end
    
    A --> D
    B --> D
    D --> E
    E --> F
    C --> F
    
    subgraph "File Characteristics"
        G["Corpus: ~100KB-400KB<br/>Document texts + metadata"]
        H["Queries: ~80KB-120KB<br/>Query texts + metadata"]
        I["Relevant Docs: ~18KB<br/>Query-document pairs + scores"]
    end
    
    A --> G
    B --> H  
    C --> I
```

### Component Definitions

| Component | Purpose | Content Structure |
|-----------|---------|------------------|
| `test_corpus.json` | Document collection to search within | Documents with IDs and text content |
| `test_queries.json` | Queries to execute against corpus | Queries with IDs and text content |
| `test_relevant_docs.json` | Ground truth relevance judgments | Query-document pairs with relevance scores |

Sources: [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_queries.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_relevant_docs.json:1-4]()

## Dataset Types and Evaluation Scenarios

The dataset organization supports both monolingual and cross-lingual retrieval evaluation:

```mermaid
graph TD
    subgraph "BelebeleRetrieval Dataset Organization"
        A["evaluation/mtebdata/BelebeleRetrieval/"]
    end
    
    subgraph "Monolingual Datasets"
        B["Same source and target language"]
        C["acm_Arab-acm_Arab<br/>Arabic → Arabic"]
        D["eng_Latn-eng_Latn<br/>English → English"]
    end
    
    subgraph "Cross-lingual Datasets"  
        E["Different source and target languages"]
        F["acm_Arab-eng_Latn<br/>Arabic queries → English docs"]
        G["afr_Latn-eng_Latn<br/>Afrikaans queries → English docs"]
    end
    
    A --> B
    A --> E
    B --> C
    B --> D
    E --> F
    E --> G
```

### Evaluation Implications

- **Monolingual**: Tests embedding quality within a single language
- **Cross-lingual**: Tests cross-language semantic understanding and alignment

Sources: [evaluation/README.md:1-30]()

## Integration with Evaluation Pipeline

The dataset architecture directly supports the MTEB evaluation workflow defined in the evaluation scripts:

```mermaid
graph LR
    subgraph "Dataset Files"
        A["test_corpus.json"]
        B["test_queries.json"] 
        C["test_relevant_docs.json"]
    end
    
    subgraph "Evaluation Scripts"
        D["run_mteb.sh"]
        E["run_mteb_reranking.sh"]
        F["summary.py"]
    end
    
    subgraph "Evaluation Process"
        G["MTEB Framework"]
        H["BelebeleRetrieval Task"]
        I["Performance Metrics"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    G --> H
    H --> I
    E --> I
    I --> F
```

### Script Integration Points

The evaluation scripts reference these datasets through:
- **benchmark_name** parameter in `run_mteb.sh` [evaluation/README.md:11]()
- Automatic dataset discovery within `mtebdata/BelebeleRetrieval/` directory
- Results directory structure that mirrors dataset organization [evaluation/README.md:12]()

Sources: [evaluation/README.md:1-30]()

## File Size and Storage Characteristics

Dataset files are managed through Git LFS due to their size:

| Component Type | Typical Size Range | LFS Management |
|----------------|-------------------|----------------|
| Corpus files | 100KB - 400KB | Yes |
| Query files | 80KB - 120KB | Yes |  
| Relevance files | ~18KB | Yes |

All `.json` files in the dataset directory are automatically tracked by Git LFS as configured in the repository's `.gitattributes` file.

Sources: [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_corpus.json:3](), [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_queries.json:3](), [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-acm_Arab_test_relevant_docs.json:3]()

---

# Page: BelebeleRetrieval Dataset Examples

# BelebeleRetrieval Dataset Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-eng_Latn_test_corpus.json](evaluation/mtebdata/BelebeleRetrieval/acm_Arab-eng_Latn_test_corpus.json)
- [evaluation/mtebdata/BelebeleRetrieval/afr_Latn-afr_Latn_test_corpus.json](evaluation/mtebdata/BelebeleRetrieval/afr_Latn-afr_Latn_test_corpus.json)
- [evaluation/mtebdata/BelebeleRetrieval/als_Latn-als_Latn_test_corpus.json](evaluation/mtebdata/BelebeleRetrieval/als_Latn-als_Latn_test_corpus.json)
- [evaluation/mtebdata/BelebeleRetrieval/amh_Ethi-eng_Latn_test_corpus.json](evaluation/mtebdata/BelebeleRetrieval/amh_Ethi-eng_Latn_test_corpus.json)

</details>



This document provides concrete examples of the BelebeleRetrieval dataset files, demonstrating the structure and organization of both monolingual and cross-lingual retrieval scenarios. It shows actual dataset files from different language pairs and explains their naming conventions, file sizes, and organizational patterns.

For information about the overall dataset architecture and organization principles, see [Dataset Architecture and Organization](#4.2). For details about Git LFS configuration that manages these large files, see [Git LFS Configuration and Management](#4.1).

## Dataset File Structure and Naming Convention

The BelebeleRetrieval dataset follows a systematic naming convention that encodes both source and target languages in each filename. Each language pair contains three core components stored as separate JSON files.

```mermaid
graph TB
    subgraph "BelebeleRetrieval File Structure"
        A["evaluation/mtebdata/BelebeleRetrieval/"]
        
        subgraph "Monolingual Examples"
            B1["afr_Latn-afr_Latn_test_corpus.json"]
            B2["afr_Latn-afr_Latn_test_queries.json"]
            B3["afr_Latn-afr_Latn_test_relevant_docs.json"]
            B4["als_Latn-als_Latn_test_corpus.json"]
            B5["als_Latn-als_Latn_test_queries.json"]
            B6["als_Latn-als_Latn_test_relevant_docs.json"]
        end
        
        subgraph "Cross-lingual Examples"
            C1["acm_Arab-eng_Latn_test_corpus.json"]
            C2["acm_Arab-eng_Latn_test_queries.json"]
            C3["acm_Arab-eng_Latn_test_relevant_docs.json"]
            C4["amh_Ethi-eng_Latn_test_corpus.json"]
            C5["amh_Ethi-eng_Latn_test_queries.json"]
            C6["amh_Ethi-eng_Latn_test_relevant_docs.json"]
        end
    end
    
    A --> B1
    A --> B2
    A --> B3
    A --> B4
    A --> B5
    A --> B6
    A --> C1
    A --> C2
    A --> C3
    A --> C4
    A --> C5
    A --> C6
```

**Sources:** [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-eng_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/afr_Latn-afr_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/als_Latn-als_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/amh_Ethi-eng_Latn_test_corpus.json:1-4]()

## Monolingual Dataset Examples

Monolingual datasets represent retrieval scenarios where queries and documents are in the same language. The source and target language codes are identical in the filename.

### Afrikaans Monolingual Dataset

The Afrikaans dataset demonstrates a same-language retrieval scenario with the `afr_Latn-afr_Latn` pattern.

| Component | Filename | File Size | Git LFS Hash |
|-----------|----------|-----------|--------------|
| Document Corpus | `afr_Latn-afr_Latn_test_corpus.json` | 265,697 bytes | f9cd2bc0000ce89cdfb334feebcd3897063d256498baba8d7ff7501d0f03e658 |
| Test Queries | `afr_Latn-afr_Latn_test_queries.json` | Not shown | - |
| Relevance Judgments | `afr_Latn-afr_Latn_test_relevant_docs.json` | Not shown | - |

### Albanian Monolingual Dataset

The Albanian dataset follows the same pattern with `als_Latn-als_Latn` encoding.

| Component | Filename | File Size | Git LFS Hash |
|-----------|----------|-----------|--------------|
| Document Corpus | `als_Latn-als_Latn_test_corpus.json` | 299,241 bytes | c211317a3bfe4456286e6353bbcb7375fac6a0c745cf94ec76d448aa2581ee67 |

**Sources:** [evaluation/mtebdata/BelebeleRetrieval/afr_Latn-afr_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/als_Latn-als_Latn_test_corpus.json:1-4]()

## Cross-lingual Dataset Examples

Cross-lingual datasets represent retrieval scenarios where queries are in one language but documents are in another language, typically English as the target.

### Arabic to English Cross-lingual Dataset

The Arabic-English dataset uses `acm_Arab-eng_Latn` encoding, where queries are in Arabic and documents are in English.

| Component | Filename | File Size | Git LFS Hash |
|-----------|----------|-----------|--------------|
| Document Corpus | `acm_Arab-eng_Latn_test_corpus.json` | 385,969 bytes | fe8e845a7b06283c166bc2843148e5f4f74a22ab01dd3e05322841b8ccb10f8a |

### Amharic to English Cross-lingual Dataset

The Amharic-English dataset follows the pattern with `amh_Ethi-eng_Latn` encoding.

| Component | Filename | File Size | Git LFS Hash |
|-----------|----------|-----------|--------------|
| Document Corpus | `amh_Ethi-eng_Latn_test_corpus.json` | 416,837 bytes | 5f15017b6c38a7b88443171ea3453b0cf5d2027df77bdf28d587ce50037f5560 |

**Sources:** [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-eng_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/amh_Ethi-eng_Latn_test_corpus.json:1-4]()

## Language Code and Script Analysis

The dataset naming convention uses BCP-47 language tags with script information to precisely identify language variants.

```mermaid
graph LR
    subgraph "Language Code Structure"
        A["Language_Script-Language_Script"]
        
        subgraph "Example Breakdowns"
            B1["afr_Latn-afr_Latn"]
            B2["acm_Arab-eng_Latn"] 
            B3["amh_Ethi-eng_Latn"]
            B4["als_Latn-als_Latn"]
        end
        
        subgraph "Component Meanings"
            C1["afr = Afrikaans"]
            C2["acm = Levantine Arabic"]
            C3["amh = Amharic"]
            C4["als = Albanian"]
            C5["eng = English"]
            C6["Latn = Latin Script"]
            C7["Arab = Arabic Script"]
            C8["Ethi = Ethiopic Script"]
        end
    end
    
    A --> B1
    A --> B2
    A --> B3
    A --> B4
    
    B1 --> C1
    B1 --> C6
    B2 --> C2
    B2 --> C7
    B2 --> C5
    B3 --> C3
    B3 --> C8
    B4 --> C4
```

**Sources:** [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-eng_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/afr_Latn-afr_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/als_Latn-als_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/amh_Ethi-eng_Latn_test_corpus.json:1-4]()

## File Size Distribution Analysis

The corpus files show significant variation in size based on language characteristics and script complexity.

| Language Pair | Script Type | Corpus Size (bytes) | Relative Size |
|---------------|-------------|---------------------|---------------|
| `afr_Latn-afr_Latn` | Latin | 265,697 | Baseline |
| `als_Latn-als_Latn` | Latin | 299,241 | +12.6% |
| `acm_Arab-eng_Latn` | Arabic→Latin | 385,969 | +45.3% |
| `amh_Ethi-eng_Latn` | Ethiopic→Latin | 416,837 | +56.9% |

The larger file sizes for cross-lingual datasets likely reflect the inclusion of both source and target language content in the document corpus.

**Sources:** [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-eng_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/afr_Latn-afr_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/als_Latn-als_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/amh_Ethi-eng_Latn_test_corpus.json:1-4]()

## Git LFS Integration Pattern

All dataset files are managed through Git LFS, as evidenced by the pointer file structure. Each file contains LFS metadata rather than actual content.

```mermaid
graph TB
    subgraph "Git LFS File Structure"
        A["BelebeleRetrieval Dataset File"]
        
        subgraph "LFS Pointer Content"
            B1["version https://git-lfs.github.com/spec/v1"]
            B2["oid sha256:[64-character-hash]"]
            B3["size [file-size-in-bytes]"]
        end
        
        subgraph "Example Values"
            C1["version: v1 spec"]
            C2["SHA-256 content hash"]
            C3["Exact byte count"]
        end
    end
    
    A --> B1
    A --> B2  
    A --> B3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
```

**Sources:** [evaluation/mtebdata/BelebeleRetrieval/acm_Arab-eng_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/afr_Latn-afr_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/als_Latn-als_Latn_test_corpus.json:1-4](), [evaluation/mtebdata/BelebeleRetrieval/amh_Ethi-eng_Latn_test_corpus.json:1-4]()