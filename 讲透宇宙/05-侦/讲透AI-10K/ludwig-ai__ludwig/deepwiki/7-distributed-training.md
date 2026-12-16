<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 7 Distributed Training · fetched 2026-11-19 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [ludwig/backend/ray.py](ludwig/backend/ray.py)
- [ludwig/data/dataframe/base.py](ludwig/data/dataframe/base.py)
- [ludwig/data/dataframe/dask.py](ludwig/data/dataframe/dask.py)
- [ludwig/data/dataframe/modin.py](ludwig/data/dataframe/modin.py)
- [ludwig/data/dataframe/pandas.py](ludwig/data/dataframe/pandas.py)
- [ludwig/data/dataset/ray.py](ludwig/data/dataset/ray.py)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration_tests/test_ray.py](tests/integration_tests/test_ray.py)
- [tests/integration_tests/test_sequence_decoders.py](tests/integration_tests/test_sequence_decoders.py)

</details>



Ludwig provides robust capabilities for distributed training to scale deep learning models across multiple machines and accelerators. This page documents the architecture, components, and configuration options for running distributed training with Ludwig.

For information about other distributed systems in Ludwig, see [Ray Backend](#7.1) and [Horovod and Other Backends](#7.2).

## Overview of Distributed Training in Ludwig

Distributed training in Ludwig allows you to:

1. Train models across multiple GPUs and/or machines
2. Accelerate training with data parallelism
3. Process larger datasets than would fit on a single machine
4. Scale model training to production environments

Ludwig implements distributed training through a backend system that supports different distributed computing frameworks, with Ray being the primary implementation.

```mermaid
graph TD
    subgraph "Ludwig Model API"
        LudwigModel["LudwigModel API"]
        config["Configuration"]
        dataset["Dataset"]
        LudwigModel --- config
        LudwigModel --- dataset
    end
    
    LudwigModel --> Backends["Backend Selection"]
    
    subgraph "Backend System"
        Backends --> RayBackend["RayBackend"]
        Backends --> LocalBackend["LocalBackend"]
        Backends --> OtherBackends["Other Backends"]
        
        RayBackend --> RayTrainer["RayTrainerV2/RayLLMTrainer"]
        RayBackend --> RayPredictor["RayPredictor"]
        
        RayTrainer --> train_fn["train_fn"]
        RayPredictor --> eval_fn["eval_fn"]
    end
    
    subgraph "Distributed Strategies"
        train_fn --> DistStrategy["DistributedStrategy"]
        eval_fn --> DistStrategy
        
        DistStrategy --> DDPStrategy["DDPStrategy"]
        DistStrategy --> LocalStrategy["LocalStrategy"]
        DistStrategy --> HorovodStrategy["HorovodStrategy"]
    end
    
    subgraph "Data Management"
        RayBackend --> RayDatasetManager["RayDatasetManager"] 
        RayDatasetManager --> RayDataset["RayDataset"]
        RayDataset --> RayDatasetShard["RayDatasetShard"]
        RayDatasetShard --> RayDatasetBatcher["RayDatasetBatcher"]
    end
```

Sources: [ludwig/backend/ray.py:1-643](), [ludwig/data/dataset/ray.py:1-507]()

## Backend Architecture

Ludwig's distributed training relies on a modular backend architecture. The `RayBackend` is the primary implementation for distributed training and handles:

1. Data management and distribution
2. Model serialization and distribution
3. Training coordination across workers
4. Resource allocation

### Ray Backend Components

The Ray backend consists of several key components:

```mermaid
classDiagram
    class RayBackend {
        +df_engine: DataFrameEngine
        +dataset_manager: RayDatasetManager
        +create_trainer()
        +create_predictor()
    }
    
    class RayTrainerV2 {
        +model: BaseModel
        +trainer_kwargs: Dict
        +data_loader_kwargs: Dict
        +train()
        +tune_batch_size()
    }
    
    class RayPredictor {
        +model: BaseModel
        +df_engine: DataFrameEngine
        +batch_predict()
        +batch_evaluation()
    }
    
    class RayDatasetManager {
        +create()
        +save()
    }
    
    class RayDataset {
        +ds: Dataset
        +features: Dict
        +training_set_metadata: Dict
        +window_size_bytes: int
        +initialize_batcher()
    }
    
    class DataFrameEngine {
        <<abstract>>
        +df_like()
        +from_ray_dataset()
        +to_ray_dataset()
    }
    
    class DaskEngine {
        +parallelism: int
        +set_parallelism()
    }
    
    class PandasEngine {
    }
    
    class ModinEngine {
    }
    
    RayBackend -- RayDatasetManager
    RayBackend -- RayTrainerV2
    RayBackend -- RayPredictor
    RayDatasetManager -- RayDataset
    DataFrameEngine <|-- DaskEngine
    DataFrameEngine <|-- PandasEngine
    DataFrameEngine <|-- ModinEngine
    RayTrainerV2 -- RayDataset
    RayPredictor -- RayDataset
```

Sources: [ludwig/backend/ray.py:67-631](), [ludwig/data/dataset/ray.py:76-196](), [ludwig/data/dataframe/dask.py:73-274](), [ludwig/data/dataframe/pandas.py:27-115](), [ludwig/data/dataframe/modin.py:28-112]()

## Distributed Training Workflow

The distributed training workflow in Ludwig follows these steps:

```mermaid
sequenceDiagram
    participant U as User
    participant LM as LudwigModel
    participant RB as RayBackend
    participant RT as RayTrainerV2
    participant RA as RayAirRunner
    participant W as Workers
    
    U->>LM: train(dataset)
    LM->>RB: create_trainer()
    RB->>RT: new RayTrainerV2(model, kwargs)
    LM->>RT: train(dataset)
    
    RT->>RA: create_runner(trainer_kwargs)
    RT->>RA: run(train_fn, config)
    
    RA->>W: Distribute model and data
    W->>W: Execute train_fn
    W->>W: Training loop
    W->>RA: Return results
    
    RA->>RT: Return model weights
    RT->>RT: Load state_dict
    RT->>LM: Return trained model
    LM->>U: Return results
```

Sources: [ludwig/backend/ray.py:144-242](), [ludwig/backend/ray.py:444-613]()

### Key Function: `train_fn`

The `train_fn` function is the core of distributed training in Ludwig. It's executed on each worker node and handles:

1. Initialization of the PyTorch environment on the worker
2. Setting up the distributed strategy
3. Loading the model weights
4. Training the model on a shard of data
5. Reporting results back to the coordinator

```mermaid
flowchart TD
    Start["train_fn starts"] --> InitPyTorch["Initialize PyTorch on worker"]
    InitPyTorch --> InitDistStrategy["Initialize Distributed Strategy"]
    InitDistStrategy --> LoadDatasets["Load Dataset Shards"]
    LoadDatasets --> LoadModel["Load Model from Object Store"]
    LoadModel --> MoveToDevice["Move Model to Device"]
    MoveToDevice --> CreateTrainer["Create Remote Trainer"]
    CreateTrainer --> TrainModel["Train Model"]
    TrainModel --> ReportResults["Report Results via Checkpoint"]
    ReportResults --> End["train_fn ends"]
```

Sources: [ludwig/backend/ray.py:168-242]()

## Data Distribution

Ludwig uses Ray's data parallelism features to distribute data across workers:

### RayDatasetShard and Batching

```mermaid
flowchart TD
    RayDataset["RayDataset"] --> RayDatasetShard["RayDatasetShard"]
    RayDatasetShard --> InitializeBatcher["initialize_batcher"]
    InitializeBatcher --> RayDatasetBatcher["RayDatasetBatcher"]
    RayDatasetBatcher --> DatasetEpochIterator["dataset_epoch_iterator"]
    RayDatasetBatcher --> FetchNextEpoch["_fetch_next_epoch"]
    FetchNextEpoch --> CreateBatchIterator["Create Batch Iterator"]
    CreateBatchIterator --> AsyncReader["Async Reader Thread"]
    AsyncReader --> NextBatchMethod["next_batch() method"]
    NextBatchMethod --> PreparedBatch["Prepared Batch Data"]
```

Sources: [ludwig/data/dataset/ray.py:233-507]()

The `RayDatasetBatcher` manages data iteration during training, with efficient asynchronous reading to keep GPUs fed with data.

## Configuration and Usage

### Enabling Distributed Training

To use distributed training in Ludwig, you need to configure the backend in your model configuration:

```python
from ludwig.api import LudwigModel

config = {...}  # Your model configuration

# Basic Ray backend configuration
backend_config = {
    "type": "ray",
    "processor": {
        "type": "dask",  # Options: "dask", "pandas", "modin"
        "parallelism": 8
    }
}

model = LudwigModel(config, backend=backend_config)
model.train(dataset=...)
```

### Configuration Options

The Ray backend supports several configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `processor.type` | DataFrame engine type | `"dask"` |
| `processor.parallelism` | Number of partitions for data processing | Automatic |
| `trainer.strategy` | Distribution strategy | Default strategy |
| `trainer.num_workers` | Number of workers | Detected |
| `trainer.use_gpu` | Whether to use GPU | Detected |
| `trainer.resources_per_worker` | Resources per worker | Automatic |

Sources: [ludwig/backend/ray.py:93-121]()

### Distributed Strategies

Ludwig supports different distributed training strategies:

1. **Local Strategy** - Single process training (not distributed)
2. **DDP Strategy** (Distributed Data Parallel) - PyTorch's DistributedDataParallel
3. **Horovod Strategy** - Horovod-based distribution

```python
# Configure DDP strategy
backend_config = {
    "type": "ray",
    "trainer": {
        "strategy": "ddp",
        "num_workers": 4,
        "use_gpu": True
    }
}
```

## Advanced Features

### Auto Batch Size Tuning

Ludwig can automatically determine the optimal batch size for distributed training:

```mermaid
flowchart TD
    Start["tune_batch_size_fn"] --> InitPyTorch["Initialize PyTorch"]
    InitPyTorch --> InitDistStrat["Initialize Distributed Strategy"]
    InitDistStrat --> LoadDataShard["Load Dataset Shard"]
    LoadDataShard --> LoadModel["Load Model from Object Store"]
    LoadModel --> CreateTrainer["Create Trainer"]
    CreateTrainer --> TuneBatchSize["Tune Batch Size"]
    TuneBatchSize --> ReportResults["Report Best Batch Size"]
    ReportResults --> End["Return Best Batch Size"]
```

Sources: [ludwig/backend/ray.py:244-288]()

### Distributed Batch Prediction and Evaluation

Ludwig also distributes prediction and evaluation across workers:

```mermaid
flowchart TD
    RayPredictor["RayPredictor"] --> BatchPredict["batch_predict"]
    RayPredictor --> BatchEvaluation["batch_evaluation"]
    
    BatchPredict --> GetDistStrategy["Get Distribution Strategy"]
    GetDistStrategy --> SerializeModel["Serialize Model to Object Store"]
    SerializeModel --> CreateBatchInferModel["Create BatchInferModel"]
    CreateBatchInferModel --> MapBatches["Map Batches via Ray Dataset"]
    
    BatchEvaluation --> CreateRunner["Create Runner"]
    CreateRunner --> RunEvalFn["Run eval_fn"]
    RunEvalFn --> CollectMetrics["Collect Evaluation Metrics"]
```

Sources: [ludwig/backend/ray.py:692-835]()

## Testing Distributed Training

Ludwig includes a comprehensive test suite for distributed training. The tests are marked with the `distributed` marker in pytest.

```python
# Example of running distributed tests
pytest -m distributed
```

The tests use Ray clusters with configurable numbers of CPUs for testing different scenarios.

Sources: [.github/workflows/pytest.yml:1-100](), [tests/integration_tests/test_ray.py:1-100](), [tests/conftest.py:155-211]()

## Common Issues and Solutions

### Resource Constraints

If you see resource allocation failures:
- Check that your cluster has enough resources
- Adjust `resources_per_worker` in your configuration
- Consider using `RayBackend.tune_batch_size()` to find an optimal batch size

### Data Windowing

For large datasets that don't fit in memory:
- Use the `window_size_bytes` parameter to enable data windowing
- Ray will stream data in chunks that fit in memory

### Multi-node Setup

For multi-node training:
- Ensure all nodes can communicate
- Initialize Ray with the head node address
- Configure network interfaces if needed

## Conclusion

Ludwig's distributed training capabilities enable scaling model training from a single machine to a large cluster. The Ray backend provides a powerful and flexible foundation for distributed training, with support for different strategies and data processing engines.

For more information on specific backends, see [Ray Backend](#7.1) and [Horovod and Other Backends](#7.2).

---

