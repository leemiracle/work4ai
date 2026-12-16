<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/allennlp · page 7 Command-Line Interface · fetched 2026-11-19 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [allennlp/__init__.py](allennlp/__init__.py)
- [allennlp/commands/__init__.py](allennlp/commands/__init__.py)
- [allennlp/commands/_checklist_internal.py](allennlp/commands/_checklist_internal.py)
- [allennlp/commands/checklist.py](allennlp/commands/checklist.py)
- [allennlp/commands/evaluate.py](allennlp/commands/evaluate.py)
- [allennlp/commands/predict.py](allennlp/commands/predict.py)
- [allennlp/commands/print_results.py](allennlp/commands/print_results.py)
- [allennlp/commands/subcommand.py](allennlp/commands/subcommand.py)
- [allennlp/commands/test_install.py](allennlp/commands/test_install.py)
- [allennlp/commands/train.py](allennlp/commands/train.py)
- [allennlp/common/util.py](allennlp/common/util.py)
- [allennlp/confidence_checks/task_checklists/__init__.py](allennlp/confidence_checks/task_checklists/__init__.py)
- [allennlp/confidence_checks/task_checklists/task_suite.py](allennlp/confidence_checks/task_checklists/task_suite.py)
- [tests/commands/evaluate_test.py](tests/commands/evaluate_test.py)
- [tests/commands/main_test.py](tests/commands/main_test.py)
- [tests/commands/predict_test.py](tests/commands/predict_test.py)
- [tests/commands/train_test.py](tests/commands/train_test.py)

</details>



The Command-Line Interface (CLI) in AllenNLP provides the primary means of interacting with the library's functionality from the terminal. It follows a command-subcommand pattern similar to tools like Git, allowing users to train models, evaluate them, make predictions, and perform utility tasks without writing Python code.

## Overview of the CLI Architecture

The AllenNLP CLI is designed around a registry-based system that enables commands to be dynamically discovered and loaded.

```mermaid
graph TD
    A["Command-Line Input"] --> B["main() Function"]
    B --> C["Argument Parser"]
    C --> D["Subcommand Registry"]
    D --> E["Selected Subcommand"]
    E --> F["Command-Specific Logic"]
    
    subgraph "Core Infrastructure"
        B
        C["ArgumentParserWithDefaults"]
        D
    end
    
    subgraph "Registered Commands"
        E1["train"]
        E2["evaluate"]
        E3["predict"]
        E4["build-vocab"]
        E5["test-install"]
        E6["print-results"]
        E7["...other commands"]
        
        E --- E1
        E --- E2
        E --- E3
        E --- E4
        E --- E5
        E --- E6
        E --- E7
    end
```

Sources: [allennlp/commands/__init__.py:102-123](), [allennlp/commands/__init__.py:27-53]()

### Command Registration and Discovery

AllenNLP uses a registration pattern to discover and load commands dynamically. Commands are subclasses of the `Subcommand` class and are registered using the `@Subcommand.register()` decorator.

```mermaid
flowchart TD
    A["Subcommand Base Class"] --> |registers| B["Registrable System"]
    B --> C["Subcommand Registry"]
    
    D1["@Subcommand.register('train')"] --> E1["Train class"]
    D2["@Subcommand.register('evaluate')"] --> E2["Evaluate class"]
    D3["@Subcommand.register('predict')"] --> E3["Predict class"]
    
    E1 --> C
    E2 --> C
    E3 --> C
    
    C --> F["main() function"]
    F --> G["Command Execution"]
```

Sources: [allennlp/commands/subcommand.py:15-55](), [allennlp/commands/__init__.py:54-101]()

## Core Commands

### Train Command

The `train` command is one of the most important commands in AllenNLP, allowing users to train models from configuration files.

#### Usage

```
allennlp train CONFIG_PATH -s SERIALIZATION_DIR [OPTIONS]
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `CONFIG_PATH` | Path to the parameter file describing the model |
| `-s, --serialization-dir` | Directory to save the model and logs |
| `-r, --recover` | Recover training from a previous checkpoint |
| `-f, --force` | Overwrite the output directory if it exists |
| `-o, --overrides` | JSON structure to override configuration parameters |
| `--node-rank` | Rank of this node in distributed training |
| `--dry-run` | Show dataset statistics without training |
| `--file-friendly-logging` | Outputs tqdm status on separate lines |

#### Train Command Flow

```mermaid
flowchart TD
    A["train_model_from_args()"] --> B["train_model_from_file()"]
    B --> C["train_model()"]
    C --> D{"distributed?"}
    D -->|"No"| E["_train_worker(rank=0)"]
    D -->|"Yes"| F["mp.spawn(_train_worker)"]
    F --> G["_train_worker(per GPU)"]
    E --> H["TrainModel.from_partial_objects()"]
    G --> H
    H --> I["trainer.train()"]
    I --> J["model.forward()"]
    J --> K["loss computation"]
    K --> L["parameter updates"]
    L --> I
    I --> M["checkpoint/evaluate"]
    M --> N["Return best model"]
```

Sources: [allennlp/commands/train.py:107-187](), [allennlp/commands/train.py:190-354](), [allennlp/commands/train.py:357-536]()

The train command handles:
1. Loading configuration from a file
2. Creating vocabulary and data loaders
3. Building the model
4. Training for the specified number of epochs
5. Saving checkpoints and the best model
6. Handling distributed training across multiple GPUs

### Evaluate Command

The `evaluate` command is used to evaluate trained models on test data.

#### Usage

```
allennlp evaluate MODEL_ARCHIVE INPUT_FILE [OPTIONS]
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `MODEL_ARCHIVE` | Path to an archived trained model |
| `INPUT_FILE` | Path to the file containing evaluation data |
| `--output-file` | Path to write the metrics to as JSON |
| `--predictions-output-file` | Path to write the predictions as JSON lines |
| `--cuda-device` | ID of GPU to use |
| `--batch-size` | Batch size to use during evaluation |
| `--extend-vocab` | Use instances from new dataset to extend vocabulary |
| `--embedding-sources-mapping` | JSON dict mapping embedding modules to pretrained files |

#### Evaluate Command Flow

```mermaid
flowchart TD
    A["evaluate_from_args()"] --> B["evaluate_from_archive()"]
    B --> C["load_archive()"]
    C --> D["model.eval()"]
    B --> E["dataset_reader.read()"]
    E --> F["data_loader"]
    F --> G["evaluator(model, data_loader)"]
    G --> H["compute_metrics()"]
    H --> I["dump_metrics()"]
```

Sources: [allennlp/commands/evaluate.py:134-151](), [allennlp/commands/evaluate.py:152-234](), [allennlp/commands/evaluate.py:234-378]()

### Predict Command

The `predict` command allows users to make predictions with a trained model on new data.

#### Usage

```
allennlp predict MODEL_ARCHIVE INPUT_FILE [OPTIONS]
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `MODEL_ARCHIVE` | Path to an archived trained model |
| `INPUT_FILE` | Path to the input file |
| `--output-file` | Path to output file |
| `--weights-file` | Path that overrides which weights file to use |
| `--batch-size` | Batch size for processing |
| `--silent` | Do not print output to stdout |
| `--cuda-device` | ID of GPU to use |
| `--use-dataset-reader` | Whether to use the model's dataset reader |
| `--predictor` | Specific predictor to use |

#### Predict Command Flow

```mermaid
flowchart TD
    A["_predict()"] --> B["_get_predictor()"]
    B --> C["load_archive()"]
    C --> D["Predictor.from_archive()"]
    A --> E["_PredictManager()"]
    E --> F["manager.run()"]
    F --> G{"use_dataset_reader?"}
    G -->|"Yes"| H["_get_instance_data()"]
    G -->|"No"| I["_get_json_data()"]
    H --> J["predict_instance()/predict_batch_instance()"]
    I --> K["predict_json()/predict_batch_json()"]
    J --> L["_maybe_print_to_console_and_file()"]
    K --> L
```

Sources: [allennlp/commands/predict.py:119-142](), [allennlp/commands/predict.py:144-251](), [allennlp/commands/predict.py:253-272]()

## Other Utility Commands

AllenNLP includes several utility commands for various tasks:

| Command | Description |
|---------|-------------|
| `build-vocab` | Builds a vocabulary from a dataset |
| `test-install` | Tests that AllenNLP is installed correctly |
| `print-results` | Prints results from multiple training runs in CSV format |
| `find-learning-rate` | Finds an optimal learning rate for training |
| `cached-path` | Downloads and caches a file or directory from a URL |
| `push-to-hf` | Pushes a model to the Hugging Face Model Hub |
| `checklist` | Runs behavioral tests on a model |
| `count-instances` | Counts instances in a dataset |

Sources: [allennlp/commands/__init__.py:8-22](), [allennlp/commands/test_install.py:1-49](), [allennlp/commands/print_results.py:1-80]()

## Extending the CLI with Custom Commands

AllenNLP allows users to extend the CLI with custom commands through its plugin system.

### Creating a Custom Command

To create a custom command:

1. Create a subclass of `Subcommand`
2. Implement the `add_subparser` method to define command-specific arguments
3. Register the command with `@Subcommand.register("your-command-name")`

```python
@Subcommand.register("my-command")
class MyCommand(Subcommand):
    def add_subparser(self, parser: argparse._SubParsersAction) -> argparse.ArgumentParser:
        subparser = parser.add_parser(self.name, description="My custom command")
        # Add command-specific arguments
        subparser.set_defaults(func=my_command_function)
        return subparser
```

### Using the Plugin System

To use a custom command from a plugin:

```
allennlp my-command --include-package my_package
```

The `--include-package` flag tells AllenNLP to import the specified package, which can register additional commands.

Sources: [allennlp/commands/__init__.py:64-101](), [allennlp/commands/__init__.py:117-122]()

## Common CLI Patterns

### Configuration Management

Most AllenNLP commands use JSON or Jsonnet configuration files that are loaded into `Params` objects. Configuration can be overridden with the `--overrides` argument:

```
allennlp train config.json -s output --overrides '{"model.dropout": 0.2}'
```

### Distributed Training

The `train` command supports distributed training across multiple GPUs and nodes:

```json
{
  "distributed": {
    "cuda_devices": [0, 1, 2, 3],
    "num_nodes": 2,
    "primary_address": "10.0.0.1",
    "primary_port": 29500
  }
}
```

Sources: [allennlp/commands/train.py:254-317]()

### Model Archiving and Loading

Models are saved as archives (`.tar.gz` files) that include:
- Model weights
- Vocabulary
- Configuration
- Model metadata

These archives can be loaded by the `evaluate` and `predict` commands.

Sources: [allennlp/commands/train.py:344-346]()

## Integration with Other Systems

The CLI can be used in conjunction with other tools:

- **Experiment Tracking**: Output files (metrics.json) can be consumed by experiment tracking systems
- **File Processing Pipelines**: The CLI can be part of larger data processing pipelines
- **Batch Processing**: Commands support batch operations through appropriate arguments

## CLI Environment Setup

The CLI sets up the environment by:

1. Configuring logging
2. Setting random seeds for reproducibility
3. Checking for GPU availability
4. Loading plugins and packages

Sources: [allennlp/common/util.py:226-255]()

## Summary

The AllenNLP Command-Line Interface provides a powerful and flexible way to interact with the library's functionality. Through its registry-based architecture and plugin system, it enables users to train, evaluate, and deploy NLP models without writing Python code, while also allowing for extension and customization.

---

