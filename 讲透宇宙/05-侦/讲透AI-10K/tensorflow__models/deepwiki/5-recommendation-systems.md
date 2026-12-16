<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/models · page 5 Recommendation Systems · fetched 2026-11-19 -->

# Recommendation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/recommendation/constants.py](official/recommendation/constants.py)
- [official/recommendation/data_pipeline.py](official/recommendation/data_pipeline.py)
- [official/recommendation/data_preprocessing.py](official/recommendation/data_preprocessing.py)
- [official/recommendation/data_test.py](official/recommendation/data_test.py)
- [official/recommendation/ncf_common.py](official/recommendation/ncf_common.py)
- [official/recommendation/ncf_input_pipeline.py](official/recommendation/ncf_input_pipeline.py)
- [official/recommendation/ncf_keras_main.py](official/recommendation/ncf_keras_main.py)
- [official/recommendation/ncf_test.py](official/recommendation/ncf_test.py)
- [official/recommendation/neumf_model.py](official/recommendation/neumf_model.py)
- [official/recommendation/popen_helper.py](official/recommendation/popen_helper.py)
- [official/recommendation/run.sh](official/recommendation/run.sh)
- [official/recommendation/stat_utils.py](official/recommendation/stat_utils.py)
- [official/utils/flags/_base.py](official/utils/flags/_base.py)
- [official/utils/flags/_performance.py](official/utils/flags/_performance.py)
- [official/utils/flags/core.py](official/utils/flags/core.py)
- [official/utils/flags/flags_test.py](official/utils/flags/flags_test.py)
- [official/utils/testing/integration.py](official/utils/testing/integration.py)

</details>



The recommendation systems in TensorFlow Model Garden implement two primary approaches: collaborative filtering through Neural Collaborative Filtering (NCF) and ranking models for large-scale click-through rate prediction. These implementations support production-scale training on MovieLens and Criteo datasets with distributed training on TPUs and GPUs.

For detailed NCF implementation, see [Neural Collaborative Filtering](#5.1). For ranking models, see [Ranking Models](#5.2). For the underlying training infrastructure, see [Core Training Framework](#2).

## System Organization

The recommendation systems are organized into two main subsystems based on the problem type:

```mermaid
graph TB
    RecommendationSystems["official/recommendation/"]
    
    subgraph NCFSystem["NCF System<br/>(Collaborative Filtering)"]
        NCFMain["ncf_keras_main.py<br/>Training Entry Point"]
        NCFModel["neumf_model.py<br/>NeuMF Architecture"]
        NCFData["Data Pipeline<br/>MovieLens Support"]
    end
    
    subgraph RankingSystem["Ranking Models<br/>(CTR Prediction)"]
        RankingNote["DLRM, DCN v2<br/>(Separate Implementation)"]
    end
    
    subgraph SharedInfra["Shared Infrastructure"]
        DataPreprocessing["data_preprocessing.py<br/>Dataset Processing"]
        DataPipeline["data_pipeline.py<br/>Async Data Constructor"]
        Constants["constants.py<br/>Configuration Values"]
        Common["ncf_common.py<br/>Common Utilities"]
    end
    
    RecommendationSystems --> NCFSystem
    RecommendationSystems --> RankingSystem
    RecommendationSystems --> SharedInfra
    
    NCFSystem --> SharedInfra
```

**Recommendation System Organization**

The codebase distinguishes between:
- **NCF System**: User-item collaborative filtering with implicit feedback (importance: 242.56)
- **Ranking Models**: Large-scale CTR prediction with explicit features (importance: 113.92)
- **Shared Infrastructure**: Common data processing and utilities used by both systems

Sources: [official/recommendation/ncf_keras_main.py:1-19](), [official/recommendation/data_pipeline.py:1-56](), [official/recommendation/constants.py:1-80]()

## NCF Collaborative Filtering System

The NCF system implements Neural Collaborative Filtering for implicit feedback recommendation using the MovieLens dataset. The implementation combines Generalized Matrix Factorization (GMF) with Multi-Layer Perceptrons (MLP) in the NeuMF model.

### Code Organization

```mermaid
graph LR
    subgraph TrainingEntry["Training Entry Points"]
        NCFKerasMain["ncf_keras_main.py<br/>run_ncf()"]
        KerasUseCtl["--keras_use_ctl flag"]
    end
    
    subgraph ModelDef["Model Definition"]
        NeuMFModel["neumf_model.py<br/>construct_model()"]
        GMFComponent["GMF: Element-wise Product"]
        MLPComponent["MLP: Deep Network"]
    end
    
    subgraph DataFlow["Data Pipeline"]
        NCFInput["ncf_input_pipeline.py<br/>create_ncf_input_data()"]
        ProducerMode["Data Producer Mode"]
        TFRecordMode["TF Record Mode"]
    end
    
    NCFKerasMain --> NeuMFModel
    NCFKerasMain --> NCFInput
    NCFInput --> ProducerMode
    NCFInput --> TFRecordMode
    NeuMFModel --> GMFComponent
    NeuMFModel --> MLPComponent
    KerasUseCtl --> NCFKerasMain
```

**NCF System Code Structure**

Key entry points and components:
- `ncf_keras_main.run_ncf()`: Main training function coordinating model, data, and training loop
- `neumf_model.construct_model()`: Builds the NeuMF architecture combining GMF and MLP
- `ncf_input_pipeline.create_ncf_input_data()`: Creates training and evaluation datasets
- `--keras_use_ctl` flag: Switches between standard Keras training and custom training loop

Sources: [official/recommendation/ncf_keras_main.py:207-346](), [official/recommendation/neumf_model.py:138-242](), [official/recommendation/ncf_input_pipeline.py:114-184]()

### Training Modes

The NCF system supports two training approaches:

| Mode | Implementation | Use Case |
|------|---------------|----------|
| Standard Keras | `model.fit()` with custom layers | GPU training, standard workflow |
| Custom Training Loop | `run_ncf_custom_training()` | TPU training, advanced optimization |

The custom training loop is required for TPU training and provides explicit control over gradient computation, loss scaling, and metric calculation.

Sources: [official/recommendation/ncf_keras_main.py:291-346](), [official/recommendation/ncf_keras_main.py:349-518]()

### Model Architecture

The NeuMF model in `neumf_model.py` combines two approaches for learning user-item interactions:

```mermaid
graph TD
    UserInput["User IDs"]
    ItemInput["Item IDs"]
    
    SharedEmbedding["Combined Embedding<br/>Embedding Layer"]
    
    subgraph GMFPath["GMF Path"]
        GMFUserLatent["mf_slice_fn<br/>User MF Embedding"]
        GMFItemLatent["mf_slice_fn<br/>Item MF Embedding"]
        ElementWise["Element-wise Multiply"]
    end
    
    subgraph MLPPath["MLP Path"]
        MLPUserLatent["mlp_slice_fn<br/>User MLP Embedding"]
        MLPItemLatent["mlp_slice_fn<br/>Item MLP Embedding"]
        MLPConcat["Concatenate"]
        DenseLayers["Dense Layers<br/>ReLU Activation"]
    end
    
    FusionLayer["Concatenate<br/>GMF + MLP"]
    PredictionLayer["Dense(1)<br/>Rating Prediction"]
    
    UserInput --> SharedEmbedding
    ItemInput --> SharedEmbedding
    SharedEmbedding --> GMFUserLatent
    SharedEmbedding --> GMFItemLatent
    SharedEmbedding --> MLPUserLatent
    SharedEmbedding --> MLPItemLatent
    
    GMFUserLatent --> ElementWise
    GMFItemLatent --> ElementWise
    MLPUserLatent --> MLPConcat
    MLPItemLatent --> MLPConcat
    MLPConcat --> DenseLayers
    
    ElementWise --> FusionLayer
    DenseLayers --> FusionLayer
    FusionLayer --> PredictionLayer
```

**NeuMF Architecture: GMF and MLP Fusion**

The architecture implements:
- **Shared Embedding Table**: Single embedding per user/item sliced into GMF and MLP portions for efficiency
- **GMF Component**: Linear interaction through element-wise product of latent factors
- **MLP Component**: Non-linear interaction through deep neural network with configurable layers
- **Fusion Layer**: Concatenation of GMF and MLP representations before final prediction

Sources: [official/recommendation/neumf_model.py:138-242](), [official/recommendation/neumf_model.py:168-227]()

### Evaluation Metrics

NCF uses specialized ranking metrics for implicit feedback evaluation:

```mermaid
graph LR
    subgraph EvalProtocol["Evaluation Protocol"]
        TestItem["1 Positive Item<br/>(User's held-out item)"]
        NegItems["999 Negative Items<br/>(Random sampling)"]
        RankList["Ranked List<br/>1000 items total"]
    end
    
    subgraph MetricCalc["Metric Calculation"]
        TopK["Top-K = 10"]
        HitRate["Hit Rate<br/>Item in top-10?"]
        NDCG["NDCG<br/>Position-weighted score"]
    end
    
    subgraph Implementation["Implementation"]
        ComputeMetrics["compute_top_k_and_ndcg()"]
        DupHandling["Duplicate Masking<br/>match_mlperf flag"]
        MetricWeights["metric_weights<br/>Exclude padding"]
    end
    
    TestItem --> RankList
    NegItems --> RankList
    RankList --> TopK
    TopK --> HitRate
    TopK --> NDCG
    
    HitRate --> ComputeMetrics
    NDCG --> ComputeMetrics
    ComputeMetrics --> DupHandling
    ComputeMetrics --> MetricWeights
```

**NCF Evaluation Metrics Pipeline**

The evaluation follows the standard NCF protocol:
- **Test Set Construction**: Each user has 1 positive item and 999 negative items
- **Hit Rate (HR)**: Binary metric indicating if positive item appears in top-K (K=10)
- **NDCG**: Normalized Discounted Cumulative Gain accounting for position in ranking
- **Duplicate Handling**: `match_mlperf` flag enables MLPerf-compliant duplicate masking

Sources: [official/recommendation/neumf_model.py:275-386](), [official/recommendation/neumf_model.py:389-443](), [official/recommendation/constants.py:44-57]()

## Ranking Models System

The ranking models system implements large-scale CTR (click-through rate) prediction models for recommendation scenarios. This includes implementations of DLRM (Deep Learning Recommendation Model) and DCN v2 (Deep & Cross Network v2), though detailed implementation files are not shown in the current file listing.

### Ranking vs. Collaborative Filtering

The two recommendation approaches serve different use cases:

| Aspect | NCF (Collaborative Filtering) | Ranking Models (CTR Prediction) |
|--------|------------------------------|--------------------------------|
| **Input** | User-item pairs (implicit feedback) | Dense/sparse feature vectors |
| **Output** | Rating prediction | Click probability |
| **Dataset** | MovieLens (user-item interactions) | Criteo (ads with features) |
| **Model Size** | Moderate embeddings | Large-scale embedding tables |
| **Training** | Negative sampling required | Direct binary classification |
| **Hardware** | GPU/TPU with standard pipeline | TPU with embedding specialization |

### Ranking Model Components

While detailed files are not provided, ranking models typically include:

- **DLRM Architecture**: Explicit feature interactions through cross products
- **DCN v2 Architecture**: Cross networks for automatic feature crossing
- **TPU Embedding Layers**: Specialized hardware support for large embedding tables
- **Criteo Preprocessing**: Apache Beam pipelines for vocabulary generation and data sharding
- **Distribution Strategy**: Multi-host training with parameter server or all-reduce

For detailed ranking model implementation, see [Ranking Models](#5.2).

## Shared Data Infrastructure

The recommendation systems share common data processing infrastructure across both NCF and ranking models.

### Data Preprocessing Pipeline

The `data_preprocessing.py` module provides the foundation for dataset processing:

```mermaid
graph TD
    RawData["Raw Dataset<br/>CSV/Text Files"]
    
    subgraph Preprocessing["data_preprocessing.py"]
        ReadDF["read_dataframe()<br/>Load and filter data"]
        FilterUsers["User Filtering<br/>MIN_NUM_RATINGS = 20"]
        ZeroIndex["ID Remapping<br/>user_map, item_map"]
        SortData["Temporal Sorting<br/>User + Timestamp"]
    end
    
    subgraph Caching["Caching Layer"]
        CachePath["RAW_CACHE_FILE"]
        FilterIndexSort["_filter_index_sort()<br/>Pickle serialization"]
        CacheValidation["Cache Validation<br/>Key checks"]
    end
    
    subgraph Output["Processed Data"]
        TrainUsers["TRAIN_USER_KEY<br/>Training users"]
        TrainItems["TRAIN_ITEM_KEY<br/>Training items"]
        EvalUsers["EVAL_USER_KEY<br/>Evaluation users"]
        EvalItems["EVAL_ITEM_KEY<br/>Evaluation items"]
    end
    
    RawData --> ReadDF
    ReadDF --> FilterUsers
    FilterUsers --> ZeroIndex
    ZeroIndex --> SortData
    SortData --> FilterIndexSort
    FilterIndexSort --> CachePath
    FilterIndexSort --> TrainUsers
    FilterIndexSort --> TrainItems
    FilterIndexSort --> EvalUsers
    FilterIndexSort --> EvalItems
```

**Data Preprocessing Architecture**

Key preprocessing steps:
1. **`read_dataframe()`**: Loads raw CSV and filters users with insufficient interactions (< 20 ratings)
2. **ID Remapping**: Creates zero-indexed mappings stored in `USER_MAP` and `ITEM_MAP` constants
3. **Temporal Sorting**: Sorts by user and timestamp to enable proper train/test splitting
4. **Caching**: Serializes processed data to `RAW_CACHE_FILE` with validation checks

Sources: [official/recommendation/data_preprocessing.py:43-115](), [official/recommendation/data_preprocessing.py:118-199](), [official/recommendation/constants.py:27-38]()

### Asynchronous Data Construction

The `data_pipeline.py` implements producer-consumer pattern for efficient data generation:

```mermaid
graph TB
    subgraph ThreadingModel["Threading Model"]
        MainThread["Main Thread<br/>Training Loop"]
        ProducerThread["BaseDataConstructor<br/>Producer Thread"]
        DataQueue["Queue/File Stream<br/>Data Buffer"]
    end
    
    subgraph DatasetManager["DatasetManager"]
        StreamMode["stream_files=True<br/>TFRecord Files"]
        MemoryMode["stream_files=False<br/>In-memory Queue"]
        Serialize["serialize()<br/>TFRecord creation"]
        Deserialize["deserialize()<br/>Batch reconstruction"]
    end
    
    subgraph BatchConstruction["Batch Construction"]
        TrainBatch["_get_training_batch()<br/>Positive + Negatives"]
        EvalBatch["_get_eval_batch()<br/>1 + 999 items"]
        NegativeSampling["lookup_negative_items()<br/>Random sampling"]
        PaddingMasking["Padding and Masking<br/>VALID_POINT_MASK"]
    end
    
    ProducerThread --> TrainBatch
    ProducerThread --> EvalBatch
    TrainBatch --> NegativeSampling
    TrainBatch --> PaddingMasking
    EvalBatch --> PaddingMasking
    
    TrainBatch --> DataQueue
    EvalBatch --> DataQueue
    DataQueue --> MainThread
    
    DataQueue --> StreamMode
    DataQueue --> MemoryMode
    StreamMode --> Serialize
    MemoryMode --> Deserialize
```

**Asynchronous Data Pipeline Threading Model**

The data pipeline implements several key patterns:

- **`BaseDataConstructor`**: Thread subclass that runs data generation asynchronously
- **`DatasetManager`**: Handles storage (memory queue vs. TFRecord files) and serialization
- **Streaming Modes**:
  - `stream_files=False`: In-memory queue for GPU training
  - `stream_files=True`: TFRecord files for TPU training with `StreamingFilesDataset`
- **Batch Construction**: `_get_training_batch()` and `_get_eval_batch()` create batches with proper negative sampling and masking

Sources: [official/recommendation/data_pipeline.py:58-357](), [official/recommendation/data_pipeline.py:360-514](), [official/recommendation/data_pipeline.py:526-606]()

### Data Format Constants

The `constants.py` module defines data format specifications used across the recommendation systems:

| Constant | Value | Purpose |
|----------|-------|---------|
| `USER_DTYPE` | `np.int32` | Data type for user IDs |
| `ITEM_DTYPE` | `np.int32` | Data type for item IDs |
| `MIN_NUM_RATINGS` | `20` | Minimum ratings per user for filtering |
| `NUM_EVAL_NEGATIVES` | `999` | Negative samples in evaluation |
| `TOP_K` | `10` | Ranking cutoff for metrics |
| `TRAIN_USER_KEY` | `"train_user_id"` | Key for training user data |
| `TRAIN_ITEM_KEY` | `"train_item_id"` | Key for training item data |
| `VALID_POINT_MASK` | `"valid_point_mask"` | Key for batch padding mask |
| `DUPLICATE_MASK` | `"duplicate_mask"` | Key for duplicate item mask |

Sources: [official/recommendation/constants.py:23-62]()

## Configuration and Flag System

The recommendation systems use a comprehensive flag system for configuration, defined in `ncf_common.py`:

```mermaid
graph LR
    subgraph FlagDefinition["Flag Definition"]
        DefineNCFFlags["define_ncf_flags()"]
        BaseFlags["Base Flags<br/>--model_dir, --data_dir"]
        PerformanceFlags["Performance Flags<br/>--dtype, --enable_xla"]
        DeviceFlags["Device Flags<br/>--num_gpus, --tpu"]
    end
    
    subgraph ModelConfig["Model Configuration"]
        NumFactors["--num_factors<br/>Embedding size (default: 8)"]
        Layers["--layers<br/>[64,32,16,8]"]
        LearningRate["--learning_rate<br/>Adam LR (default: 0.001)"]
        NumNeg["--num_neg<br/>Negatives per positive (4)"]
    end
    
    subgraph TrainingConfig["Training Configuration"]
        BatchSize["--batch_size<br/>Global batch size"]
        TrainEpochs["--train_epochs<br/>Number of epochs"]
        EarlyStopping["--early_stopping<br/>--hr_threshold"]
        KerasUseCtl["--keras_use_ctl<br/>Custom training loop"]
    end
    
    subgraph DataConfig["Data Configuration"]
        ConstructorType["--constructor_type<br/>bisection/materialized"]
        DatasetPath["--train_dataset_path<br/>--eval_dataset_path"]
        MLPerf["--ml_perf<br/>MLPerf compliance"]
    end
    
    DefineNCFFlags --> BaseFlags
    DefineNCFFlags --> PerformanceFlags
    DefineNCFFlags --> DeviceFlags
    DefineNCFFlags --> ModelConfig
    DefineNCFFlags --> TrainingConfig
    DefineNCFFlags --> DataConfig
```

**NCF Configuration Flag System**

Key flag categories:
- **Model Flags**: Architecture hyperparameters (embedding sizes, layer dimensions, regularization)
- **Training Flags**: Training control (batch sizes, epochs, early stopping criteria)
- **Data Flags**: Data pipeline configuration (constructor type, dataset paths, MLPerf mode)
- **Device Flags**: Hardware configuration (GPU/TPU selection, distribution strategy)

Sources: [official/recommendation/ncf_common.py:147-340](), [official/recommendation/ncf_common.py:66-102]()

## Training Infrastructure

### Custom Training Loop

The framework provides both standard Keras training and custom training loops for advanced use cases:

```mermaid
graph LR
    subgraph "Training Modes"
        KerasStandard["model.fit()<br/>Standard Training"]
        CustomLoop["run_ncf_custom_training()<br/>Custom Loop"]
    end
    
    subgraph "Custom Loop Components"
        TrainStep["train_step()<br/>Per-batch Training"]
        EvalStep["eval_step()<br/>Per-batch Evaluation"]
        GradientTape["tf.GradientTape"]
        LossComputation["Loss Computation"]
        MetricComputation["HR/NDCG Metrics"]
    end
    
    subgraph "Mixed Precision"
        LossScaling["Loss Scaling"]
        GradientScaling["Gradient Scaling"]
        SparseGrads["sparse_to_dense_grads()"]
    end
    
    CustomLoop --> TrainStep
    CustomLoop --> EvalStep
    TrainStep --> GradientTape
    TrainStep --> LossComputation
    EvalStep --> MetricComputation
    
    TrainStep --> LossScaling
    LossScaling --> GradientScaling
    GradientScaling --> SparseGrads
```

**Training Infrastructure Components**

The custom training loop provides several advantages:
- **Mixed Precision**: Full support for FP16 training with loss scaling
- **Sparse Gradients**: Conversion from sparse to dense gradients for better performance
- **Custom Metrics**: Specialized Hit Rate (HR) and NDCG metric computation
- **Distributed Training**: Support for multi-GPU and TPU training strategies

Sources: [official/recommendation/ncf_keras_main.py:349-518](), [official/recommendation/neumf_model.py:49-71]()

### Evaluation Metrics

The framework implements specialized recommendation metrics:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Hit Rate (HR) | Proportion of test items in top-K recommendations | `compute_top_k_and_ndcg()` |
| NDCG | Normalized Discounted Cumulative Gain | Position-weighted accuracy score |
| Duplicate Handling | MLPerf-compliant duplicate masking | `match_mlperf` parameter |

The evaluation protocol ranks the test item among 999 randomly sampled negative items, computing metrics on the top-10 ranked list.

Sources: [official/recommendation/neumf_model.py:275-443](), [official/recommendation/neumf_model.py:389-443]()

### Distribution Strategy Support

The system supports multiple distribution strategies for scalable training:

- **MirroredStrategy**: Multi-GPU training on single machine
- **TPUStrategy**: Training on Cloud TPUs with specialized data pipeline
- **ParameterServerStrategy**: Multi-worker distributed training
- **Custom Training Loop**: Required for TPU training with specialized optimizations

Sources: [official/recommendation/ncf_common.py:105-144](), [official/recommendation/ncf_keras_main.py:221-232]()

---

