<!-- source: DeepWiki mcp.deepwiki.com · repo prateeky2806/ties-merging · page 7 Evaluation Framework · fetched 2026-11-28 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/eval/EvaluationConfig.py](src/eval/EvaluationConfig.py)
- [src/eval/Evaluator.py](src/eval/Evaluator.py)
- [src/eval/Logger.py](src/eval/Logger.py)
- [src/eval/MultiEvaluationConfig.py](src/eval/MultiEvaluationConfig.py)
- [src/eval/Scorer.py](src/eval/Scorer.py)
- [src/eval/cache.py](src/eval/cache.py)
- [src/eval/evaluate.py](src/eval/evaluate.py)
- [src/eval/scores.py](src/eval/scores.py)
- [src/eval/utils.py](src/eval/utils.py)

</details>



## Purpose and Scope

The Evaluation Framework provides comprehensive infrastructure for evaluating model performance across multiple datasets, metrics, and configurations in the TIES-Merging system. This framework handles model inference, metric computation, result caching, and score processing to enable systematic evaluation of both individual models and merged models.

This document covers the evaluation pipeline, configuration management, metrics computation, and result processing. For information about the training system, see [Training System](#4.1). For details about model merging evaluation, see [Model Merging System](#4.2).

## System Architecture

The evaluation framework consists of several interconnected components that work together to provide flexible and efficient model evaluation capabilities.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        EC["EvaluationConfig<br/>Single Evaluation Settings"]
        MEC["MultiEvaluationConfig<br/>Multiple Config Management"]
    end
    
    subgraph "Evaluation Pipeline"
        EM["evaluate_model()<br/>Core Evaluation Logic"]
        EFC["evaluate_fromConfig()<br/>Config-based Evaluation"]
        EMC["evaluate_multipleConfigs()<br/>Batch Evaluation"]
    end
    
    subgraph "Processing Components"
        EV["Evaluator<br/>Orchestrates Scoring & Logging"]
        SC["Scorer<br/>Metrics Computation"]
        LG["Logger<br/>Prediction Persistence"]
    end
    
    subgraph "Caching System"
        CP["does_cachePredictionExist()<br/>Cache Validation"]
        GCP["getCached_predictions()<br/>Cache Retrieval"]
        CSF["computeScore_fromCache_perFile()<br/>Cache Processing"]
    end
    
    subgraph "Result Processing"
        SS["concatenate_scores()<br/>Score Aggregation"]
        SAS["get_averageScores()<br/>Statistical Processing"]
        SAR["saveResult_acrossDatasetMixture()<br/>Result Persistence"]
    end
    
    EC --> EFC
    MEC --> EMC
    EFC --> EM
    EMC --> EFC
    
    EM --> EV
    EV --> SC
    EV --> LG
    
    EM --> CP
    CP --> GCP
    GCP --> CSF
    
    EV --> SS
    SS --> SAS
    SAS --> SAR
    
    style EM fill:#e1f5fe
    style EV fill:#f3e5f5
    style CP fill:#fff3e0
```

**Sources**: [src/eval/EvaluationConfig.py:1-50](), [src/eval/MultiEvaluationConfig.py:1-59](), [src/eval/evaluate.py:25-252](), [src/eval/Evaluator.py:9-90](), [src/eval/cache.py:95-228](), [src/eval/scores.py:45-230]()

## Configuration System

The evaluation framework uses a hierarchical configuration system to manage evaluation parameters and support multiple evaluation scenarios.

### Configuration Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `EvaluationConfig` | Single evaluation configuration | Dataset, batch size, generation settings |
| `MultiEvaluationConfig` | Multiple configuration management | Parameter iteration, conditional values |

### EvaluationConfig Parameters

```mermaid
graph LR
    subgraph "Dataset Configuration"
        ID["inference_dataset<br/>Dataset Name"]
        S["split<br/>validation/test"]
        NS["num_val_samples<br/>Sample Limit"]
    end
    
    subgraph "Generation Settings"
        MGL["max_gen_len<br/>Generation Length"]
        EBS["eval_batch_size<br/>Batch Size"]
        ETI["eval_template_idx<br/>Template Selection"]
    end
    
    subgraph "Optimization Settings"
        LN["length_normalization<br/>Score Normalization"]
        BF16["use_bfloat16_during_eval<br/>Precision Mode"]
        WS["world_size<br/>Distributed Setup"]
    end
    
    subgraph "Output Configuration"
        PD["prediction_dir<br/>Output Directory"]
        SSTG["should_save_to_gcp<br/>Cloud Storage"]
        DRF["did_run_finish<br/>Completion Status"]
    end
    
    ID --> MGL
    S --> EBS
    NS --> ETI
    
    MGL --> LN
    EBS --> BF16
    ETI --> WS
    
    LN --> PD
    BF16 --> SSTG
    WS --> DRF
```

**Sources**: [src/eval/EvaluationConfig.py:17-36](), [src/eval/MultiEvaluationConfig.py:34-58]()

## Evaluation Pipeline

The evaluation pipeline orchestrates model inference, metric computation, and result processing through a series of coordinated functions.

### Pipeline Flow

```mermaid
graph TD
    subgraph "Input Processing"
        DR["get_datasetReader()<br/>Dataset Loading"]
        PD["PytorchDataset<br/>Data Preparation"]
        BT["Batcher<br/>Batch Creation"]
    end
    
    subgraph "Cache Management"
        CC["does_cachePredictionExist()<br/>Cache Check"]
        GC["getCached_predictions()<br/>Cache Retrieval"]
    end
    
    subgraph "Model Inference"
        MI["model.predict_mulChoice()<br/>Multiple Choice"]
        MG["model.generate()<br/>Text Generation"]
    end
    
    subgraph "Evaluation Processing"
        PBE["prepare_batchOfEvalInfo()<br/>Batch Preparation"]
        EVB["evaluator.add_batch()<br/>Batch Processing"]
        GR["evaluator.get_result()<br/>Result Extraction"]
    end
    
    DR --> PD
    PD --> BT
    BT --> CC
    
    CC -->|"Cache Miss"| MI
    CC -->|"Cache Hit"| GC
    
    MI --> PBE
    MG --> PBE
    PBE --> EVB
    EVB --> GR
    
    GC --> GR
    
    style MI fill:#e1f5fe
    style MG fill:#e1f5fe
    style EVB fill:#f3e5f5
```

**Sources**: [src/eval/evaluate.py:25-149](), [src/eval/evaluate.py:151-217](), [src/eval/utils.py:6-18]()

### Distributed Evaluation Support

The framework supports distributed evaluation across multiple GPUs through PyTorch's distributed utilities:

- **Batch Distribution**: Batches are processed across multiple nodes
- **Result Gathering**: Results are collected using `dist.gather_object()` [src/eval/evaluate.py:133-137]()
- **Node Coordination**: Only node zero handles file I/O and caching [src/eval/evaluate.py:44-71]()

**Sources**: [src/eval/evaluate.py:130-148]()

## Metrics and Scoring

The scoring system provides flexible metric computation with support for accuracy and SQuAD metrics.

### Scorer Implementation

```mermaid
graph LR
    subgraph "Metric Types"
        AM["accuracy_metric<br/>HuggingFace Accuracy"]
        SM["squad_metric<br/>HuggingFace SQuAD"]
    end
    
    subgraph "Input Processing"
        PC["predicted_choice<br/>Model Predictions"]
        LBL["lbl<br/>Ground Truth Labels"]
        PT["prediction_text<br/>Generated Text"]
        ANS["answers<br/>Reference Answers"]
    end
    
    subgraph "Score Computation"
        AC["accuracy.compute()<br/>Accuracy Calculation"]
        SC["squad.compute()<br/>F1 & Exact Match"]
        AVG["get_average()<br/>Average Score"]
    end
    
    PC --> AM
    LBL --> AM
    AM --> AC
    
    PT --> SM
    ANS --> SM
    SM --> SC
    
    AC --> AVG
    SC --> AVG
```

**Sources**: [src/eval/Scorer.py:6-70]()

### Metric Configuration

The `Scorer` class dynamically loads metrics based on the dataset requirements:

- **Accuracy Metric**: Used for multiple-choice tasks [src/eval/Scorer.py:11-13]()
- **SQuAD Metric**: Used for reading comprehension tasks [src/eval/Scorer.py:15-17]()
- **Score Scaling**: SQuAD scores are normalized to 0-1 range [src/eval/Scorer.py:60-63]()

**Sources**: [src/eval/Scorer.py:8-18](), [src/eval/Scorer.py:51-70]()

## Caching System

The caching system prevents redundant evaluations by storing and reusing prediction results when evaluation configurations match.

### Cache Management Flow

```mermaid
graph TD
    subgraph "Cache Validation"
        CEC["canUse_cachedEvaluationConfig()<br/>Config Comparison"]
        KMM["keys_mustMatch<br/>Critical Parameters"]
        DRF["did_run_finish<br/>Completion Check"]
    end
    
    subgraph "Cache Operations"
        DCE["does_cachePredictionExist()<br/>Cache Discovery"]
        GCP["getCached_predictions()<br/>Result Retrieval"]
        CSF["computeScore_fromCache_perFile()<br/>Score Recomputation"]
    end
    
    subgraph "Score Transformation"
        ALF["compute_avgLogProb_fromSumLogProb()<br/>Length Normalization"]
        SLF["compute_sumLogProb_fromAvgLogProb()<br/>Sum Conversion"]
        IF["identity_fn<br/>No Transformation"]
    end
    
    DCE --> CEC
    CEC --> KMM
    CEC --> DRF
    
    DCE -->|"Cache Found"| GCP
    GCP --> CSF
    
    CSF --> ALF
    CSF --> SLF
    CSF --> IF
    
    style DCE fill:#fff3e0
    style GCP fill:#fff3e0
    style CSF fill:#fff3e0
```

**Sources**: [src/eval/cache.py:95-140](), [src/eval/cache.py:142-181](), [src/eval/cache.py:183-228]()

### Cache Key Matching

Critical parameters that must match for cache reuse:

| Parameter | Purpose | Impact |
|-----------|---------|--------|
| `use_bfloat16_during_eval` | Precision mode | Affects numerical precision |
| `max_gen_len` | Generation length | Changes output content |
| `few_shot_random_seed` | Sampling seed | Affects data selection |

**Sources**: [src/eval/evaluate.py:52-56](), [src/eval/cache.py:159-162]()

## Result Processing

The result processing system aggregates scores across multiple configurations and datasets, providing statistical analysis and formatted output.

### Score Aggregation Functions

```mermaid
graph LR
    subgraph "Individual Scores"
        MCS["multiple_configAndScores<br/>Config-Score Pairs"]
        CS["concatenate_scores()<br/>Score Dictionary"]
    end
    
    subgraph "Statistical Processing"
        GAS["get_averageScores()<br/>Mean Calculation"]
        GSA["get_summaryOfScores_acrossPrompts()<br/>Summary Statistics"]
        ES["extact_score()<br/>Single Score Extraction"]
    end
    
    subgraph "Output Formatting"
        SRA["saveResult_acrossLabels()<br/>Label-based Output"]
        SRD["saveResult_acrossDatasetMixture()<br/>Dataset Mixture Output"]
        SAS["save_allScores()<br/>Complete Results"]
    end
    
    MCS --> CS
    CS --> GAS
    CS --> GSA
    CS --> ES
    
    GAS --> SRA
    GSA --> SRD
    ES --> SAS
    
    style CS fill:#f3e5f5
    style GAS fill:#f3e5f5
    style GSA fill:#f3e5f5
```

**Sources**: [src/eval/scores.py:45-88](), [src/eval/scores.py:91-106](), [src/eval/scores.py:122-142](), [src/eval/scores.py:173-230]()

### Multi-Configuration Evaluation

The `MultiEvaluationConfig` class enables systematic evaluation across parameter combinations:

- **Field Iteration**: Automatically generates configurations for specified parameter ranges [src/eval/MultiEvaluationConfig.py:34-46]()
- **Conditional Values**: Supports dependent parameter relationships [src/eval/MultiEvaluationConfig.py:47-48]()
- **Config Generation**: Creates individual `EvaluationConfig` instances [src/eval/MultiEvaluationConfig.py:49-58]()

**Sources**: [src/eval/MultiEvaluationConfig.py:6-59](), [src/eval/evaluate.py:220-252]()

## Integration with Other Systems

The evaluation framework integrates closely with other TIES-Merging components to provide comprehensive model assessment capabilities.

### System Interfaces

| Interface | Component | Integration Point |
|-----------|-----------|-------------------|
| Data Pipeline | `Batcher`, `PytorchDataset` | Dataset preparation and batching |
| Model System | `model.predict_mulChoice()`, `model.generate()` | Model inference calls |
| Training System | Checkpoint loading | Model state restoration |
| Merging System | Merged model evaluation | Post-merge assessment |

### Evaluation Entry Points

The framework provides multiple entry points for different evaluation scenarios:

- **Single Config**: `evaluate_fromConfig()` for individual evaluations [src/eval/evaluate.py:151-217]()
- **Multiple Configs**: `evaluate_multipleConfigs()` for batch evaluations [src/eval/evaluate.py:220-252]()  
- **Direct Model**: `evaluate_model()` for low-level evaluation [src/eval/evaluate.py:25-149]()

**Sources**: [src/eval/evaluate.py:151-252]()

The evaluation framework serves as the primary mechanism for assessing model performance throughout the TIES-Merging workflow, from individual model training through final merged model validation.

---

