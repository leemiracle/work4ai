<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 6 Meta-Learning · fetched 2026-11-24 -->

# Meta-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/mdn.py](layers/mdn.py)
- [layers/mdn_test.py](layers/mdn_test.py)
- [layers/spatial_softmax_test.py](layers/spatial_softmax_test.py)
- [layers/tec_test.py](layers/tec_test.py)
- [layers/vision_layers.py](layers/vision_layers.py)
- [meta_learning/maml_model_test.py](meta_learning/maml_model_test.py)
- [meta_learning/meta_policies.py](meta_learning/meta_policies.py)
- [meta_learning/meta_tf_models.py](meta_learning/meta_tf_models.py)
- [meta_learning/meta_tfdata.py](meta_learning/meta_tfdata.py)
- [meta_learning/preprocessors.py](meta_learning/preprocessors.py)
- [meta_learning/preprocessors_test.py](meta_learning/preprocessors_test.py)

</details>



This document covers the meta-learning capabilities within the Tensor2Robot framework, including Model-Agnostic Meta-Learning (MAML), task adaptation mechanisms, and few-shot learning systems. Meta-learning enables models to quickly adapt to new tasks with minimal training data by learning how to learn from prior experience.

For information about the core MAML implementation details, see [MAML Framework](#6.1). For meta-learning policy implementations, see [Meta-Learning Policies](#6.2). For data processing specifics, see [Meta-Learning Data Processing](#6.3). For task-embedded control networks, see [Task-Embedded Control (TEC)](#6.4).

## Architecture Overview

The meta-learning system in T2R extends the core framework to support few-shot learning and rapid task adaptation. The system transforms standard T2R models into meta-learning variants by wrapping them with specialized preprocessors, data pipelines, and model abstractions.

### Meta-Learning System Architecture

```mermaid
graph TB
    subgraph "Meta-Learning Extensions"
        MetaPreprocessor["MetaPreprocessor<br/>Wraps base preprocessor"]
        MAMLPreprocessorV2["MAMLPreprocessorV2<br/>MAML-specific preprocessing"]
        FixedLenMetaExamplePreprocessor["FixedLenMetaExamplePreprocessor<br/>Fixed-length episode processing"]
        
        MetaPreprocessor --> MAMLPreprocessorV2
        MetaPreprocessor --> FixedLenMetaExamplePreprocessor
    end
    
    subgraph "Meta-Learning Models"
        MetalearningModel["MetalearningModel<br/>Base meta-learning model"]
        MAMLModel["MAMLModel<br/>MAML implementation"]
        
        MetalearningModel --> MAMLModel
    end
    
    subgraph "Meta-Data Pipeline"
        parallel_read["parallel_read<br/>Multi-task data loading"]
        split_train_val["split_train_val<br/>Train/val splitting"]
        flatten_batch_examples["flatten_batch_examples<br/>Batch flattening"]
        unflatten_batch_examples["unflatten_batch_examples<br/>Batch unflattening"]
        
        parallel_read --> split_train_val
        split_train_val --> flatten_batch_examples
        flatten_batch_examples --> unflatten_batch_examples
    end
    
    subgraph "Meta-Learning Policies"
        MetaLearningPolicy["MetaLearningPolicy<br/>Base policy interface"]
        MAMLCEMPolicy["MAMLCEMPolicy<br/>CEM with MAML adaptation"]
        MAMLRegressionPolicy["MAMLRegressionPolicy<br/>Regression with MAML adaptation"]
        
        MetaLearningPolicy --> MAMLCEMPolicy
        MetaLearningPolicy --> MAMLRegressionPolicy
    end
    
    subgraph "Core T2R Framework"
        AbstractT2RModel["AbstractT2RModel<br/>Base T2R model"]
        AbstractPreprocessor["AbstractPreprocessor<br/>Base preprocessor"]
        Policy["Policy<br/>Base policy"]
    end
    
    MetaPreprocessor --> AbstractPreprocessor
    MetalearningModel --> AbstractT2RModel
    MetaLearningPolicy --> Policy
    
    MAMLModel --> MetaPreprocessor
    MAMLCEMPolicy --> parallel_read
    MAMLRegressionPolicy --> parallel_read
    
    style MetalearningModel fill:#e1f5fe
    style MAMLModel fill:#f3e5f5
    style MetaPreprocessor fill:#fff3e0
    style parallel_read fill:#e8f5e8
```

Sources: [meta_learning/meta_tf_models.py:239-321](), [meta_learning/preprocessors.py:84-131](), [meta_learning/meta_tfdata.py:31-128](), [meta_learning/meta_policies.py:26-37]()

## Core Concepts

### Meta-Learning Task Structure

Meta-learning in T2R operates on the concept of tasks, where each task consists of support (conditioning) examples and query (inference) examples. The system learns to quickly adapt to new tasks by using the support examples to condition the model before making predictions on query examples.

```mermaid
graph LR
    subgraph "Task Structure"
        Task["Task<br/>Collection of episodes"]
        
        subgraph "Support Set"
            ConditionFeatures["condition.features<br/>Conditioning inputs"]
            ConditionLabels["condition.labels<br/>Conditioning targets"]
        end
        
        subgraph "Query Set"
            InferenceFeatures["inference.features<br/>Query inputs"]
            InferenceLabels["inference.labels<br/>Query targets"]
        end
        
        Task --> ConditionFeatures
        Task --> ConditionLabels
        Task --> InferenceFeatures
        Task --> InferenceLabels
    end
    
    subgraph "Meta-Learning Process"
        Adaptation["Adaptation Phase<br/>Learn from support set"]
        Evaluation["Evaluation Phase<br/>Test on query set"]
        
        ConditionFeatures --> Adaptation
        ConditionLabels --> Adaptation
        Adaptation --> Evaluation
        InferenceFeatures --> Evaluation
        InferenceLabels --> Evaluation
    end
```

Sources: [meta_learning/preprocessors.py:34-67](), [meta_learning/meta_tf_models.py:61-118]()

### TensorSpec Structure for Meta-Learning

The meta-learning system extends T2R's `TensorSpec` system to handle hierarchical task structures. The `create_maml_feature_spec` and `create_maml_label_spec` functions transform standard specifications into meta-learning variants.

```mermaid
graph TB
    subgraph "Standard TensorSpec"
        FeatureSpec["feature_spec<br/>Standard features"]
        LabelSpec["label_spec<br/>Standard labels"]
    end
    
    subgraph "Meta TensorSpec Structure"
        MetaFeatureSpec["meta_feature_spec<br/>Hierarchical structure"]
        
        subgraph "Condition Branch"
            ConditionSpec["condition_spec<br/>TensorSpecStruct"]
            ConditionFeatures["condition.features<br/>Conditioning inputs"]
            ConditionLabels["condition.labels<br/>Conditioning targets"]
            
            ConditionSpec --> ConditionFeatures
            ConditionSpec --> ConditionLabels
        end
        
        subgraph "Inference Branch"
            InferenceSpec["inference_spec<br/>TensorSpecStruct"]
            InferenceFeatures["inference.features<br/>Query inputs"]
            
            InferenceSpec --> InferenceFeatures
        end
        
        MetaFeatureSpec --> ConditionSpec
        MetaFeatureSpec --> InferenceSpec
    end
    
    subgraph "Meta Label Spec"
        MetaLabelSpec["meta_label_spec<br/>Flattened query labels"]
    end
    
    FeatureSpec --> MetaFeatureSpec
    LabelSpec --> MetaFeatureSpec
    LabelSpec --> MetaLabelSpec
```

Sources: [meta_learning/preprocessors.py:34-81](), [meta_learning/meta_tf_models.py:61-118]()

## Data Flow Architecture

### Meta-Learning Data Pipeline

The meta-learning data pipeline transforms standard T2R data into the format required for few-shot learning algorithms. The pipeline handles batching, episode grouping, and train/validation splitting.

```mermaid
flowchart TD
    subgraph "Input Data"
        FilePatterns["file_patterns<br/>Task-specific files"]
        ParseFn["parse_fn<br/>TFExample parsing"]
    end
    
    subgraph "parallel_read Processing"
        ShuffleFiles["shuffle_filenames<br/>Random task sampling"]
        TaskBatching["Task Batching<br/>num_train + num_val samples"]
        FilterFn["filter_fn<br/>Optional data filtering"]
        Interleave["interleave<br/>Multi-task sampling"]
    end
    
    subgraph "Meta-Structure Creation"
        MetaMapFn["create_meta_map_fn<br/>Split into condition/inference"]
        BatchVerify["_verify_batch_size<br/>Validate batch dimensions"]
        SplitCondition["_split_batch_into_condition<br/>Extract conditioning data"]
        SplitInference["_split_batch_into_inference<br/>Extract query data"]
    end
    
    subgraph "Meta-Preprocessing"
        FlattenBatch["flatten_batch_examples<br/>Merge task/sample dims"]
        BasePreprocess["base_preprocessor.preprocess<br/>Apply base preprocessing"]
        UnflattenBatch["unflatten_batch_examples<br/>Restore task/sample dims"]
    end
    
    FilePatterns --> ShuffleFiles
    ParseFn --> TaskBatching
    ShuffleFiles --> TaskBatching
    TaskBatching --> FilterFn
    FilterFn --> Interleave
    
    Interleave --> MetaMapFn
    MetaMapFn --> BatchVerify
    BatchVerify --> SplitCondition
    BatchVerify --> SplitInference
    
    SplitCondition --> FlattenBatch
    SplitInference --> FlattenBatch
    FlattenBatch --> BasePreprocess
    BasePreprocess --> UnflattenBatch
```

Sources: [meta_learning/meta_tfdata.py:32-128](), [meta_learning/preprocessors.py:132-232](), [meta_learning/meta_tf_models.py:195-236]()

## Integration with T2R Framework

### Model Integration

Meta-learning models integrate with the T2R framework by extending `AbstractT2RModel` and wrapping existing models with meta-learning capabilities.

```mermaid
graph TB
    subgraph "T2R Core Integration"
        AbstractT2RModel["AbstractT2RModel<br/>Base T2R model interface"]
        BaseModel["base_model<br/>Wrapped T2R model"]
        
        subgraph "Meta-Learning Model Wrapper"
            MetalearningModel["MetalearningModel<br/>Base meta-learning wrapper"]
            MAMLModel["MAMLModel<br/>MAML implementation"]
            
            MetalearningModel --> MAMLModel
        end
        
        AbstractT2RModel --> MetalearningModel
        BaseModel --> MetalearningModel
    end
    
    subgraph "Preprocessor Integration"
        AbstractPreprocessor["AbstractPreprocessor<br/>Base preprocessor"]
        BasePreprocessor["base_preprocessor<br/>Wrapped preprocessor"]
        
        subgraph "Meta-Learning Preprocessor"
            MetaPreprocessor["MetaPreprocessor<br/>Base meta preprocessor"]
            MAMLPreprocessorV2["MAMLPreprocessorV2<br/>MAML preprocessor"]
            
            MetaPreprocessor --> MAMLPreprocessorV2
        end
        
        AbstractPreprocessor --> MetaPreprocessor
        BasePreprocessor --> MetaPreprocessor
    end
    
    subgraph "Specification Flow"
        GetFeatureSpec["get_feature_specification<br/>Meta feature specs"]
        GetLabelSpec["get_label_specification<br/>Meta label specs"]
        CreateMetaSpec["_create_meta_spec<br/>TrainValPair creation"]
        
        GetFeatureSpec --> CreateMetaSpec
        GetLabelSpec --> CreateMetaSpec
    end
    
    MetalearningModel --> MetaPreprocessor
    MAMLModel --> MAMLPreprocessorV2
    MetalearningModel --> GetFeatureSpec
    MetalearningModel --> GetLabelSpec
```

Sources: [meta_learning/meta_tf_models.py:239-321](), [meta_learning/preprocessors.py:84-131](), [meta_learning/meta_tf_models.py:61-118]()

### Policy Integration

Meta-learning policies extend the standard T2R policy interface to support task adaptation and few-shot learning scenarios.

| Policy Class | Base Policy | Meta-Learning Feature | Use Case |
|--------------|-------------|---------------------|----------|
| `MAMLCEMPolicy` | `CEMPolicy` | MAML gradient adaptation | Cross-entropy method with fast adaptation |
| `MAMLRegressionPolicy` | `RegressionPolicy` | MAML adaptation with regression | Direct action prediction with adaptation |
| `FixedLengthSequentialRegressionPolicy` | `RegressionPolicy` | Sequential episode processing | Fixed-length temporal sequences |
| `ScheduledExplorationMAMLRegressionPolicy` | `ScheduledExplorationRegressionPolicy` | MAML with scheduled exploration | Exploration with fast adaptation |

Sources: [meta_learning/meta_policies.py:40-202]()

## Key Components Summary

### Data Processing Components

- **`parallel_read`**: Multi-task data loading with train/val splitting per task
- **`flatten_batch_examples`** / **`unflatten_batch_examples`**: Batch dimension management for meta-learning
- **`create_meta_map_fn`**: Creates mapping functions for condition/inference data splitting
- **`stack_intra_task_episodes`**: Stacks episodes within tasks for fixed-length processing

### Model Components

- **`MetalearningModel`**: Base class for meta-learning models that wrap standard T2R models
- **`MAMLModel`**: MAML implementation with gradient-based adaptation
- **`MetaPreprocessor`**: Base preprocessor that creates TrainValPair structures
- **`MAMLPreprocessorV2`**: MAML-specific preprocessing with condition/inference splitting

### Policy Components

- **`MetaLearningPolicy`**: Abstract base class with `adapt()` and `reset_task()` methods
- **`MAMLCEMPolicy`**: Combines MAML adaptation with cross-entropy method optimization
- **`MAMLRegressionPolicy`**: Direct regression policy with MAML adaptation capabilities

Sources: [meta_learning/meta_tfdata.py:32-282](), [meta_learning/meta_tf_models.py:239-321](), [meta_learning/preprocessors.py:84-414](), [meta_learning/meta_policies.py:26-202]()

---

