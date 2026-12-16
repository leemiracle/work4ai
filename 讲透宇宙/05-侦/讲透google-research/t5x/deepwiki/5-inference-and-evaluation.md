<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/t5x · page 5 Inference and Evaluation · fetched 2026-11-24 -->

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/configs/runs/precompile.gin](t5x/configs/runs/precompile.gin)
- [t5x/eval.py](t5x/eval.py)
- [t5x/infer.py](t5x/infer.py)
- [t5x/main.py](t5x/main.py)

</details>



This page documents the inference and evaluation capabilities of the T5X framework, which enable you to run trained models on new data and assess their performance. For information about training models, see [Training System](#3), and for details about specific model architectures, see [Models](#4).

## Overview

The T5X framework provides robust systems for performing inference on trained models and evaluating their performance using metrics defined through SeqIO tasks. These capabilities support both research and production use cases, with flexible configuration options for different deployment scenarios.

```mermaid
flowchart TD
    subgraph "Input"
        Checkpoint["Model Checkpoint"]
        Dataset["Inference/Evaluation Dataset"]
        Config["Configuration"]
    end

    subgraph "Core Systems"
        Infer["Inference System\ninfer.py"]
        Eval["Evaluation System\neval.py"]
    end

    subgraph "Output"
        Predictions["Model Predictions\nJSONL files"]
        Metrics["Evaluation Metrics"]
    end

    Checkpoint --> Infer
    Checkpoint --> Eval
    Dataset --> Infer
    Dataset --> Eval
    Config --> Infer
    Config --> Eval
    
    Infer --> Predictions
    Eval --> Metrics
```

Sources: [t5x/infer.py:365-738](), [t5x/eval.py:202-397]()

## Inference System

The inference system executes models on input data to generate predictions, scores, or auxiliary outputs. It supports a variety of use cases, from generating text completions to calculating model scores for existing completions.

### Inference Modes

T5X supports three primary inference modes:

| Mode | Description | Output |
|------|-------------|--------|
| `predict` | Generates token sequences using configured decoding strategy | Text outputs (decoded token sequences) |
| `score` | Computes log likelihood scores for provided targets | Numerical scores |
| `predict_with_aux` | Combines prediction with auxiliary outputs from model | Predictions and model-specific auxiliary values |

Sources: [t5x/infer.py:445-449]()

### Inference Pipeline

The following diagram illustrates the inference pipeline from model checkpoint to final output:

```mermaid
flowchart TD
    subgraph "Setup"
        Checkpoint["Model Checkpoint"]
        InputConfig["Dataset Config"]
        Partitioner["Partitioner"]
    end

    subgraph "Model Loading"
        LoadModel["Load Model Parameters"]
        InitTrainState["Initialize TrainState"]
    end

    subgraph "Dataset Processing"
        LoadDataset["Load Dataset"]
        FeatureConverter["Apply Feature Converter"]
        BatchData["Batch and Prefetch"]
    end

    subgraph "Inference Execution"
        InferStep["Select Inference Step\n(predict/score/predict_with_aux)"]
        InferFn["Create Partitioned Inference Function"]
        ModelPrediction["Execute Inference on Batches"]
    end

    subgraph "Output Processing"
        ExtractTokens["Extract Tokens and Aux Values"]
        WriteOutput["Write Outputs to JSONL"]
        MergeChunks["Merge Chunk Results"]
    end

    Checkpoint --> LoadModel
    InputConfig --> LoadDataset
    InputConfig --> BatchData
    Partitioner --> InitTrainState
    Partitioner --> InferFn

    LoadModel --> InitTrainState
    InitTrainState --> InferFn

    LoadDataset --> FeatureConverter
    FeatureConverter --> BatchData
    
    BatchData --> ModelPrediction
    InferStep --> InferFn
    InferFn --> ModelPrediction
    
    ModelPrediction --> ExtractTokens
    ExtractTokens --> WriteOutput
    WriteOutput --> MergeChunks
```

Sources: [t5x/infer.py:365-738]()

### Key Components

#### Dataset Configuration
The inference system accepts input data through a `DatasetConfig` object, which specifies:
- The task or mixture name (from SeqIO)
- Feature lengths (sequence dimensions)
- Batch size
- Whether to use cached tasks

For file-based inference, T5X provides `create_task_from_tfexample_file` to register ad-hoc tasks from TFExample files.

Sources: [t5x/infer.py:101-170]()

#### Chunked Processing
To handle large inference workloads efficiently, T5X processes data in chunks, with checkpointing between chunks for fault tolerance:

```mermaid
flowchart TD
    subgraph "Input Dataset"
        Dataset["Task Dataset"]
    end

    subgraph "Chunking System"
        ChunkDS["Split into Chunks\n(checkpoint_period * batch_size)"]
        ChunkLoop["Process Each Chunk"]
    end

    subgraph "Chunk Processing"
        InferModel["Run Model Inference"]
        WriteChunk["Write Chunk Results\n(Async Thread Pool)"]
        CheckpointDS["Checkpoint Iterator State"]
    end

    subgraph "Finalization"
        MergeFiles["Merge Chunk Files"]
        CleanTemp["Clean Temporary Files"]
    end

    Dataset --> ChunkDS
    ChunkDS --> ChunkLoop
    
    ChunkLoop --> InferModel
    InferModel --> WriteChunk
    InferModel --> CheckpointDS
    
    ChunkLoop --> MergeFiles
    MergeFiles --> CleanTemp
```

Sources: [t5x/infer.py:641-731]()

#### Output Format
Inference results are written to JSONL files where each line contains:
- Input features (pretokenized text)
- Prediction output (for prediction modes)
- Scores (for score mode)
- Auxiliary values (for predict_with_aux mode)

Sources: [t5x/infer.py:209-325]()

## Evaluation System

The evaluation system computes metrics to assess model performance against reference data. It integrates with SeqIO for metric definition and computation.

### Evaluation Architecture

```mermaid
flowchart TD
    subgraph "Setup"
        Model["Model"]
        DatasetCfg["Dataset Config"]
        CheckpointCfg["Checkpoint Config"]
        Partitioner["Partitioner"]
    end

    subgraph "Evaluation System"
        Evaluator["InferenceEvaluator"]
        TrainEvaluator["Training Evaluator\n(Optional)"]
        
        subgraph "SeqIO Integration"
            Tasks["SeqIO Tasks"]
            Metrics["Metric Functions"]
            FeatureConverter["Feature Converter"]
        end
    end

    subgraph "Inference Functions"
        PredictFn["predict_fn"]
        ScoreFn["score_fn"]
        PredictWithAuxFn["predict_with_aux_fn"]
    end

    subgraph "Results"
        MetricResults["Metric Results"]
        CheckpointRecord["Evaluated Checkpoint Record"]
    end

    Model --> Evaluator
    DatasetCfg --> Evaluator
    DatasetCfg --> TrainEvaluator
    Partitioner --> PredictFn
    CheckpointCfg --> LoadCheckpoint["Load Checkpoint"]
    
    Evaluator --> Tasks
    Tasks --> Metrics
    Evaluator --> FeatureConverter
    
    Evaluator --> PredictFn
    Evaluator --> ScoreFn
    Evaluator --> PredictWithAuxFn
    
    PredictFn --> MetricResults
    ScoreFn --> MetricResults
    PredictWithAuxFn --> MetricResults
    
    MetricResults --> CheckpointRecord
```

Sources: [t5x/eval.py:62-180](), [t5x/eval.py:202-397]()

### Evaluation Process

The evaluation process involves:

1. **Load and initialize the model** from checkpoint
2. **Create InferenceEvaluator** for the given task/mixture
3. **Execute evaluation** using predict, score, and predict_with_aux functions
4. **Compute metrics** on the results
5. **Record completion** of evaluation for the checkpoint

For multi-checkpoint evaluation, T5X tracks which checkpoints have been evaluated in an `eval.{task}.ckpt` file to avoid redundant work.

Sources: [t5x/eval.py:202-397]()

### InferenceEvaluator

The `InferenceEvaluator` class is the central component of the evaluation system, integrating with SeqIO's evaluator classes:

```mermaid
classDiagram
    class InferenceEvaluator {
        -model: BaseModel
        -partitioner: BasePartitioner
        -infer_eval_dataset_cfg: DatasetConfig
        -seqio_evaluator: seqio.Evaluator
        -predict_fn: Callable
        -predict_with_aux_fn: Callable
        -score_fn: Callable
        +__init__(infer_eval_dataset_cfg, inference_evaluator_cls, model, partitioner, log_dir)
        +evaluate(train_state, train_state_axes): AllMetricsFuture
        +close()
    }
    
    InferenceEvaluator --> "1" seqio.Evaluator : uses
    InferenceEvaluator --> "1" models.BaseModel : evaluates
    InferenceEvaluator --> "1" partitioning.BasePartitioner : partitions with
```

The `evaluate` method of this class:
1. Lazily initializes inference functions if not already created
2. Calls the SeqIO evaluator's evaluate method with these functions
3. Returns a future representing all metrics being computed

Sources: [t5x/eval.py:62-180]()

## Running Inference and Evaluation

Inference and evaluation can be executed via the main T5X entry point in two ways:

### Command Line Interface

Using the `main.py` entry point:

```
python -m t5x.main \
  --gin_file=t5x/configs/runs/infer.gin \  # or eval.gin
  --gin.infer.model_dir="/path/to/model" \
  --gin.infer.output_dir="/path/to/output" \
  --run_mode=infer  # or eval
```

Sources: [t5x/main.py:15-32](), [t5x/main.py:138-204]()

### Program Configuration

T5X uses Gin configuration for flexible setup of inference and evaluation runs. Key configurable parameters include:

| Parameter | Description |
|-----------|-------------|
| `model` | The model to use |
| `dataset_cfg` | Dataset configuration |
| `restore_checkpoint_cfg` | Checkpoint loading configuration |
| `partitioner` | How to partition the model across devices |
| `output_dir` | Where to write output files |
| `checkpoint_period` | How often to checkpoint intermediate state |

Sources: [t5x/infer.py:365-393](), [t5x/eval.py:202-246]()

## Integration with Other T5X Components

Inference and evaluation are integrated with other T5X systems:

```mermaid
flowchart TD
    subgraph "Core Components"
        Models["Models\nt5x/models.py"]
        TrainState["Train State\nt5x/train_state.py"]
        Partitioning["Partitioning\nt5x/partitioning.py"]
        Checkpoints["Checkpoints\nt5x/checkpoints.py"]
    end

    subgraph "Inference & Evaluation"
        Inference["Inference\nt5x/infer.py"]
        Evaluation["Evaluation\nt5x/eval.py"]
    end

    subgraph "External Systems"
        SeqIO["SeqIO\nTask & Metrics"]
        JAX["JAX\nComputation & Devices"]
    end

    Models --> Inference
    Models --> Evaluation
    
    TrainState --> Inference
    TrainState --> Evaluation
    
    Partitioning --> Inference
    Partitioning --> Evaluation
    
    Checkpoints --> Inference
    Checkpoints --> Evaluation
    
    Inference --> SeqIO
    Evaluation --> SeqIO
    
    Inference --> JAX
    Evaluation --> JAX
```

Sources: [t5x/infer.py:34-46](), [t5x/eval.py:28-44]()

### Key Integration Points

1. **Models**: Inference and evaluation use model methods like `predict_batch`, `score_batch`, and `predict_batch_with_aux`
2. **Partitioning**: Both systems use the `partitioner` to distribute computation across accelerator devices
3. **Checkpoints**: Restore model parameters from saved checkpoints
4. **SeqIO**: Handles dataset loading, preprocessing, and metric computation

The systems are designed to work with models and data at scale, with built-in support for distributed computing across multiple devices and fault tolerance for long-running inference jobs.

## Conclusion

T5X provides a comprehensive system for inference and evaluation that balances flexibility, performance, and ease of use. The modular design enables a wide range of use cases from simple inference to complex evaluation schemes across multiple checkpoints.

For more detailed information on specific aspects of these systems, see:
- [Inference Pipeline](#5.1) for details on the inference workflow
- [Evaluation System](#5.2) for in-depth coverage of evaluation metrics
- [Interactive Usage](#5.3) for notebook-based model usage

---

