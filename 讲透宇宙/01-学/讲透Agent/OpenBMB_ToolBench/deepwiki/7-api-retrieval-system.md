<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ToolBench · page 7 API Retrieval System · fetched 2026-11-13 -->

# API Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [toolbench/retrieval/api_evaluator.py](toolbench/retrieval/api_evaluator.py)
- [toolbench/retrieval/inference_example.py](toolbench/retrieval/inference_example.py)
- [toolbench/retrieval/train.py](toolbench/retrieval/train.py)

</details>



## Purpose and Scope

The API Retrieval System is a critical component of ToolBench's open-domain capabilities. It enables the inference pipeline to automatically identify and select the most relevant APIs from a large corpus when handling user queries without explicit tool specifications. For information about how the retrieval system integrates with open-domain inference, see [Open-Domain Inference](#5.2).

This document explains the architecture, components, and workflow of the API retrieval system, including the model training process, retrieval mechanism, and evaluation framework.

## System Overview

The API Retrieval System uses dense retrieval techniques based on sentence transformers to identify the most relevant APIs for a given user query. The system embeds both queries and API descriptions in the same semantic space, allowing for efficient similarity-based retrieval.

```mermaid
flowchart TD
    subgraph "API Retrieval System"
        direction LR
        UserQuery["User Query"] --> EmbeddingModel["SentenceTransformer Model"]
        APIsCorpus["APIs Corpus"] --> EmbeddingModel
        EmbeddingModel --> CosineSimilarity["Similarity Computation"]
        CosineSimilarity --> TopKRetrieval["Top-K APIs Retrieval"]
        TopKRetrieval --> RankedAPIs["Ranked Relevant APIs"]
    end
    
    RankedAPIs --> QAPipeline["QA Pipeline"]
    QAPipeline --> ToolExecutor["Tool Executor"]
    ToolExecutor --> ToolResponse["Tool Response"]
```

Sources: [toolbench/retrieval/inference_example.py:40-53](), [toolbench/retrieval/api_evaluator.py:142-184]()

## Architecture Components

### Embedding Model

The core of the retrieval system is a neural embedding model based on the SentenceTransformer framework. This model transforms natural language queries and API descriptions into dense vector representations that capture semantic meaning.

```mermaid
flowchart LR
    subgraph "SentenceTransformer Architecture"
        direction TB
        Input["Input Text"] --> Transformer["Transformer Model"]
        Transformer --> Pooling["Pooling Layer"]
        Pooling --> Embedding["Dense Embedding Vector"]
    end
```

Sources: [toolbench/retrieval/train.py:66-69]()

Key characteristics:
- Built on pretrained transformer models (specified by `model_name` parameter)
- Configured with customizable maximum sequence length
- Produces fixed-size embeddings regardless of input text length
- Optimized for sentence-level semantic similarity

### API Corpus

The system maintains a corpus of API descriptions that includes:
- Tool name
- API name
- Detailed API description
- Parameter information

This corpus is processed and embedded to create a searchable index of available tools.

Sources: [toolbench/retrieval/train.py:76-77](), [toolbench/retrieval/inference_example.py:27-32]()

### Retrieval Mechanism

The retrieval process works by:
1. Encoding the user query into an embedding vector
2. Computing similarity scores between the query embedding and all API embeddings
3. Ranking APIs by similarity score
4. Returning the top-K most relevant APIs

```mermaid
sequenceDiagram
    participant User as "User"
    participant Pipeline as "QA Pipeline"
    participant Retriever as "API Retriever"
    participant Model as "SentenceTransformer"
    participant Corpus as "API Corpus"
    
    User->>Pipeline: Submit query
    Pipeline->>Retriever: Request relevant APIs
    Retriever->>Model: Encode query
    Model-->>Retriever: Query embedding
    Retriever->>Corpus: Fetch corpus embeddings
    Corpus-->>Retriever: Return API embeddings
    Retriever->>Retriever: Compute cosine similarity
    Retriever->>Retriever: Rank by similarity
    Retriever-->>Pipeline: Return top-K APIs
    Pipeline-->>User: Process with relevant APIs
```

Sources: [toolbench/retrieval/inference_example.py:40-54](), [toolbench/retrieval/api_evaluator.py:142-196]()

## Training Process

The retrieval model is trained using a contrastive learning approach with the Multiple Negatives Ranking Loss function. This training process helps the model learn to place semantically similar queries and APIs closer in the embedding space.

```mermaid
flowchart TD
    subgraph "Training Process"
        direction TB
        TrainingData["Training Data<br>(Query-API Pairs)"] --> DataLoader["DataLoader"]
        DataLoader --> MultipleNegativesRankingLoss["Multiple Negatives<br>Ranking Loss"]
        PretrainedModel["Pretrained Transformer"] --> SentenceTransformer["SentenceTransformer<br>Model"]
        SentenceTransformer --> Optimizer["Optimizer<br>(with Learning Rate)"]
        MultipleNegativesRankingLoss --> Optimizer
        Optimizer --> TrainedModel["Trained API<br>Retrieval Model"]
    end
```

Sources: [toolbench/retrieval/train.py:94-106]()

### Training Data Preparation

The model requires three main training data components:
1. Corpus of API descriptions (`corpus.tsv`)
2. Training queries (`train.query.txt`)
3. Relevance judgments connecting queries to APIs (`qrels.train.tsv`)

Each training example consists of a query-API pair with a relevance label. The training process optimizes the model to score relevant pairs higher than irrelevant ones.

Sources: [toolbench/retrieval/train.py:71-93]()

### Training Configuration

The training process is configurable with several hyperparameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| model_name | Base transformer model to use | Required |
| num_epochs | Number of training epochs | 5 |
| train_batch_size | Batch size for training | 32 |
| learning_rate | Learning rate for optimizer | 2e-5 |
| warmup_steps | Number of warmup steps | 500 |
| max_seq_length | Maximum sequence length | 256 |

Sources: [toolbench/retrieval/train.py:19-34](), [toolbench/retrieval/train.py:46-52]()

## Evaluation Framework

The API Retrieval System includes a comprehensive evaluation framework implemented in the `APIEvaluator` class. This evaluator assesses the quality of API retrievals using standard Information Retrieval metrics.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        direction TB
        TestQueries["Test Queries"] --> ModelEvaluation["Model Evaluation"]
        APIsCorpus["APIs Corpus"] --> ModelEvaluation
        RelevanceJudgments["Relevance Judgments"] --> ModelEvaluation
        ModelEvaluation --> NDCGMetrics["NDCG Metrics<br>Computation"]
        NDCGMetrics --> Results["Evaluation Results<br>(NDCG@1, NDCG@3, NDCG@5)"]
    end
```

Sources: [toolbench/retrieval/api_evaluator.py:58-94](), [toolbench/retrieval/api_evaluator.py:141-206]()

### NDCG Metric

The primary evaluation metric is Normalized Discounted Cumulative Gain (NDCG), which measures the ranking quality of retrieved APIs. The system calculates:
- NDCG@1: Quality of the top-ranked result
- NDCG@3: Quality of the top three results
- NDCG@5: Quality of the top five results

Higher NDCG scores (closer to 1.0) indicate better retrieval performance.

Sources: [toolbench/retrieval/api_evaluator.py:207-250](), [toolbench/retrieval/api_evaluator.py:42-55]()

## Inference Process

During inference, the API Retrieval System works as follows:

```mermaid
flowchart LR
    subgraph "API Retrieval Inference"
        UserQuery["User Query"] --> EncodedQuery["Encoded Query"]
        EncodedQuery --> CosineSimilarity["Cosine Similarity<br>Computation"]
        APIsCorpus["APIs Corpus Embeddings"] --> CosineSimilarity
        CosineSimilarity --> TopKResults["Top-K Results<br>Selection"]
        TopKResults --> RankedAPIs["Ranked APIs with<br>Relevance Scores"]
    end
```

Sources: [toolbench/retrieval/inference_example.py:41-55]()

### Key Inference Steps:

1. Load the trained SentenceTransformer model
2. Encode the user query to get its embedding
3. Compute cosine similarity between the query embedding and all API embeddings
4. Return the top-K most similar APIs with their similarity scores

This process enables the QA pipeline to dynamically select the most appropriate tools for solving a user's task without requiring explicit tool specification.

Sources: [toolbench/retrieval/inference_example.py:24-64]()

## Integration with ToolBench

The API Retrieval System is a key component for enabling open-domain capabilities in ToolBench. It connects with the open-domain QA pipeline to allow the system to:

1. Automatically identify relevant tools for user queries
2. Support queries that don't specify which tools to use
3. Handle a much broader range of user questions by dynamically selecting appropriate APIs

```mermaid
flowchart TD
    subgraph "ToolBench Integration"
        UserQuery["User Query"] --> QAPipelineOpenDomain["qa_pipeline_open_domain.py"]
        QAPipelineOpenDomain --> APIRetriever["API Retriever<br>(SentenceTransformer Model)"]
        APIRetriever --> RelevantAPIs["Relevant APIs"]
        RelevantAPIs --> ToolLLM["ToolLLM/ToolLLaMA"]
        ToolLLM --> ToolExecution["Tool Execution"]
        ToolExecution --> Response["Response to User"]
    end
```

Sources: [toolbench/retrieval/inference_example.py:24-64]()

## Technical Requirements

The API Retrieval System has the following dependencies:

- PyTorch
- Sentence Transformers library
- CUDA support (recommended for performance)
- Required Python packages:
  - sentence_transformers
  - torch
  - numpy
  - pandas
  - sklearn

Sources: [requirements.txt:15-30]()

## Conclusion

The API Retrieval System enables ToolBench to operate in an open-domain setting by dynamically identifying and selecting appropriate APIs based on user queries. The system leverages dense retrieval techniques with sentence transformers to match natural language queries with semantically similar API descriptions, providing a flexible and powerful approach to tool selection in natural language processing applications.

---

