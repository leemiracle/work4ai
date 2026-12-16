<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robomimic · page 6 Training · fetched 2026-11-13 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/datasets/robomimic_v0.1.md](docs/datasets/robomimic_v0.1.md)
- [docs/tutorials/configs.md](docs/tutorials/configs.md)
- [docs/tutorials/hyperparam_scan.md](docs/tutorials/hyperparam_scan.md)
- [robomimic/scripts/train.py](robomimic/scripts/train.py)
- [robomimic/utils/dataset.py](robomimic/utils/dataset.py)
- [robomimic/utils/train_utils.py](robomimic/utils/train_utils.py)
- [setup.py](setup.py)

</details>



This page documents the training system in robomimic, which is responsible for training imitation learning and offline reinforcement learning algorithms on datasets of demonstrations. The training system handles data loading, model creation, training loops, evaluation, and model checkpointing.

For information about configuring specific algorithms, see [Algorithms](#5) and its subpages. For details about hyperparameter tuning, see [Hyperparameter Tuning](#6.2).

## Overview

The robomimic training system provides a standardized pipeline for training models on demonstration datasets. It handles:

- Loading and preprocessing datasets
- Creating models based on algorithm configurations
- Running training loops with batch sampling
- Evaluating models through environment rollouts
- Logging metrics and saving model checkpoints

```mermaid
flowchart TB
    subgraph "Training System"
        Config["Configuration"]
        Dataset["Dataset Loading"]
        Model["Model Creation"]
        Training["Training Loop"]
        Eval["Evaluation"]
        Logging["Logging and Checkpointing"]
    end

    Config --> Dataset
    Config --> Model
    Config --> Training
    Config --> Eval
    Config --> Logging
    Dataset --> Training
    Model --> Training
    Training --> Eval
    Eval --> Logging
    Training --> Logging
```

Sources: [robomimic/scripts/train.py:45-329](), [examples/train_bc_rnn.py:1-462]()

## Training Workflow

The standard workflow for training a model in robomimic consists of these steps:

1. Create a configuration (either programmatically or via JSON)
2. Load datasets and create dataloaders
3. Initialize the algorithm/model
4. Run the training loop, which includes:
   - Training on batches
   - Validating on the validation set
   - Evaluating in environments through rollouts
   - Saving checkpoints based on performance metrics

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Dataset as "Dataset"
    participant Algo as "Algorithm"
    participant Env as "Environment"
    participant Logger as "Logger"
    
    Config->>Dataset: Configure dataset parameters
    Config->>Algo: Create algorithm with config
    
    loop For each epoch
        Dataset->>Algo: Sample batches
        Algo->>Algo: process_batch_for_training()
        Algo->>Algo: train_on_batch()
        
        alt If validation is enabled
            Dataset->>Algo: Sample validation batches
            Algo->>Algo: Validate with batches
        end
        
        alt If rollout is enabled
            Algo->>Env: get_action()
            Env->>Algo: Return observation, reward, done
            Algo->>Logger: Log rollout metrics
        end
        
        alt If checkpoint conditions met
            Algo->>Logger: Save model checkpoint
        end
    end
```

Sources: [robomimic/scripts/train.py:195-326]()

## Running Training

Training can be launched using the `train.py` script or programmatically from Python. The preferred way is using the script with an external JSON configuration file:

```bash
# Using a JSON config file
python scripts/train.py --config /path/to/config.json

# Specifying dataset path
python scripts/train.py --config /path/to/config.json --dataset /path/to/dataset.hdf5

# Debug mode for quick testing
python scripts/train.py --config /path/to/config.json --debug
```

You can also create configurations programmatically and launch training, as shown in the example scripts.

Sources: [robomimic/scripts/train.py:332-427](), [examples/train_bc_rnn.py:342-462]()

## Training Configuration

The training configuration controls all aspects of the training process:

### Core Training Parameters

| Parameter | Description |
|-----------|-------------|
| `train.data` | Path to the dataset HDF5 file |
| `train.output_dir` | Directory for saving models and logs |
| `train.num_epochs` | Number of training epochs |
| `train.batch_size` | Batch size for training |
| `train.num_data_workers` | Number of data loading workers |
| `train.seed` | Random seed for reproducibility |

### Dataset Configuration

| Parameter | Description |
|-----------|-------------|
| `train.hdf5_cache_mode` | Caching mode for HDF5 dataset (`all`, `low_dim`, `None`) |
| `train.hdf5_use_swmr` | Whether to use SWMR (Single Writer Multiple Reader) mode |
| `train.hdf5_normalize_obs` | Whether to normalize observations |
| `train.hdf5_filter_key` | Filter key for selecting training data |
| `train.hdf5_validation_filter_key` | Filter key for selecting validation data |
| `train.seq_length` | Sequence length for RNN training |

### Checkpoint Configuration

| Parameter | Description |
|-----------|-------------|
| `experiment.save.enabled` | Whether to save model checkpoints |
| `experiment.save.every_n_seconds` | Save model every N seconds |
| `experiment.save.every_n_epochs` | Save model every N epochs |
| `experiment.save.on_best_validation` | Save models with best validation score |
| `experiment.save.on_best_rollout_return` | Save models with best rollout return |
| `experiment.save.on_best_rollout_success_rate` | Save models with best success rate |

### Rollout Configuration

| Parameter | Description |
|-----------|-------------|
| `experiment.rollout.enabled` | Whether to perform rollout evaluation |
| `experiment.rollout.n` | Number of rollouts per evaluation |
| `experiment.rollout.horizon` | Maximum horizon for rollouts |
| `experiment.rollout.rate` | Do rollouts every N epochs |
| `experiment.rollout.terminate_on_success` | End rollout early on success |

Sources: [examples/train_bc_rnn.py:29-187](), [robomimic/scripts/train.py:350-373]()

## The Training Loop

The core training loop iterates through epochs and processes batches of data:

```mermaid
flowchart TD
    Start["Start Training"] --> LoadData["Load Dataset"]
    LoadData --> CreateModel["Create Algorithm Model"]
    CreateModel --> A["For each epoch"]
    
    subgraph "Training Epoch"
        A --> SampleBatch["Sample Training Batch"]
        SampleBatch --> B["Process Batch"]
        B --> C["Train on Batch"]
        C --> D["Log Metrics"]
        D --> OnEpochEnd["On Epoch End"]
    end
    
    subgraph "Validation"
        OnEpochEnd --> E{"Validation Enabled?"}
        E -->|Yes| F["Sample Validation Batch"]
        F --> G["Validate on Batch"]
        G --> H["Log Validation Metrics"]
        E -->|No| I["Skip Validation"]
        H --> I
    end
    
    subgraph "Rollout Evaluation"
        I --> J{"Rollout Enabled?"}
        J -->|Yes| K["Create RolloutPolicy"]
        K --> L["Run Rollouts in Environment"]
        L --> M["Log Rollout Metrics"]
        J -->|No| N["Skip Rollouts"]
        M --> N
    end
    
    subgraph "Checkpoint Saving"
        N --> O{"Should Save Checkpoint?"}
        O -->|Yes| P["Save Model Checkpoint"]
        O -->|No| Q["Skip Saving"]
        P --> Q
    end
    
    Q --> R{"More Epochs?"}
    R -->|Yes| A
    R -->|No| End["End Training"]
```

Sources: [robomimic/scripts/train.py:195-326](), [examples/simple_train_loop.py:117-171]()

## Training Process Details

### 1. Dataset Loading

The training system uses the `SequenceDataset` class to load data from HDF5 files. It supports:

- Loading specific observation keys
- Frame stacking
- Sequence sampling for RNN training
- Filtering demonstrations
- Caching data in memory for speed

Data is then batched using PyTorch's `DataLoader` for efficient processing.

### 2. Batch Processing

Each algorithm implements a `process_batch_for_training` method that prepares the input batch for training by:

- Filtering relevant keys
- Converting to proper data types
- Moving data to the appropriate device
- Reshaping for algorithm-specific needs

### 3. Model Training

The core training happens in the algorithm's `train_on_batch` method, which:

- Performs forward passes through the model
- Calculates losses
- Updates model weights via backpropagation

For hierarchical algorithms like HBC and IRIS, this may involve training multiple components (e.g., a planner model and an actor model).

```mermaid
flowchart LR
    Batch["Batch Data"] --> ProcessBatch["process_batch_for_training()"]
    ProcessBatch --> TrainBatch["train_on_batch()"]
    TrainBatch --> LogInfo["log_info()"]
    
    subgraph "Algorithm-specific Training"
        TrainBatch --> ForwardPass["Model Forward Pass"]
        ForwardPass --> ComputeLoss["Compute Loss"]
        ComputeLoss --> Backprop["Backpropagation"]
        Backprop --> UpdateWeights["Update Weights"]
    end
```

Sources: [robomimic/algo/hbc.py:129-212](), [robomimic/algo/iris.py:125-183](), [examples/simple_train_loop.py:117-171]()

### 4. Evaluation

Models are evaluated in two ways:

1. **Validation**: Running forward passes on a held-out validation set without weight updates
2. **Rollouts**: Deploying the model in the environment to see how it performs on the actual task

Rollout evaluation is particularly important as it measures the model's ability to generalize to the real environment and complete tasks successfully.

### 5. Checkpoint Saving

The system saves model checkpoints based on configurable criteria:

- Regularly at fixed intervals (by epoch or time)
- When achieving best validation loss
- When achieving best rollout performance (return or success rate)

These checkpoints include the model parameters, observation normalization statistics, and metadata needed to deploy the model.

Sources: [robomimic/scripts/train.py:208-319]()

## Running Training on Different Datasets

robomimic supports training on various dataset types, including:

### robosuite Datasets

For robot manipulation tasks, robosuite datasets need to have observations extracted before training:

```bash
# Extract observations from states
python scripts/dataset_states_to_obs.py --dataset /path/to/demo.hdf5 --output_name low_dim.hdf5 --done_mode 2
```

Then train using the processed dataset:

```bash
python scripts/train.py --config /path/to/config.json --dataset /path/to/low_dim.hdf5
```

### MoMaRT Datasets

For mobile manipulation tasks, the configuration needs to be adapted for image observations:

```python
config.train.num_data_workers = 2  # More workers for image processing
config.train.hdf5_cache_mode = "low_dim"  # Cache only non-image data
config.train.batch_size = 4  # Smaller batch size for images
```

Sources: [examples/train_bc_rnn.py:192-326](), [docs/datasets/robosuite.md:49-92]()

## Training System Architecture

The training system interfaces with multiple components of the robomimic framework:

```mermaid
flowchart TB
    subgraph "Training System"
        direction TB
        Config["Configuration System"]
        TrainScript["train.py Script"]
        TrainLoop["Training Loop"]
        Evaluation["Evaluation System"]
        Checkpointing["Checkpoint System"]
    end
    
    subgraph "Data Management"
        direction TB
        HDF5["HDF5 Dataset"]
        SeqDataset["SequenceDataset"]
        DataLoader["PyTorch DataLoader"]
    end
    
    subgraph "Models"
        direction TB
        AlgoFactory["algo_factory()"]
        Algorithms["BC/BC-RNN/HBC/IRIS/BCQ/..."]
        ObsEncoder["Observation Encoders"]
        Networks["Policy/Value Networks"]
    end
    
    subgraph "Environment"
        direction TB
        EnvUtils["Environment Utilities"]
        EnvBase["EnvBase Interface"]
        EnvWrappers["Environment Wrappers"]
    end
    
    Config --> TrainScript
    TrainScript --> TrainLoop
    TrainLoop --> Evaluation
    TrainLoop --> Checkpointing
    
    HDF5 --> SeqDataset
    SeqDataset --> DataLoader
    DataLoader --> TrainLoop
    
    Config --> AlgoFactory
    AlgoFactory --> Algorithms
    Algorithms --> ObsEncoder
    Algorithms --> Networks
    Algorithms --> TrainLoop
    
    EnvUtils --> EnvBase
    EnvBase --> EnvWrappers
    EnvWrappers --> Evaluation
```

Sources: [robomimic/scripts/train.py:45-132](), [robomimic/envs/env_base.py:1-242]()

## Debugging and Troubleshooting

### Debug Mode

For quick testing of training setups, use the `--debug` flag:

```bash
python scripts/train.py --config /path/to/config.json --debug
```

This will:
- Reduce epochs to 2
- Limit gradient steps per epoch to 3
- Reduce rollout count and horizon
- Use a temporary output directory

### Common Issues

- **Out of Memory**: Reduce batch size or image resolution
- **Slow Training**: Check `hdf5_cache_mode` (set to `"all"` for speed if memory allows)
- **Poor Performance**: Check normalization settings and observation keys

Sources: [robomimic/scripts/train.py:352-373](), [examples/train_bc_rnn.py:390-402]()

## Conclusion

The robomimic training system provides a flexible framework for training imitation learning and offline reinforcement learning algorithms. By configuring the various components appropriately, you can train models on different datasets, algorithms, and environments.

For more advanced usage, explore:
- [Hyperparameter Tuning](#6.2) for sweeping configuration settings
- [Algorithms](#5) for algorithm-specific configurations

---

