<!-- source: DeepWiki mcp.deepwiki.com · repo Rikorose/DeepFilterNet · page 5 Training System · fetched 2026-11-25 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DeepFilterNet/df/loss.py](DeepFilterNet/df/loss.py)
- [DeepFilterNet/df/stoi.py](DeepFilterNet/df/stoi.py)
- [DeepFilterNet/df/train.py](DeepFilterNet/df/train.py)
- [scripts/copy_datadir.py](scripts/copy_datadir.py)
- [scripts/has_continue_file.py](scripts/has_continue_file.py)
- [scripts/sbatch_test_voicebank.sh](scripts/sbatch_test_voicebank.sh)
- [scripts/sbatch_train.sh](scripts/sbatch_train.sh)
- [scripts/set_batch_size.py](scripts/set_batch_size.py)
- [scripts/setup_env.sh](scripts/setup_env.sh)

</details>



## Overview and Purpose

The Training System for DeepFilterNet provides a comprehensive framework for training speech enhancement neural networks. This system handles data loading, model optimization, loss calculation, and evaluation of model performance during training.

This document covers the core training pipeline, optimization strategies, and configuration options used to train DeepFilterNet models. For information about the neural network architecture, see [Neural Network Models](#4) and for information about the specific loss functions, see [Loss Functions](#5.1).

Sources: [DeepFilterNet/df/train.py:46-322]()

## Training Architecture

The training system consists of several interconnected components that work together to efficiently train speech enhancement models. The following diagram illustrates the high-level architecture:

```mermaid
flowchart TD
    subgraph "Configuration"
        config["Config System\nTraining/Loss Parameters"]
        CmdArgs["Command Line Arguments"]
    end
    
    subgraph "Data Pipeline"
        DataLoader["PytorchDataLoader\nlibdfdata"]
        Augment["Data Augmentations\nReverb, Clipping, etc."]
        Batch["Batch Processing"]
    end
    
    subgraph "Training Loop"
        Epoch["run_epoch()\nTraining Iterations"]
        Forward["Model Forward Pass\nERB, Mask, DF"]
        Loss["Loss Calculation\nMulti-Component Loss"]
        Backward["Backpropagation\nGradient Clipping"]
        Optim["Optimizer Step\nAdam/AdamW"]
    end
    
    subgraph "Optimization"
        LRScheduler["Learning Rate Scheduler\ncosine_scheduler()"]
        WDScheduler["Weight Decay Scheduler"]
    end
    
    subgraph "Checkpointing"
        Save["write_cp()\nSave Checkpoint"]
        Load["load_model()\nLoad Checkpoint"]
        EarlyStopping["Early Stopping\ncheck_patience()"]
    end
    
    subgraph "Evaluation"
        Metrics["Metrics Calculation\nLoss, STOI, SDR"]
        LogMetrics["log_metrics()\nSummary Writing"]
    end
    
    CmdArgs --> config
    config --> DataLoader
    config --> Optim
    config --> LRScheduler
    config --> Loss
    
    DataLoader --> Augment
    Augment --> Batch
    Batch --> Epoch
    
    Epoch --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Optim
    Optim --> Epoch
    
    LRScheduler --> Optim
    WDScheduler --> Optim
    
    Epoch --> Metrics
    Metrics --> LogMetrics
    Epoch --> Save
    Load --> Epoch
    Metrics --> EarlyStopping
    EarlyStopping --> Epoch
```

Sources: [DeepFilterNet/df/train.py:46-322](), [DeepFilterNet/df/train.py:324-457]()

## Training Workflow

The training system follows a structured workflow to train and evaluate DeepFilterNet models:

```mermaid
sequenceDiagram
    participant CLI as Command Line Interface
    participant Config as Configuration System
    participant Data as Data Loader
    participant Train as Training Loop
    participant Model as DeepFilterNet Model
    participant Loss as Loss Functions
    participant CP as Checkpoint System
    
    CLI->>Config: Parse arguments and load config
    Config->>Data: Configure data pipeline
    Config->>Model: Load or initialize model
    Config->>Loss: Set up loss components
    
    loop For each epoch
        Train->>Data: Request batch
        Data->>Data: Load and augment data
        Data->>Train: Return batch
        Train->>Model: Forward pass
        Model->>Train: Return enhanced audio
        Train->>Loss: Calculate losses
        Loss->>Train: Return combined loss
        Train->>Model: Backpropagate gradients
        Train->>Model: Update parameters
        
        alt Validation frequency reached
            Train->>Data: Request validation batch
            Train->>Model: Evaluation mode
            Model->>Train: Return predictions
            Train->>Loss: Calculate validation metrics
            Train->>CP: Save checkpoint if improved
            CP->>CP: Check early stopping criteria
        end
    end
    
    Train->>CP: Load best model
    Train->>Data: Request test batch
    Train->>Model: Final evaluation
    Train->>CLI: Report final metrics
```

Sources: [DeepFilterNet/df/train.py:46-322]()

## Command Line Interface

The training system is invoked through a command line interface that accepts several key arguments:

| Argument | Description | Required |
|----------|-------------|----------|
| `data_config_file` | Path to dataset configuration file | Yes |
| `data_dir` | Directory containing HDF5 data files | Yes |
| `base_dir` | Directory to store logs and checkpoints | Yes |
| `--host-batchsize-config` | Path to host-specific batch size configuration | No |
| `--no-resume` | Disable checkpoint resumption | No |
| `--log-level` | Logger verbosity level | No |
| `--debug` | Enable debug mode | No |

Sources: [DeepFilterNet/df/train.py:50-74](), [scripts/sbatch_train.sh:187-193]()

## Data Loading System

The data loading system uses the `PytorchDataLoader` from the `libdfdata` Rust library, providing efficient data loading and preprocessing for training:

```mermaid
flowchart LR
    subgraph "Data Sources"
        HDF5Files["HDF5 Audio Files"]
        DsConfig["Dataset Configuration"]
    end
    
    subgraph "DataLoader"
        LoadData["Load Audio"]
        STFT["Compute STFT"]
        ERB["ERB Features"]
        Spec["Spectral Features"]
        Augmentations["Apply Augmentations\nReverb, Clipping, etc."]
        BatchForm["Form Mini-batches"]
    end
    
    subgraph "Training Input"
        NoisySpec["Noisy Spectrogram"]
        CleanSpec["Clean Spectrogram"]
        Features["ERB/Spectral Features"]
        SNR["Ground Truth SNRs"]
    end
    
    HDF5Files --> LoadData
    DsConfig --> LoadData
    LoadData --> STFT
    STFT --> ERB
    STFT --> Spec
    LoadData --> Augmentations
    Augmentations --> STFT
    ERB --> BatchForm
    Spec --> BatchForm
    STFT --> BatchForm
    
    BatchForm --> NoisySpec
    BatchForm --> CleanSpec
    BatchForm --> Features
    BatchForm --> SNR
```

Key features of the data loading system:

- Data is stored in HDF5 files containing clean speech, noise, and room impulse responses
- On-the-fly mixing of speech and noise at various SNR levels
- Augmentations include reverb, clipping, bandwidth extension, and more
- Efficient loading with prefetching and parallel processing
- Support for copying data to local storage for faster access

Sources: [DeepFilterNet/df/train.py:137-168](), [scripts/copy_datadir.py:153-232]()

## Optimization Strategy

The training system employs several optimization strategies to improve training efficiency and effectiveness:

### Optimizer Configuration

The system supports multiple optimizer types with configurable parameters:

| Optimizer | Parameters |
|-----------|------------|
| Adam      | Learning rate, weight decay, betas, amsgrad |
| AdamW     | Learning rate, weight decay, betas, amsgrad |
| SGD       | Learning rate, momentum, nesterov, weight decay |
| RMSprop   | Learning rate, momentum, weight decay |

Sources: [DeepFilterNet/df/train.py:474-512]()

### Learning Rate Scheduling

The learning rate is managed through a cosine scheduler that supports:

- Warmup periods with configurable initial values
- Cycle length and multiplier for repeated cycles
- Customizable minimum learning rate

```mermaid
graph LR
    subgraph "LR Schedule Parameters"
        warmup["Warmup Epochs"]
        lr["Base Learning Rate"]
        lr_min["Minimum LR"]
        cycle_mul["Cycle Multiplier"]
        cycle_decay["Cycle Decay"]
    end
    
    subgraph "Scheduler Components"
        setup_lrs["setup_lrs()"]
        cosine["cosine_scheduler()"]
        apply["Apply to Optimizer"]
    end
    
    warmup --> setup_lrs
    lr --> setup_lrs
    lr_min --> setup_lrs
    cycle_mul --> setup_lrs
    cycle_decay --> setup_lrs
    
    setup_lrs --> cosine
    cosine --> apply
```

Sources: [DeepFilterNet/df/train.py:515-536]()

### Weight Decay Scheduling

Similar to learning rate, weight decay can also be scheduled:

- Configurable starting and ending values
- Cosine schedule between start and end values

Sources: [DeepFilterNet/df/train.py:539-553]()

### Batch Size Scheduling

The system supports dynamic batch size scheduling during training:

- Gradually increase batch size as training progresses
- Define schedule points with epoch/batch size pairs
- Automatically updates learning rate scheduling to match

Sources: [DeepFilterNet/df/train.py:170-186](), [DeepFilterNet/df/train.py:232-246]()

## Training Loop

The core of the training system is the `run_epoch()` function, which handles the execution of a single training, validation, or test epoch:

```mermaid
flowchart TD
    Start["Start Epoch"] --> SetMode["Set Model Mode\ntrain() or eval()"]
    SetMode --> LoadBatch["Load Next Batch"]
    LoadBatch --> ForwardPass["Forward Pass\nmodel.forward()"]
    ForwardPass --> ComputeLoss["Compute Loss\nlosses.forward()"]
    
    ComputeLoss --> IsTraining{"Is Training?"}
    IsTraining -- Yes --> Backward["Backward Pass\nerr.backward()"]
    IsTraining -- No --> LogMetrics["Log Metrics"]
    
    Backward --> ClipGradients["Clip Gradients\nclip_grad_norm_()"]
    ClipGradients --> OptStep["Optimizer Step\nopt.step()"]
    OptStep --> DetachHidden["Detach Hidden States"]
    DetachHidden --> LogFreq{"Log Frequency\nReached?"}
    
    LogFreq -- Yes --> LogMetrics
    LogFreq -- No --> NextBatch{"More\nBatches?"}
    LogMetrics --> NextBatch
    
    NextBatch -- Yes --> LoadBatch
    NextBatch -- No --> EndEpoch["End Epoch\nReturn Average Loss"]
```

Key aspects of the training loop:

1. Model state is set to training or evaluation mode
2. Data batches are loaded from the DataLoader
3. Forward pass processes inputs through the model
4. Loss is computed from model outputs
5. For training, gradients are computed and parameters updated
6. Gradient clipping prevents exploding gradients
7. Metrics are logged at configurable intervals
8. Hidden states are detached for RNN stability

Sources: [DeepFilterNet/df/train.py:324-457]()

## Loss System

The loss system combines multiple specialized loss components to train the model effectively:

```mermaid
flowchart LR
    subgraph "Input"
        Clean["Clean Audio"]
        Noisy["Noisy Audio"] 
        Enhanced["Enhanced Audio"]
        Mask["Estimated Mask"]
        LSNR["Local SNR Estimate"]
    end
    
    subgraph "Loss Components"
        MaskL["MaskLoss\nCompares masks"]
        SpecL["SpectralLoss\nMagnitude + Complex"]
        MRSpecL["MultiResSpecLoss\nMulti-resolution STFT"]
        SDRL["SdrLoss\nSignal-to-Distortion Ratio"]
        LSNRL["LocalSnrLoss\nSNR Estimation"]
    end
    
    subgraph "Output"
        CombLoss["Combined Loss"]
    end
    
    Clean --> MaskL
    Noisy --> MaskL
    Mask --> MaskL
    
    Clean --> SpecL
    Enhanced --> SpecL
    
    Clean --> MRSpecL
    Enhanced --> MRSpecL
    
    Clean --> SDRL
    Enhanced --> SDRL
    
    LSNR --> LSNRL
    
    MaskL --> CombLoss
    SpecL --> CombLoss
    MRSpecL --> CombLoss
    SDRL --> CombLoss
    LSNRL --> CombLoss
```

Each loss component is configurable through the configuration system, allowing flexible experimentation with different loss combinations.

Sources: [DeepFilterNet/df/loss.py:749-804](), [DeepFilterNet/df/train.py:460-471]()

## Checkpointing and Resumption

The training system includes robust checkpointing and resumption capabilities:

- Regular checkpoints saved during training
- Best model tracking based on validation metrics
- Early stopping to prevent overfitting
- Training resumption from interruptions
- Support for scheduled job termination and resubmission

```mermaid
flowchart TD
    Training["Training Loop"] --> SaveCP["Save Checkpoint\nwrite_cp()"]
    SaveCP --> BestModel{"Improved\nMetric?"}
    BestModel -- Yes --> SaveBest["Save as Best Model"]
    BestModel -- No --> PatienceCheck{"Patience\nExceeded?"}
    SaveBest --> PatienceCheck
    
    PatienceCheck -- Yes --> StopTraining["Stop Training"]
    PatienceCheck -- No --> ContinueTraining["Continue Training"]
    
    TimeOut["Timeout Signal\nSIGUSR1"] --> HandleSignal["Signal Handler"]
    HandleSignal --> WriteContinueFile["Write Continue File"]
    WriteContinueFile --> ExitTraining["Exit Training"]
    ExitTraining --> CheckContinue["Check Continue File"]
    CheckContinue -- Exists --> Resubmit["Resubmit Job"]
    CheckContinue -- Not Found --> End["End Training"]
```

Sources: [DeepFilterNet/df/train.py:267-288](), [scripts/sbatch_train.sh:145-180](), [scripts/has_continue_file.py:7-18]()

## Evaluation During Training

The training system regularly evaluates model performance using various metrics:

| Metric | Description |
|--------|-------------|
| Loss   | Combined training loss |
| STOI   | Short-Time Objective Intelligibility |
| SDR    | Signal-to-Distortion Ratio |
| Component Losses | Individual loss component values |
| SNR-specific metrics | Metrics calculated per input SNR level |

Evaluation happens at the end of each epoch on both validation and test sets, and metrics are logged for monitoring training progress.

Sources: [DeepFilterNet/df/loss.py:814-862](), [DeepFilterNet/df/stoi.py:163-231]()

## Cluster Training Support

The training system supports deployment on compute clusters using SLURM:

- Host-specific batch size configuration
- Data copying to local storage for faster access
- Graceful handling of job time limits
- Automatic job resubmission
- Resource specification (CPU, GPU, memory)

```mermaid
flowchart TD
    Submit["sbatch_train.sh\nJob Submission"] --> Setup["Setup Environment"]
    Setup --> CopyData["Copy Data to Local Storage"]
    CopyData --> StartTraining["Start Training Script"]
    StartTraining --> TrainingRunning["Training Running"]
    
    TimeLimit["Time Limit Approaching"] --> SendSignal["Send SIGUSR1 Signal"]
    SendSignal --> HandleSignal["Signal Handler"]
    HandleSignal --> TrainingScript["Training Script"]
    TrainingScript --> WriteContinue["Write Continue File"]
    WriteContinue --> Exit["Exit Training"]
    
    Exit --> CheckContinue["Check for Continue File"]
    CheckContinue -- Exists --> Resubmit["Resubmit Job"]
    CheckContinue -- Not Found --> CleanupData["Cleanup Data"]
    Resubmit --> NewJob["New Job Starts"]
    
    TrainingRunning -- Completes --> CleanupData
```

Sources: [scripts/sbatch_train.sh:1-200](), [scripts/setup_env.sh:1-109](), [scripts/copy_datadir.py:153-232]()

## Configuration System

The training system uses a flexible configuration system that manages all training parameters:

- Configuration files store default parameters
- Command-line overrides for experimentation
- Host-specific configurations for different hardware
- Environment variable integration
- Automatic saving of configurations used for training

Key configuration categories include:

1. **Training Parameters**: Batch size, epochs, learning rates
2. **Model Configuration**: Architecture, layers, dimensions
3. **Loss Components**: Weights for different loss terms
4. **Data Augmentation**: Augmentation probabilities and parameters
5. **Optimization**: Optimizer type, momentum, weight decay

Sources: [DeepFilterNet/df/train.py:90-92](), [scripts/set_batch_size.py:8-98]()

## Debug and Monitoring Features

The training system includes several features to aid debugging and monitoring:

- Configurable logging levels (trace, debug, info, error)
- Timing logs for data loading and processing
- Gradient clipping and anomaly detection
- Example audio summary writing
- NaN checking and reporting
- Detailed component-wise loss reporting

Sources: [DeepFilterNet/df/train.py:423-456](), [DeepFilterNet/df/train.py:557-593]()

---

