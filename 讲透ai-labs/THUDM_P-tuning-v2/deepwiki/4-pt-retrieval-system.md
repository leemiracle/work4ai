<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/P-tuning-v2 · page 4 PT-Retrieval System · fetched 2026-11-19 -->

# PT-Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PT-Retrieval/README.md](PT-Retrieval/README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the PT-Retrieval system, a specialized implementation that applies parameter-efficient tuning methods (particularly P-tuning v2) to neural text retrievers. The system focuses on improving cross-domain and cross-topic generalization and calibration for retrieval models.

For information about the core P-tuning v2 approach and its general implementation, see [Overview](#1). For details about specific model implementations, see [Model Implementations](#2.2).

## System Overview

PT-Retrieval is an extension of the P-tuning v2 framework specifically designed for neural retrieval tasks. It implements parameter-efficient prompt tuning for retrieval models like DPR (Dense Passage Retriever) and ColBERT, enabling them to generalize better across different domains and topics while requiring fewer trainable parameters.

```mermaid
flowchart TD
    subgraph "PT-Retrieval System"
        direction LR
        Models["Neural Retrievers"]
        Training["Training Methods"]
        Datasets["Dataset Support"]
        Evaluation["Evaluation"]
        Calibration["Calibration"]
    end
    
    Models --> |"Applied to"| Training
    Training --> |"Trained on"| Datasets
    Models --> |"Evaluated on"| Evaluation
    Evaluation --> |"Measures performance on"| Datasets
    Models --> |"Calibrated via"| Calibration
    
    subgraph "Neural Retrievers"
        DPR["Dense Passage Retriever"]
        ColBERT["ColBERT"]
    end
    
    subgraph "Training Methods"
        FineTuning["Fine-tuning"]
        PTuningV2["P-tuning v2"]
        BitFit["BitFit"]
        Adapter["Adapter"]
        LesterPTuning["Lester et al. & P-tuning"]
    end
    
    subgraph "Datasets"
        OpenQA["OpenQA Datasets"]
        BEIR["BEIR"]
        OAGQA["OAG-QA"]
    end
    
    subgraph "Evaluation Types"
        Accuracy["Retrieval Accuracy"]
        Generalization["Cross-domain Generalization"]
        CalibrationMetrics["Calibration Metrics"]
    end
```

Sources: [PT-Retrieval/README.md:1-8](), [PT-Retrieval/README.md:69-96]()

## System Architecture

PT-Retrieval is organized into several interconnected components for training, evaluating, and calibrating neural retrieval models with parameter-efficient tuning methods.

### Architecture Components

The PT-Retrieval system consists of the following main components:

1. **Neural Retrievers**: Implementation of retrieval models (DPR and ColBERT)
2. **Training Modules**: Code for different parameter-efficient training methods
3. **Dataset Handlers**: Utilities for working with various retrieval datasets
4. **Evaluation Components**: Tools for measuring retrieval performance
5. **Calibration Utilities**: Methods for calibrating retrieval confidence

```mermaid
classDiagram
    class PTRetrievalSystem {
        +train()
        +evaluate()
        +calibrate()
    }
    
    class NeuralRetriever {
        +encode_query()
        +encode_passage()
        +retrieve()
    }
    
    class DPR {
        +query_encoder
        +ctx_encoder
        +score()
    }
    
    class ColBERT {
        +query_encoder
        +doc_encoder
        +score_matrices()
    }
    
    class TrainingMethod {
        +prepare_model()
        +train_step()
    }
    
    class PTuningV2 {
        +prefix_encoder
        +get_prompt()
    }
    
    class DatasetHandler {
        +load_data()
        +process_batch()
    }
    
    class EvaluationTool {
        +calculate_metrics()
        +generate_embeddings()
    }
    
    class CalibrationTool {
        +calculate_ECE()
        +plot_calibration_curve()
    }
    
    PTRetrievalSystem --> NeuralRetriever
    PTRetrievalSystem --> TrainingMethod
    PTRetrievalSystem --> DatasetHandler
    PTRetrievalSystem --> EvaluationTool
    PTRetrievalSystem --> CalibrationTool
    
    NeuralRetriever <|-- DPR
    NeuralRetriever <|-- ColBERT
    
    TrainingMethod <|-- PTuningV2
    TrainingMethod <|-- FineTuning
    TrainingMethod <|-- BitFit
    TrainingMethod <|-- Adapter
    TrainingMethod <|-- LesterPTuning
```

Sources: [PT-Retrieval/README.md:69-96](), [PT-Retrieval/README.md:109-157]()

## Training Methods

PT-Retrieval supports multiple parameter-efficient training methods, with a primary focus on P-tuning v2. These methods provide different approaches to fine-tuning retrieval models while updating only a small subset of parameters.

### Supported Training Methods

1. **Fine-tuning**: Traditional approach updating all model parameters
2. **P-tuning v2**: Adds continuous prompts to each transformer layer and only updates these prompts
3. **BitFit**: Updates only bias terms in the pre-trained model
4. **Adapter**: Adds adapter modules between transformer layers
5. **Lester et al. & P-tuning**: Prefix-tuning and original P-tuning approaches

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction LR
        Data["Dataset Loading"] --> TrainLoop["Training Loop"]
        TrainLoop --> Model["Retrieval Model"]
        TrainLoop --> UpdateMethod["Parameter Update Method"]
        Model --> Evaluation["Validation Metrics"]
        Evaluation --> TrainLoop
    end
    
    subgraph "Update Methods"
        FullFT["Fine-tuning\n(All Parameters)"]
        PT["P-tuning v2\n(Only Prompts)"]
        BF["BitFit\n(Only Biases)"]
        AD["Adapter\n(Only Adapter Modules)"]
        LP["Lester & P-tuning\n(Only Prefix Tokens)"]
    end
    
    UpdateMethod --- FullFT
    UpdateMethod --- PT
    UpdateMethod --- BF
    UpdateMethod --- AD
    UpdateMethod --- LP
```

Sources: [PT-Retrieval/README.md:69-96](), [PT-Retrieval/README.md:81-85]()

## Neural Retriever Integration

PT-Retrieval integrates with two popular neural retrieval architectures: DPR (Dense Passage Retrieval) and ColBERT. Each architecture is adapted to work with parameter-efficient tuning methods.

### DPR Integration

DPR consists of two BERT-based encoders:
- Query encoder: Processes user queries
- Passage encoder: Processes candidate passages

The system applies parameter-efficient tuning to both encoders, freezing most parameters and only updating a small subset based on the selected method.

### ColBERT Integration

ColBERT extends the basic bi-encoder architecture with late interaction, computing fine-grained interaction between query and document representations. PT-Retrieval adapts ColBERT to work with parameter-efficient tuning, particularly P-tuning v2.

```mermaid
flowchart LR
    subgraph "DPR Architecture"
        direction TB
        Query["Query"] --> QueryEncoder["Query Encoder"]
        Passage["Passage"] --> PassageEncoder["Passage Encoder"]
        QueryEncoder --> QueryEmbed["Query Embedding"]
        PassageEncoder --> PassageEmbed["Passage Embedding"]
        QueryEmbed --> Score["Similarity Score"]
        PassageEmbed --> Score
    end
    
    subgraph "ColBERT Architecture"
        direction TB
        Query2["Query"] --> QueryEncoder2["Query Encoder"]
        Doc["Document"] --> DocEncoder["Document Encoder"]
        QueryEncoder2 --> QueryTokens["Query Token Embeddings"]
        DocEncoder --> DocTokens["Document Token Embeddings"]
        QueryTokens --> MaxSim["MaxSim Operator"]
        DocTokens --> MaxSim
        MaxSim --> FinalScore["Final Score"]
    end
    
    subgraph "Parameter-Efficient Integration"
        direction TB
        PretrainedParams["Frozen Pre-trained Parameters"]
        TunablePrompts["Tunable Prompt Parameters"]
        TunablePrompts --> QueryEncoder
        TunablePrompts --> PassageEncoder
        TunablePrompts --> QueryEncoder2
        TunablePrompts --> DocEncoder
        PretrainedParams --> QueryEncoder
        PretrainedParams --> PassageEncoder
        PretrainedParams --> QueryEncoder2
        PretrainedParams --> DocEncoder
    end
```

Sources: [PT-Retrieval/README.md:86-95]()

## Dataset Support

PT-Retrieval supports three main types of datasets for training, evaluation, and research:

### OpenQA Datasets

These include standard question-answering retrieval datasets:
- Natural Questions (NQ)
- TriviaQA
- SQuAD
- WebQuestions
- CuratedTREC

The system uses preprocessed versions provided by the original DPR repository.

### BEIR

BEIR (Benchmarking IR) contains 15 diverse retrieval datasets spanning different domains and tasks. PT-Retrieval supports evaluation on all BEIR datasets to measure cross-domain generalization.

### OAG-QA

OAG-QA is a large topic-specific passage retrieval dataset containing 17,948 queries from 22 scientific disciplines and 87 fine-grained topics. This dataset is particularly valuable for evaluating topic-specific retrieval and cross-topic generalization.

```mermaid
flowchart TD
    subgraph "Dataset Structure"
        direction TB
        OpenQA["OpenQA Datasets"] --> NQ["Natural Questions"]
        OpenQA --> TriviaQA["TriviaQA"]
        OpenQA --> SQuAD["SQuAD"]
        OpenQA --> WebQ["WebQuestions"]
        OpenQA --> TREC["CuratedTREC"]
        
        BEIR["BEIR Benchmark"] --> NFCorpus["NFCorpus"]
        BEIR --> Touche["Touché-2020"]
        BEIR --> ArguAna["ArguAna"]
        BEIR --> Others["12 Other Datasets..."]
        
        OAGQA["OAG-QA"] --> Disciplines["22 Scientific Disciplines"]
        Disciplines --> Topics["87 Fine-grained Topics"]
    end
```

Sources: [PT-Retrieval/README.md:29-67]()

## Evaluation Methodology

PT-Retrieval implements a comprehensive evaluation methodology to assess retrieval performance across different models, training methods, and datasets.

### Evaluation Process

1. **For DPR on OpenQA**:
   - Generate passage representations for the entire corpus
   - Retrieve top-k passages for each query
   - Calculate retrieval accuracy (% of queries with answer in top-k)

2. **For DPR and ColBERT on BEIR**:
   - Apply trained models to unseen BEIR datasets
   - Calculate nDCG, Recall, and Precision metrics
   - Measure cross-domain generalization performance

3. **For DPR and ColBERT on OAG-QA**:
   - Evaluate topic-specific retrieval performance
   - Measure cross-topic generalization
   - Run batch evaluations across all 87 topics

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        direction TB
        Model["Trained Retriever"] --> CorpusEncode["Encode Corpus"]
        CorpusEncode --> Retrieval["Perform Retrieval"]
        Retrieval --> Metrics["Calculate Metrics"]
        
        subgraph "Metrics"
            TopKAccuracy["Top-k Accuracy"]
            nDCG["nDCG@k"]
            Recall["Recall@k"]
            Precision["Precision@k"]
        end
        
        Metrics --- TopKAccuracy
        Metrics --- nDCG
        Metrics --- Recall
        Metrics --- Precision
    end
    
    subgraph "Batch Evaluation"
        BatchScript["Batch Evaluation Script"] --> MultipleEval["Multiple Dataset/Topic Evaluations"]
        MultipleEval --> ResultCollection["Result Collection"]
        ResultCollection --> Analysis["Performance Analysis"]
    end
```

Sources: [PT-Retrieval/README.md:109-157](), [PT-Retrieval/README.md:180-191]()

## Calibration Analysis

PT-Retrieval includes tools for analyzing and improving the calibration of neural retrievers. Calibration refers to how well the model's confidence scores align with its actual performance.

### Calibration Methods

The system supports:
1. **ECE Calculation**: Expected Calibration Error measures the difference between predicted confidence and actual accuracy
2. **Calibration Curves**: Visual representation of the relationship between confidence and accuracy
3. **Domain-specific Calibration**: Analyzing calibration across different domains and topics

```mermaid
flowchart TD
    subgraph "Calibration Process"
        direction TB
        Model["Retrieval Model"] --> ConfidenceScores["Confidence Scores"]
        GroundTruth["Ground Truth Relevance"] --> EvalBins["Evaluation Bins"]
        ConfidenceScores --> EvalBins
        EvalBins --> ECE["Calculate ECE"]
        EvalBins --> CalibCurve["Generate Calibration Curve"]
        ECE --> Analysis["Calibration Analysis"]
        CalibCurve --> Analysis
    end
```

Sources: [PT-Retrieval/README.md:160-176]()

## Checkpoint Management

PT-Retrieval includes functionality for saving, loading, and sharing model checkpoints. Pre-trained checkpoints are available for both DPR and ColBERT with different training methods.

### Available Checkpoints

The system provides checkpoints for:
- P-tuning v2 trained DPR and ColBERT models
- Fine-tuned DPR and ColBERT models

These checkpoints can be used to reproduce experimental results or as starting points for new applications.

Sources: [PT-Retrieval/README.md:98-106]()

## Conclusion

The PT-Retrieval system extends the P-tuning v2 approach to neural retrieval models, enabling parameter-efficient tuning that improves generalization and calibration. By supporting multiple training methods, retrieval architectures, and datasets, the system provides a comprehensive framework for research and application of parameter-efficient techniques in the retrieval domain.

---

