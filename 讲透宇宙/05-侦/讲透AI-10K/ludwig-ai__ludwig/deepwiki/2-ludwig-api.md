<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 2 Ludwig API · fetched 2026-11-19 -->

# Ludwig API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/api.py](ludwig/api.py)
- [ludwig/collect.py](ludwig/collect.py)
- [ludwig/evaluate.py](ludwig/evaluate.py)
- [ludwig/experiment.py](ludwig/experiment.py)
- [ludwig/hyperopt_cli.py](ludwig/hyperopt_cli.py)
- [ludwig/predict.py](ludwig/predict.py)
- [ludwig/preprocess.py](ludwig/preprocess.py)
- [ludwig/train.py](ludwig/train.py)

</details>



This page documents the Ludwig API, which serves as the primary interface for users to interact with the Ludwig framework. The API provides a high-level, programmatic way to define, train, evaluate, and use machine learning models with Ludwig. For information about specific command-line tools, see [Command-line Tools](#10.3), and for model configuration details, see [Configuration System](#9).

## Overview

The Ludwig API centers around the `LudwigModel` class, which provides methods for all major operations including model training, evaluation, and prediction. The API is designed to be simple and intuitive while providing access to Ludwig's powerful capabilities.

```mermaid
graph TD
    subgraph "Ludwig API"
        LM["LudwigModel"] --> Train["train()"]
        LM --> Predict["predict()"]
        LM --> Evaluate["evaluate()"]
        LM --> Experiment["experiment()"]
        LM --> Preprocess["preprocess()"]
        LM --> Save["save()"]
        LM --> Load["load()"]
    end

    subgraph "Data Sources"
        DS1["CSV Files"]
        DS2["DataFrames"]
        DS3["JSON/Parquet/etc."]
    end

    subgraph "Outputs"
        O1["Trained Model"]
        O2["Predictions"]
        O3["Evaluation Metrics"]
        O4["Preprocessed Data"]
    end

    DS1 --> LM
    DS2 --> LM
    DS3 --> LM
    
    Train --> O1
    Predict --> O2
    Evaluate --> O3
    Preprocess --> O4
```

Sources: [ludwig/api.py:206-787]()

## LudwigModel Class

The `LudwigModel` class is the central component of the Ludwig API, providing a unified interface to all of Ludwig's functionality.

### Initialization

The `LudwigModel` class can be initialized with a configuration (as a dictionary or a path to a YAML file), along with various runtime options:

```python
from ludwig.api import LudwigModel

# Initialize with a config dict
config = {...}
model = LudwigModel(config=config)

# Or with a path to a config file
model = LudwigModel(config='path/to/config.yaml')
```

Constructor arguments:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | Union[str, dict] | Configuration dictionary or path to YAML file |
| `logging_level` | int | Logging level |
| `backend` | Union[Backend, str] | Backend to use for execution |
| `gpus` | Union[str, int, List[int]] | GPUs to use |
| `gpu_memory_limit` | float | Maximum GPU memory fraction to use |
| `allow_parallel_threads` | bool | Allow multithreading for performance |
| `callbacks` | List[Callback] | Callbacks for hooks into the Ludwig pipeline |

Sources: [ludwig/api.py:206-351]()

### Loading a Model

You can load a previously trained model using the static `load()` method:

```python
model = LudwigModel.load('path/to/model')
```

## Core API Methods

### train()

The `train()` method is used to train a model with the specified configuration on a given dataset.

```python
train_stats, preprocessed_data, output_dir = model.train(
    dataset='path/to/data.csv'
)
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | Union[str, dict, DataFrame] | Input dataset |
| `training_set` | Union[str, dict, DataFrame] | Optional separate training set |
| `validation_set` | Union[str, dict, DataFrame] | Optional validation set |
| `test_set` | Union[str, dict, DataFrame] | Optional test set |
| `data_format` | str | Format of the input data |
| `experiment_name` | str | Name for the experiment |
| `model_name` | str | Name for the model run |
| `model_resume_path` | str | Path to resume training from |
| `skip_save_*` | bool | Options to skip saving different outputs |
| `output_directory` | str | Directory to save outputs |

Returns:
- `TrainingResults` object containing:
  - `train_stats`: Training statistics
  - `preprocessed_data`: Preprocessed datasets
  - `output_directory`: Path to saved outputs

Sources: [ludwig/api.py:363-786]()

### predict()

The `predict()` method makes predictions using a trained model on new data.

```python
predictions = model.predict(dataset='path/to/data.csv')
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | Union[str, dict, DataFrame] | Input data for prediction |
| `data_format` | str | Format of the input data |
| `split` | str | Split to predict on (if using split dataset) |
| `batch_size` | int | Batch size for processing |
| `skip_save_*` | bool | Options to skip saving different outputs |
| `output_directory` | str | Directory to save outputs |
| `return_type` | str | Format of the returned predictions |

Returns:
- Predictions in the specified return format

Sources: [ludwig/api.py:1180-1341]()

### evaluate()

The `evaluate()` method evaluates a trained model's performance on a dataset with ground truth.

```python
evaluation_stats = model.evaluate(dataset='path/to/data.csv')
```

Key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | Union[str, dict, DataFrame] | Input data with ground truth |
| `data_format` | str | Format of the input data |
| `split` | str | Split to evaluate on |
| `batch_size` | int | Batch size for processing |
| `skip_save_*` | bool | Options to skip saving different outputs |
| `output_directory` | str | Directory to save outputs |
| `return_type` | str | Format of the returned statistics |

Returns:
- Evaluation statistics in the specified return format

Sources: [ludwig/api.py:1024-1177]()

### experiment()

The `experiment()` method combines training, prediction, and evaluation in a single workflow.

```python
eval_stats, train_stats, preprocessed_data, output_dir = model.experiment(
    dataset='path/to/data.csv'
)
```

This method essentially:
1. Trains a model
2. Makes predictions on the test set
3. Evaluates those predictions

Sources: [ludwig/api.py:787-1024]()

### preprocess()

The `preprocess()` method performs preprocessing on the dataset without training a model.

```python
preprocessed_data = model.preprocess(dataset='path/to/data.csv')
```

This is useful for:
- Data validation
- Creating preprocessed datasets for later use
- Inspecting transforms before full training

Sources: [ludwig/api.py:1425-1515]()

## API Data Flow

The following diagram illustrates how data flows through the Ludwig API during model training and inference:

```mermaid
flowchart TD
    subgraph "Training Flow"
        config["Configuration YAML/Dict"] --> LM1["LudwigModel()"]
        dataset["Dataset"] --> LM1
        LM1 --> |"preprocess()"| PreprocessedData["Preprocessed Datasets"]
        PreprocessedData --> |"train()"| TrainedModel["Trained Model"]
        TrainedModel --> |"save()"| SavedModel["Saved Model"]
    end

    subgraph "Inference Flow"
        LoadModel["LudwigModel.load()"] --> LoadedModel["Loaded Model"]
        TestData["New Data"] --> LoadedModel
        LoadedModel --> |"predict()"| Predictions["Predictions"]
        LoadedModel --> |"evaluate()"| EvalStats["Evaluation Statistics"]
    end

    SavedModel -.-> LoadModel
```

Sources: [ludwig/api.py:363-1341]()

## API Internal Architecture

The `LudwigModel` class serves as a façade for Ludwig's internal components. Here's how the API interacts with these components:

```mermaid
graph TD
    subgraph "API Layer"
        LM["LudwigModel"]
    end

    subgraph "Model Layer"
        BaseModel["BaseModel"] --> ECDModel["ECDModel"]
        BaseModel --> LLMModel["LLMModel"]
        BaseModel --> GBMModel["GBMModel"]
    end

    subgraph "Training Layer"
        Trainer["Trainer"] --> ECDTrainer["ECDTrainer"]
        Trainer --> LLMTrainer["LLMTrainer"]
        Trainer --> GBMTrainer["GBMTrainer"]
    end

    subgraph "Preprocessing Layer"
        Preprocessing["Data Preprocessing"]
        FeatureProcessing["Feature Processing"]
        DatasetBuilder["Dataset Builder"]
    end

    subgraph "Backend Layer"
        Backend["Backend"] --> LocalBackend["LocalBackend"]
        Backend --> RayBackend["RayBackend"]
        Backend --> DaskBackend["DaskBackend"]
    end

    LM --> BaseModel
    LM --> Preprocessing
    LM --> Backend
    LM --> Trainer
    
    Preprocessing --> FeatureProcessing
    FeatureProcessing --> DatasetBuilder
    
    Trainer --> BaseModel
```

Sources: [ludwig/api.py:636-642](), [ludwig/api.py:206-208]()

## Command Line Integration

The Ludwig API is used by various command-line interfaces, which provide simplified access to Ludwig's capabilities:

```mermaid
graph TD
    subgraph "Command-Line Tools"
        experiment["ludwig experiment"]
        train["ludwig train"]
        predict["ludwig predict"]
        evaluate["ludwig evaluate"]
        hyperopt["ludwig hyperopt"]
        preprocess["ludwig preprocess"]
        collect["ludwig collect"]
    end

    subgraph "Ludwig API"
        LudwigModel["LudwigModel"]
    end

    experiment --> LudwigModel
    train --> LudwigModel
    predict --> LudwigModel
    evaluate --> LudwigModel
    hyperopt --> LudwigModel
    preprocess --> LudwigModel
    collect --> LudwigModel
```

Each command-line tool parses arguments and passes them to the corresponding Ludwig API methods.

Sources: [ludwig/experiment.py:195-243](), [ludwig/train.py:163-185](), [ludwig/predict.py:105-124](), [ludwig/evaluate.py:106-126]()

## Saving and Loading Models

Models can be saved and loaded using the `save()` and `load()` methods of the `LudwigModel` class.

```python
# Save the model
model.save('path/to/output_directory')

# Load the model
loaded_model = LudwigModel.load('path/to/output_directory')
```

The `save()` method saves:
- Model weights
- Model configuration
- Training set metadata
- Preprocessing information

This allows the model to be reused for prediction or continued training later.

Sources: [ludwig/api.py:766-780](), [ludwig/api.py:1515-1587]()

## Callbacks System

The Ludwig API supports callbacks that can hook into different stages of the training and prediction process:

```mermaid
sequenceDiagram
    participant App as Application
    participant LM as LudwigModel
    participant CBs as Callbacks
    participant T as Trainer
    
    App->>LM: LudwigModel(callbacks=[...])
    App->>LM: train()
    LM->>CBs: on_train_init()
    LM->>CBs: on_train_start()
    LM->>T: train()
    T->>CBs: on_epoch_start()
    T->>CBs: on_batch_start()
    T->>CBs: on_batch_end()
    T->>CBs: on_epoch_end()
    T->>CBs: on_eval_end()
    LM->>CBs: on_train_end()
    LM-->>App: return results
```

Callbacks can be used for:
- Progress monitoring
- Custom logging
- Integration with external systems
- Early stopping
- Model checkpointing

Sources: [ludwig/api.py:619-626](), [ludwig/api.py:674-766]()

## Return Value Types

The Ludwig API methods return structured objects to make accessing results easier:

```mermaid
classDiagram
    class TrainingResults {
        train_stats: TrainingStats
        preprocessed_data: PreprocessedDataset
        output_directory: str
    }
    
    class TrainingStats {
        training: Dict
        validation: Dict
        test: Dict
        evaluation_frequency: EvaluationFrequency
    }
    
    class PreprocessedDataset {
        training_set: Dataset
        validation_set: Dataset
        test_set: Dataset
        training_set_metadata: Dict
    }
    
    TrainingResults --> TrainingStats
    TrainingResults --> PreprocessedDataset
```

These return types support both object-oriented access (`results.train_stats.training`) and traditional unpacking (`train_stats, preprocessed_data, output_dir = model.train(...)`).

Sources: [ludwig/api.py:120-203]()

## Example Usage

Here's a complete example of using the Ludwig API for a typical machine learning workflow:

```python
from ludwig.api import LudwigModel

# Define a simple configuration
config = {
    'input_features': [
        {'name': 'text', 'type': 'text'}
    ],
    'output_features': [
        {'name': 'class', 'type': 'category'}
    ]
}

# Create a model
model = LudwigModel(config)

# Train the model
results = model.train(dataset='train.csv')

# Make predictions
predictions = model.predict(dataset='test.csv')

# Evaluate model performance
evaluation = model.evaluate(dataset='test.csv')

# Save the model
model.save('my_model')

# Load the model later
loaded_model = LudwigModel.load('my_model')
```

This example demonstrates the ease of use of the Ludwig API while taking advantage of its powerful features.

---

