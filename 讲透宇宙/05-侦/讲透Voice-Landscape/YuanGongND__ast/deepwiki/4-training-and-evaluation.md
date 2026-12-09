<!-- source: DeepWiki mcp.deepwiki.com · repo YuanGongND/ast · page 4 Training and Evaluation · fetched 2026-12-09 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/run.py](src/run.py)
- [src/traintest.py](src/traintest.py)

</details>



This page documents the training and evaluation pipeline for the Audio Spectrogram Transformer (AST) model. It covers the core training process, evaluation methodologies, optimization techniques, and dataset-specific considerations. For information about the AST model architecture, see [AST Model Architecture](#2), and for details about data preprocessing, see [Data Processing Pipeline](#3).

## Training Pipeline Overview

The AST training pipeline follows a standard deep learning training paradigm with several enhancements for audio classification tasks. The process begins with the entry point in `run.py`, which sets up the model and dataset, followed by the main training loop managed by `traintest.py`.

```mermaid
flowchart TD
    A["Entry Point<br>run.py"] --> B["Parse Command-line<br>Arguments"]
    B --> C["Initialize AST Model"]
    B --> D["Set up DataLoaders"]
    C --> E["Training Loop<br>traintest.py"]
    D --> E
    
    E --> F["Epoch Iteration"]
    F --> G["Batch Processing"]
    G --> H["Forward Pass"]
    H --> I["Loss Calculation"]
    I --> J["Backward Pass"]
    J --> K["Optimizer Step"]
    K --> L["Learning Rate<br>Updates"]
    
    F --> M["Validation"]
    M --> N["Checkpoint Management"]
    N --> O["Weight Averaging<br>(Optional)"]
    N --> P["Ensemble Validation<br>(Optional)"]
    
    M --> Q["Calculate Metrics<br>(mAP, Accuracy, AUC)"]
    Q --> R["Track Best Model"]
```

Sources: [src/run.py:138-143](), [src/traintest.py:20-246]()

## Initialization Phase

The initialization phase prepares all necessary components for training:

1. **Model Initialization**: The AST model is created with the specified parameters and moved to the available device (GPU or CPU)
2. **Optimizer Setup**: Adam optimizer is used with configurable learning rate
3. **Loss Function**: Either Binary Cross-Entropy (BCE) or Cross-Entropy (CE) loss, depending on the task
4. **Learning Rate Scheduler**: Multi-step scheduler with configurable decay parameters
5. **Mixed Precision Training**: Gradient scaler is set up for mixed precision training

```python
# Model initialization
audio_model = models.ASTModel(label_dim=args.n_class, 
                              fstride=args.fstride, 
                              tstride=args.tstride, 
                              input_fdim=128,
                              input_tdim=args.audio_length, 
                              imagenet_pretrain=args.imagenet_pretrain,
                              audioset_pretrain=args.audioset_pretrain, 
                              model_size='base384')

# Optimizer setup
optimizer = torch.optim.Adam(trainables, args.lr, weight_decay=5e-7, betas=(0.95, 0.999))

# Loss function
if args.loss == 'BCE':
    loss_fn = nn.BCEWithLogitsLoss()
elif args.loss == 'CE':
    loss_fn = nn.CrossEntropyLoss()

# Learning rate scheduler
scheduler = torch.optim.lr_scheduler.MultiStepLR(
    optimizer, 
    list(range(args.lrscheduler_start, 1000, args.lrscheduler_step)),
    gamma=args.lrscheduler_decay
)

# For mixed precision training
scaler = GradScaler()
```

Sources: [src/run.py:133-135](), [src/traintest.py:47-65](), [src/traintest.py:95]()

## Training Loop

The training loop processes data in batches and updates the model parameters. The implementation includes:

1. **Batch Processing**: Load audio spectrograms and corresponding labels
2. **Learning Rate Warmup**: Optional warmup phase where learning rate increases linearly
3. **Mixed Precision Forward Pass**: Using PyTorch's automatic mixed precision for efficiency
4. **Loss Calculation**: Compute loss depending on the task (classification or tagging)
5. **Gradient Scaling**: Scale gradients to prevent underflow in mixed precision training
6. **Optimization Step**: Update model parameters using the optimizer
7. **Metrics Tracking**: Monitor loss, timing information, and other statistics

```mermaid
flowchart LR
    A["Audio Batch<br>Input"] --> B["Move to GPU"]
    B --> C["Forward Pass<br>with autocast"]
    C --> D["Loss<br>Calculation"]
    D --> E["Gradient Scaling<br>& Backprop"]
    E --> F["Optimizer<br>Step"]
    F --> G["Scaler<br>Update"]
    
    H["Learning Rate<br>Scheduler"] --> I["Warmup<br>(Steps ≤ 1000)"]
    I --> |"Yes"| J["Linear LR<br>Increase"]
    I --> |"No"| K["Standard LR<br>Schedule"]
    J --> F
    K --> F
```

Sources: [src/traintest.py:101-168]()

## Evaluation Methods

The AST framework implements several evaluation approaches to assess model performance:

### Standard Validation

After each training epoch, the model is evaluated on the validation set:

1. Model is switched to evaluation mode
2. Forward passes are performed without gradient calculation
3. Predictions are collected and compared to ground truth
4. Performance metrics are calculated (mAP, accuracy, AUC, etc.)
5. Results are saved for monitoring and model selection

Sources: [src/traintest.py:272-320]()

### Weight Averaging (WA)

Weight averaging combines model weights from multiple checkpoints to create a more robust model:

1. Loads model checkpoints from a range of epochs
2. Computes the average of model weights across these checkpoints
3. Creates a new model with the averaged weights
4. Evaluates the weight-averaged model on the validation set

This technique helps reduce model variance and often leads to better generalization.

Sources: [src/traintest.py:340-366]()

### Ensemble Validation

Ensemble validation combines predictions from models at different epochs:

1. During training, predictions from each epoch are saved
2. A cumulative average of predictions is maintained
3. Performance metrics are calculated using the averaged predictions
4. This provides a smoothed performance estimate as training progresses

Sources: [src/traintest.py:322-338]()

## Checkpoint Management

The AST training pipeline includes comprehensive checkpoint management:

1. **Regular Checkpoints**: Save model state after each epoch
2. **Best Model Tracking**: Keep track of the model with the best performance
3. **Optimizer State**: Save optimizer state for training resumption
4. **Weight-Averaged Model**: Save the weight-averaged model when applicable
5. **Prediction Storage**: Save model predictions for later analysis or ensemble creation

```mermaid
flowchart TD
    A["Training<br>Loop"] --> B{"Validation<br>Completed"}
    B --> C["Save Current<br>Model Checkpoint"]
    C --> D{"Is Best<br>Performance?"}
    D --> |"Yes"| E["Save as<br>Best Model"]
    D --> |"No"| F["Continue<br>Training"]
    
    G["Weight<br>Averaging"] --> H["Load Models<br>from Epochs"]
    H --> I["Average<br>Weights"]
    I --> J["Save Weight-<br>Averaged Model"]
    J --> K["Evaluate<br>WA Model"]
```

Sources: [src/traintest.py:219-226](), [src/traintest.py:340-366]()

## Performance Metrics

AST uses different metrics depending on the task and dataset:

| Metric | Description | Use Case |
|--------|-------------|----------|
| mAP (mean Average Precision) | Main metric for multi-label classification | AudioSet |
| Accuracy | Percentage of correctly classified samples | ESC-50, Speech Commands |
| AUC (Area Under ROC Curve) | Measures discrimination ability | All datasets |
| d-prime | Sensitivity index derived from AUC | All datasets |
| Precision/Recall | At various operating points | All datasets |

The training pipeline computes and logs these metrics after each validation phase, and maintains records of the best-performing models according to the main metric.

Sources: [src/traintest.py:177-196](), [src/traintest.py:309-312]()

## Training Optimization Techniques

Several techniques are implemented to improve training efficiency and model performance:

### Learning Rate Scheduling

The AST training pipeline implements multi-step learning rate scheduling, where the learning rate decreases according to a predefined schedule. This helps the model converge to better minima.

```mermaid
flowchart LR
    A["Initial Learning<br>Rate"] --> B["Optional<br>Warmup Phase"]
    B --> C["Multi-Step<br>Decay"]
    C --> D["Final Learning<br>Rate"]
    
    subgraph "Learning Rate Schedule"
        E["Epoch"] --> F["LR Scheduler<br>Check"]
        F --> |"At scheduled epoch"| G["Reduce LR<br>by decay factor"]
        F --> |"Not scheduled"| H["Maintain<br>current LR"]
    end
```

Sources: [src/traintest.py:62](), [src/traintest.py:227]()

### Mixed Precision Training

AST uses mixed precision training via PyTorch's autocast and GradScaler:

1. Forward and backward passes use lower precision (FP16) where appropriate
2. Loss values are scaled to prevent underflow in gradients
3. This approach provides faster training while maintaining numerical stability

Sources: [src/traintest.py:126-142]()

### Data Augmentation

Although not directly part of the training loop, AST leverages several data augmentation techniques that enhance training:

1. **SpecAugment**: Frequency and time masking of spectrograms
2. **Mixup**: Linear interpolation between samples and labels
3. **Noise Addition**: Adding noise for robustness (mainly for speech)

The augmentation parameters are configurable via command-line arguments and vary by dataset.

Sources: [src/run.py:111-112]()

## Dataset-Specific Training Configurations

Different datasets require different training configurations for optimal performance:

### AudioSet Training

For the AudioSet dataset, training typically involves:
- Binary Cross-Entropy loss for multi-label classification
- Mean Average Precision (mAP) as the primary metric
- Balanced sampling option to handle class imbalance
- Specialized learning rate scheduler

### ESC-50 Training

For the ESC-50 dataset, training uses:
- Cross-Entropy loss for single-label classification
- Accuracy as the primary metric
- 5-fold cross-validation approach

### Speech Commands Training

For the Speech Commands dataset, training uses:
- Binary Cross-Entropy loss 
- Accuracy as the primary metric
- Additional noise augmentation
- Final evaluation on a separate test set

```mermaid
flowchart TD
    A["AST Training<br>Pipeline"] --> B["Dataset<br>Selection"]
    
    B --> C["AudioSet"]
    B --> D["ESC-50"]
    B --> E["Speech Commands"]
    
    C --> F["BCE Loss<br>mAP Metric<br>Balanced Sampling"]
    D --> G["CE Loss<br>Accuracy Metric<br>5-Fold CV"]
    E --> H["BCE Loss<br>Accuracy Metric<br>Noise Augmentation"]
    
    F --> I["Training<br>Loop"]
    G --> I
    H --> I
    
    I --> J["Model<br>Evaluation"]
```

Sources: [src/run.py:144-171](), [src/traintest.py:56-62]()

## Command-Line Arguments

The AST training pipeline is highly configurable through command-line arguments, which can be broadly categorized as:

1. **Data Configuration**: Specify training/validation data, dataset type, label information
2. **Model Configuration**: Model type, pre-training options, stride parameters
3. **Training Parameters**: Batch size, learning rate, optimizer, epochs, etc.
4. **Augmentation Settings**: SpecAugment parameters, mixup ratio, noise augmentation
5. **Evaluation Options**: Metrics, weight averaging parameters

Key parameters include:

| Argument | Description | Default |
|----------|-------------|---------|
| `--data-train` | Path to training data JSON | '' |
| `--data-val` | Path to validation data JSON | '' |
| `--lr` | Initial learning rate | 0.001 |
| `--batch-size` | Batch size | 12 |
| `--n-epochs` | Number of training epochs | 1 |
| `--fstride` | Frequency stride for patch splitting | 10 |
| `--tstride` | Time stride for patch splitting | 10 |
| `--imagenet_pretrain` | Use ImageNet pretrained weights | True |
| `--audioset_pretrain` | Use AudioSet pretrained weights | False |
| `--freqm` | Frequency mask length for SpecAugment | 0 |
| `--timem` | Time mask length for SpecAugment | 0 |
| `--mixup` | Mixup probability | 0 |
| `--wa` | Enable weight averaging | False |

Sources: [src/run.py:25-70]()

## Typical Training Execution Flow

A typical AST training execution follows this flow:

1. Script execution begins in `run.py`, which parses command-line arguments
2. A data loader is created for training and validation data
3. The AST model is initialized with the specified parameters
4. The `train()` function in `traintest.py` is called with the model, data loaders, and arguments
5. The training loop processes batches and epochs, with periodic validation
6. The best model checkpoint is saved based on validation performance
7. Optionally, weight-averaged models are created and evaluated
8. For some datasets (e.g., Speech Commands), a final evaluation on the test set is performed

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.py"
    participant Model as "ASTModel"
    participant TrainTest as "traintest.py"
    participant DataLoader as "AudiosetDataset"
    
    User->>RunScript: Execute with parameters
    RunScript->>DataLoader: Create training and validation loaders
    RunScript->>Model: Initialize AST model
    RunScript->>TrainTest: Call train() function
    
    loop Each Epoch
        TrainTest->>DataLoader: Get batches
        loop Each Batch
            TrainTest->>Model: Forward pass
            Model-->>TrainTest: Predictions
            TrainTest->>TrainTest: Calculate loss
            TrainTest->>Model: Update weights
        end
        TrainTest->>Model: Validate
        TrainTest->>TrainTest: Save checkpoint
    end
    
    TrainTest->>Model: Optional weight averaging
    TrainTest-->>RunScript: Return best model
    RunScript->>RunScript: Final evaluation (dataset-specific)
    RunScript-->>User: Results and saved models
```

Sources: [src/run.py:142-171](), [src/traintest.py:20-246]()

## Best Practices and Tips

Based on the implementation details and notes in the codebase, here are some best practices for training AST models:

1. **Learning Rate**: AST requires smaller learning rates compared to CNN models (typically 10 times smaller)
2. **Pre-training**: Using ImageNet pre-trained weights is recommended for most tasks
3. **AudioSet Pre-training**: For tasks other than AudioSet, using AudioSet pre-trained weights can further improve performance
4. **Input Normalization**: Normalize input spectrograms to match the training data distribution
5. **Data Augmentation**: Use SpecAugment with task-appropriate masking parameters
6. **Weight Averaging**: Enable weight averaging for improved model stability
7. **Ensemble Predictions**: Consider using ensemble predictions from multiple checkpoints for the best performance

Sources: [README.md:196-201]()

## Training Resources

The AST model was originally trained on 4 GTX TITAN GPUs with 12GB memory. Resource requirements depend on the dataset and batch size:

- **AudioSet**: Requires more memory due to larger dataset size and longer audio clips
- **ESC-50**: Can be trained on more modest GPU resources
- **Speech Commands**: Requires less memory due to shorter audio clips

For the full AudioSet training, distributed training across multiple GPUs is recommended.

Sources: [README.md:128-129](), [README.md:140-141]()

---

