<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 10 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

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
- [ludwig/utils/math_utils.py](ludwig/utils/math_utils.py)

</details>



This page covers advanced features and functionality in Ludwig that go beyond basic model creation, training, and evaluation. These topics are intended for users who want to extend Ludwig's capabilities, optimize their models, or deploy them in production environments. If you're looking for basic functionality, see [Ludwig API](#2), [Training and Prediction Pipelines](#2.2), or [Model Architectures](#5).

## 1. Custom Features and Encoders

Ludwig's feature system is designed to be extensible. You can create custom features and encoders to handle specialized data types or implement novel encoding strategies.

### Creating Custom Features

To create a custom feature, you need to extend the appropriate base feature class and implement the required methods:

```mermaid
classDiagram
    class BaseFeatureMixin {
        +build_input(input_dataframe, training_set_metadata)
        +feature_data(output_df)
        +add_feature_data(feature_config, input_df, set_name)
        +create_sample_feature_config()
    }
    BaseFeatureMixin <|-- CustomFeature
    
    class InputFeature {
        +create_encoder()
        +get_input_dtype()
        +get_output_shape()
    }
    InputFeature <|-- CustomInputFeature
    
    class OutputFeature {
        +create_decoder()
        +get_output_dtype()
        +postprocess_predictions()
    }
    OutputFeature <|-- CustomOutputFeature
```

Example workflow for implementing a custom input feature:

1. Extend the appropriate base class
2. Implement the required methods
3. Register your feature in Ludwig's registry

### Creating Custom Encoders

Custom encoders allow for specialized processing of feature data:

```mermaid
classDiagram
    class Encoder {
        +forward(inputs)
        +get_schema()
        +output_shape
    }
    Encoder <|-- CustomEncoder
    
    class Decoder {
        +forward(combiner_output)
        +get_schema()
    }
    Decoder <|-- CustomDecoder
    
    CustomEncoder --> CustomFeature : provides encoding for
    CustomDecoder --> CustomFeature : provides decoding for
```

When implementing a custom encoder, you need to handle both the model architecture and the data processing logic.

Sources: [ludwig/api.py:1-1161]()

## 2. MLflow Integration

Ludwig integrates with MLflow to track experiments, model parameters, and performance metrics. This integration is done through the callback system.

### Setting Up MLflow Tracking

```mermaid
sequenceDiagram
    participant "User" as User
    participant "LudwigModel" as Ludwig
    participant "MLflowCallback" as MLflow
    participant "MLflow Server" as Server
    
    User->>Ludwig: Create model with MLflowCallback
    Ludwig->>MLflow: Initialize with experiment name
    MLflow->>Server: Create or get experiment
    
    User->>Ludwig: Call train()
    Ludwig->>MLflow: on_train_start(model, config)
    MLflow->>Server: Log parameters from config
    
    loop During Training
        Ludwig->>MLflow: on_epoch_end(progress_tracker)
        MLflow->>Server: Log metrics
    end
    
    Ludwig->>MLflow: on_train_end(output_directory)
    MLflow->>Server: Log model artifacts
```

Example of using MLflow with Ludwig:

```python
from ludwig.callbacks import MLflowCallback

callback = MLflowCallback(
    tracking_uri="http://localhost:5000",
    experiment_name="my_experiment"
)

model = LudwigModel(
    config=config,
    callbacks=[callback]
)
```

MLflow captures:
- Model parameters
- Training metrics
- Validation metrics
- Test metrics
- Model artifacts

Sources: [ludwig/api.py:621-767]()

## 3. Hyperparameter Optimization

Ludwig provides built-in hyperparameter optimization through integration with Ray Tune.

### Basic Hyperopt Configuration

To use hyperparameter optimization, you need to add a `hyperopt` section to your Ludwig configuration:

```mermaid
graph TD
    subgraph "Hyperopt Configuration Flow"
        A["Ludwig Config with hyperopt section"] --> B["Ray Tune Search"]
        B --> C["Model Training"]
        C --> D["Performance Evaluation"]
        D --> B
        B --> E["Best Parameters"]
    end
```

The hyperopt section defines:
- Parameters to optimize
- Search algorithms
- Search spaces
- Execution strategy

### Search Space Definition

Ludwig supports various search space distributions:

| Distribution | Description | Example |
|--------------|-------------|---------|
| `choice` | Random choice from a list of options | `choice([0.1, 0.01, 0.001])` |
| `uniform` | Uniform distribution | `uniform(0, 10)` |
| `loguniform` | Log-uniform distribution | `loguniform(1e-5, 0.1)` |
| `randint` | Random integer | `randint(1, 10)` |

### Running Hyperparameter Optimization

Using the CLI:

```bash
ludwig hyperopt --config hyperopt_config.yaml --dataset data.csv
```

Using the Python API:

```python
from ludwig.hyperopt import hyperopt

results = hyperopt(config=config, dataset=dataset)
```

Sources: [ludwig/hyperopt_cli.py:1-418]()

## 4. Model Inspection and Visualization

Ludwig provides tools to inspect and visualize models, collect activations, and analyze weights.

### Collecting Activations

```mermaid
flowchart TD
    subgraph "Activation Collection Process"
        A["Loaded Model"] --> B["Define Layers to Collect"]
        B --> C["Run collect_activations()"]
        C --> D["Process Dataset"]
        D --> E["Extract Tensors"]
        E --> F["Save as .npy Files"]
    end
```

This feature allows you to extract activation tensors from specific layers as the model processes data, which is useful for:
- Debugging model behavior
- Feature visualization
- Understanding hidden representations

Example using the CLI:

```bash
ludwig collect activations --model_path model --layers layer1 layer2 --dataset test_data.csv
```

### Collecting Weights

Similar to collecting activations, Ludwig also provides tools to extract and analyze model weights:

```bash
ludwig collect weights --model_path model --tensors weight1 weight2
```

### Model Summary

You can print a summary of the model architecture:

```bash
ludwig collect names --model_path model
```

This provides a comprehensive view of all layers and parameters in the model.

Sources: [ludwig/collect.py:1-486]()

## 5. Deployment Strategies

Ludwig offers several deployment options for trained models.

### Saving Models for Inference

```mermaid
flowchart LR
    subgraph "Model Deployment Options"
        A["Trained LudwigModel"] --> B["Save for Inference"]
        A --> C["Deploy as Service"]
        A --> D["Export to Optimized Format"]
        
        B --> E["Lightweight Inference Model"]
        C --> F["REST API Endpoint"]
        D --> G["ONNX / TorchScript"]
    end
```

### Model Serving

Ludwig models can be served as REST APIs:

1. Using the Ludwig Server module
2. Exporting to TorchServe
3. Containerizing with Docker

### Export Options

Models can be exported to:
- ONNX format
- TorchScript
- HuggingFace Hub

Example of uploading to HuggingFace Hub:

```python
model.upload(
    hub="huggingface",
    repo_id="username/model-name",
    private=True
)
```

Sources: [ludwig/api.py:3400-3480]()

## 6. Advanced Math and Processing Utilities

Ludwig includes various utility functions for mathematical operations and data processing that can be useful for advanced use cases.

### Math Utilities

Ludwig provides several mathematical utility functions:

| Function | Description |
|----------|-------------|
| `softmax` | Applies softmax with temperature parameter |
| `int_type` | Determines optimal integer type based on value |
| `convert_size` | Converts bytes to human-readable format |
| `round2precision` | Rounds to specified precision with options |
| `cumsum` | Computes cumulative sum of a list |

Example usage:

```python
from ludwig.utils.math_utils import softmax, convert_size

# Apply softmax with temperature
probabilities = softmax(logits, temperature=0.7)

# Convert bytes to human-readable format
readable_size = convert_size(1048576)  # "1.0 MB"
```

Sources: [ludwig/utils/math_utils.py:1-66]()

## 7. LLM Advanced Usage

Ludwig supports advanced usage patterns with Large Language Models (LLMs).

### Working with Adapters

```mermaid
flowchart TD
    subgraph "LLM Adaptation Process"
        A["Base LLM"] --> B["Initialize with Adapter"]
        B --> C["Fine-tune Adapter Only"]
        C --> D["Evaluate Adapted Model"]
        D --> E{{"Merge and Unload"}}
        E --> F["Optimized Model"]
    end
```

Ludwig supports Parameter-Efficient Fine-Tuning (PEFT) methods:
- LoRA (Low-Rank Adaptation)
- Prefix tuning
- Prompt tuning

### Merging and Unloading Adapters

After training with adapters, you can merge them back into the base model for inference optimization:

```python
# This happens automatically if specified in config
if model.is_merge_and_unload_set():
    model.model.merge_and_unload(progressbar=True)
```

This creates a standalone model without adapter overhead.

### Zero-shot LLM Usage

Ludwig supports using pre-trained LLMs in a zero-shot setting:

```python
config = {
    "model_type": "LLM",
    "base_model": "google/flan-t5-small",
    "trainer": {"type": "none"},
    "input_features": [
        {"name": "input_text", "type": "text"}
    ],
    "output_features": [
        {"name": "output_text", "type": "text"}
    ]
}

model = LudwigModel(config)
predictions = model.predict(dataset=input_data)
```

Sources: [ludwig/api.py:774-786](), [ludwig/api.py:352-362]()

## 8. Experiment CLI and Advanced Workflows

Ludwig provides several command-line interfaces for advanced workflows.

### Experiment Workflow

```mermaid
flowchart TD
    subgraph "Ludwig Experiment Workflow"
        A["Define Config"] --> B["Run Experiment CLI"]
        B --> C["Train Model"]
        C --> D["Evaluate Model"]
        D --> E["Save Results"]
        E --> F["Analyze Performance"]
    end
```

The experiment CLI combines training and evaluation in one command:

```bash
ludwig experiment --config config.yaml --dataset data.csv
```

### K-Fold Cross-Validation

Ludwig supports k-fold cross-validation for more robust model evaluation:

```bash
ludwig experiment --config config.yaml --dataset data.csv --k_fold 5
```

This automatically:
1. Splits data into k folds
2. Trains k separate models
3. Aggregates results across all folds
4. Reports average performance metrics

Sources: [ludwig/experiment.py:1-535](), [ludwig/train.py:1-400](), [ludwig/evaluate.py:1-268]()

## 9. Working with Distributed Training

Ludwig supports distributed training across multiple GPUs and nodes.

### Ray Backend

```mermaid
flowchart TD
    subgraph "Distributed Training with Ray"
        A["LudwigModel API"] --> B["Backend Selection"]
        B --> C["Ray Backend"]
        C --> D["Ray Trainer"]
        D --> E["Ray Dataset"]
        E --> F["Parallel Workers"]
        F --> G["Synchronized Model"]
    end
```

To use Ray for distributed training:

```python
model = LudwigModel(
    config=config,
    backend="ray"
)
```

### Scaling Considerations

When scaling to multiple GPUs or nodes:

1. **Data Parallelism**: Each worker processes a subset of data
2. **Synchronization**: Gradients are synchronized across workers
3. **Resource Allocation**: Configure resources appropriately per worker

Example Ray backend configuration:

```yaml
backend:
  type: ray
  processor:
    type: ray
    num_workers: 4
    cpu_per_worker: 2
    gpu_per_worker: 1
```

Sources: [ludwig/api.py:647-786]()

## 10. Preprocessing Advanced Options

Ludwig offers advanced preprocessing options for specialized data handling.

### Custom Preprocessing Workflows

```mermaid
flowchart LR
    subgraph "Advanced Preprocessing Pipeline"
        A["Raw Data"] --> B["Format Detection"]
        B --> C["Custom Preprocessor"]
        C --> D["Feature Processing"]
        D --> E["Dataset Construction"]
        E --> F["Preprocessed Dataset"]
    end
```

Custom preprocessing can be defined using the preprocessing CLI:

```bash
ludwig preprocess --preprocessing_config preprocess_config.yaml --dataset data.csv
```

This allows for dataset transformation, feature engineering, and specialized handling before model training.

Sources: [ludwig/preprocess.py:1-284]()

## Summary

This page covered the advanced features of Ludwig, including custom extensions, optimization, deployment, and specialized workflows. These tools enable more powerful and flexible use of the Ludwig framework beyond basic model training and prediction.

For more information on specific topics, see the related pages on [Feature System](#4), [Training System](#6), or [Distributed Training](#7).

---

