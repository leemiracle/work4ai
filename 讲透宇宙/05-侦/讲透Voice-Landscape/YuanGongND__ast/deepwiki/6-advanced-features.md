<!-- source: DeepWiki mcp.deepwiki.com · repo YuanGongND/ast · page 6 Advanced Features · fetched 2026-12-09 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/audioset/download_models.sh](egs/audioset/download_models.sh)
- [egs/audioset/ensemble.py](egs/audioset/ensemble.py)
- [src/traintest.py](src/traintest.py)

</details>



This document provides a detailed explanation of the advanced features available in the Audio Spectrogram Transformer (AST) repository. It covers techniques that enhance model performance beyond standard training, including weight averaging, model ensembling, and leveraging pre-trained models. For information about the basic AST model architecture, see [AST Model Architecture](#2). For training and evaluation basics, see [Training and Evaluation](#4).

## Weight Averaging (WA)

Weight Averaging is a technique that improves model robustness by averaging model weights from multiple training epochs. AST implements this feature to enhance performance on audio classification tasks.

### Weight Averaging Process

```mermaid
flowchart TD
    A["Model Checkpoints<br>from Multiple Epochs"] --> B["Load Starting<br>Epoch Model"]
    B --> C["Sequentially Add Weights<br>from Subsequent Epochs"]
    C --> D["Divide by Total<br>Number of Models"]
    D --> E["Create Weight-Averaged<br>Model"]
    E --> F["Validate Performance"]
    F --> G["Save Final WA Model<br>audio_model_wa.pth"]
```

AST's implementation of weight averaging:

1. Loads model weights from a sequence of saved checkpoints (from `wa_start` to `wa_end` epochs)
2. Arithmetically averages the weights across these checkpoints
3. Creates a new model with the averaged weights
4. Validates the performance of the weight-averaged model

Weight averaging is controlled through three parameters in the run script:
- `wa`: Boolean flag to enable/disable weight averaging
- `wa_start`: The starting epoch for weight averaging
- `wa_end`: The ending epoch for weight averaging

```bash
# Example configuration in run.sh
wa=true                # Enable weight averaging
wa_start=1             # Start from epoch 1
wa_end=5               # End at epoch 5
```

For AudioSet, weight averaging improves the mAP from 0.450 (single best model) to 0.459 (weight-averaged model).

Sources: [src/traintest.py:340-366](), [README.md:247-270]()

## Model Ensembling

Model ensembling combines multiple trained models to make more accurate predictions. AST supports two ensemble strategies with significant performance improvements over single models.

### Ensemble Strategies and Process

```mermaid
flowchart TD
    A["Multiple Pre-trained<br>AST Models"] --> B["Load Models<br>into Memory"]
    B --> C["Generate Predictions<br>from Each Model"]
    C --> D["Average<br>Prediction Scores"]
    D --> E["Calculate Ensemble<br>Performance Metrics"]
    
    subgraph "AST Ensemble Strategies"
        F["Ensemble-S:<br>3 Models with Same<br>Configuration (fstride=tstride=10)<br>Different Random Seeds"]
        G["Ensemble-M:<br>6 Models with Different<br>Configurations<br>(Varying fstride and tstride values)"]
    end
    
    F -.- A
    G -.- A
```

AST provides two ensemble approaches:

1. **Ensemble-S**: Combines 3 models with identical configuration (fstride=10, tstride=10) but trained with different random seeds
   - Performance: 0.475 mAP on AudioSet (vs. 0.450 mAP for single model)

2. **Ensemble-M**: Combines 6 models with varying configurations:
   - 3 models with fstride=tstride=10 (same as Ensemble-S)
   - 1 model with fstride=tstride=12
   - 1 model with fstride=tstride=14
   - 1 model with fstride=tstride=16
   - Performance: 0.485 mAP on AudioSet

The ensembling process is implemented in `ensemble.py`, which:
1. Loads multiple pre-trained models
2. Generates predictions from each model for the evaluation dataset
3. Averages the prediction scores across all models
4. Calculates and reports performance metrics

Pre-trained models for ensemble experiments can be downloaded using:

```bash
cd ast/egs/audioset
./download_models.sh
```

Sources: [egs/audioset/ensemble.py:24-74](), [README.md:171-191](), [egs/audioset/download_models.sh:1-19]()

## Pre-trained Models

AST provides several pre-trained models to enable transfer learning and quick deployment. These models vary in configuration and performance.

### Available Pre-trained Models

| Model | Configuration | Performance | Use Case |
|-------|--------------|-------------|----------|
| AudioSet WA | fstride=10, tstride=10, with Weight Averaging | 0.459 mAP | General audio classification, transfer learning |
| AudioSet Model 1-3 | fstride=10, tstride=10, without WA | ~0.448-0.450 mAP | Ensemble creation |
| AudioSet Stride-12 | fstride=12, tstride=12 | 0.447 mAP | Ensemble diversity |
| AudioSet Stride-14 | fstride=14, tstride=14 | 0.443 mAP | Ensemble diversity |
| AudioSet Stride-16 | fstride=16, tstride=16 | 0.442 mAP | Ensemble diversity |
| SpeechCommands | fstride=10, tstride=10 | 98.12% accuracy | Speech command recognition |

### Pre-training and Transfer Learning Flow

```mermaid
flowchart TD
    A["Initialization Options"] --> B{"ImageNet Pre-trained?"}
    B -->|"Yes"| C["Load ImageNet<br>Pre-trained Weights"]
    B -->|"No"| D{"AudioSet Pre-trained?"}
    D -->|"Yes"| E["Load AudioSet<br>Pre-trained Weights"]
    D -->|"No"| F["Random Initialization"]
    
    C --> G["AST Model Adjustment<br>for Audio Task"]
    E --> G
    F --> G
    
    G --> H["Fine-tune on<br>Target Dataset"]
    H --> I["AudioSet"]
    H --> J["ESC-50"]
    H --> K["Speech Commands"]
    H --> L["Custom Dataset"]
```

To use a pre-trained AST model:

1. **Direct loading**: Set `audioset_pretrain=True` when creating the model
   ```python
   # Automatically downloads and uses AudioSet pre-trained model
   ast_model = ASTModel(label_dim=num_classes, audioset_pretrain=True)
   ```

2. **Manual loading**: Download a specific model and load it
   ```python
   # Load a specific pre-trained model
   audio_model = ASTModel(label_dim=num_classes)
   audio_model.load_state_dict(torch.load('path/to/pretrained/model.pth'))
   ```

Pre-trained models can be used for:
- Direct inference on audio classification tasks
- Fine-tuning on new datasets (as demonstrated in ESC-50 recipe)
- Creating ensemble models for improved performance

Sources: [README.md:175-193](), [README.md:195-214]()

## Model Checkpoint Ensembling

In addition to model ensembling, AST implements checkpoint ensembling, which combines predictions from model checkpoints at different epochs during training.

### Checkpoint Ensemble Process

```mermaid
flowchart TD
    A["Model Training<br>Epoch by Epoch"] --> B["Save Checkpoint<br>After Each Epoch"]
    B --> C["Generate Predictions<br>from Each Checkpoint"]
    C --> D["Maintain Running Average<br>of Predictions"]
    D --> E["Calculate Performance<br>of Ensemble Prediction"]
    E --> F["Track Best<br>Ensemble Performance"]
```

The checkpoint ensemble process:

1. After each training epoch, predictions are generated for the validation set
2. These predictions are stored in the `predictions_{epoch}.csv` file
3. A cumulative average of predictions is maintained in `cum_predictions.csv`
4. Performance metrics are calculated on the cumulative predictions

The implementation can be found in the `validate_ensemble` function, which:
- Maintains a running average of predictions from each epoch
- Calculates performance metrics on the averaged predictions
- Tracks the best cumulative performance (stored as `best_cum_mAP` or `best_cum_acc`)

This technique provides a form of ensembling without requiring additional training or storage of multiple full models.

Sources: [src/traintest.py:322-338](), [src/traintest.py:169-217]()

## Learning Rate Optimization

AST implements several learning rate optimization techniques to improve training convergence and model performance.

### Learning Rate Strategies

```mermaid
flowchart TD
    A["Learning Rate<br>Optimization"] --> B["Initial Warm-up<br>(First 1000 Steps)"]
    A --> C["Multi-step<br>Decay Schedule"]
    
    B --> D["Gradually Increase LR<br>from 0 to Target LR"]
    C --> E["Reduce LR by Factor<br>at Specific Epochs"]
    
    D --> F["Smooth Transition to<br>Full Learning Rate"]
    E --> G["Prevent Overfitting in<br>Later Training Stages"]
    
    F --> H["Stable Training<br>Optimization"]
    G --> H
```

AST implements the following learning rate strategies:

1. **Warm-up Phase**:
   - Gradually increases learning rate from near-zero to the target value
   - Occurs during the first 1000 training steps
   - Helps stabilize early training when using pre-trained weights

2. **Multi-step Decay Schedule**:
   - Reduces learning rate at specified epochs by a decay factor
   - Controlled by parameters:
     - `lrscheduler_start`: Epoch to start decay
     - `lrscheduler_step`: Interval between decay steps
     - `lrscheduler_decay`: Decay factor (e.g., 0.5 = halving the learning rate)

3. **Dataset-specific Settings**:
   - Different learning rate schedules for each dataset (AudioSet, ESC-50, SpeechCommands)
   - Typically lower learning rates for AST compared to CNN models (10× smaller)

These techniques help AST converge faster and achieve better performance across different audio classification tasks.

Sources: [src/traintest.py:119-124](), [src/traintest.py:61-65](), [README.md:199-200]()

## Using Advanced Features with Custom Datasets

To leverage AST's advanced features with your own datasets, follow these guidelines:

### Implementation Steps

1. **Data Preparation**:
   - Create JSON files with audio paths and labels
   - Calculate normalization statistics for your dataset

2. **Enable Weight Averaging**:
   - Set `wa=true` in your run script
   - Define appropriate `wa_start` and `wa_end` values based on convergence pattern

3. **Model Ensembling**:
   - Train multiple models with different configurations or random seeds
   - Use `ensemble.py` as a template to implement ensembling for your dataset

4. **Transfer Learning with Pre-trained Models**:
   - Initialize with `audioset_pretrain=True` for best results
   - Fine-tune with appropriate learning rate (typically 10× smaller than CNN models)

5. **Learning Rate Optimization**:
   - Enable warm-up if using pre-trained weights
   - Define appropriate learning rate schedule for your dataset size and complexity

### Recommended Settings Table

| Dataset Size | Learning Rate | Batch Size | Weight Averaging | Warm-up |
|--------------|--------------|------------|------------------|---------|
| Small (<10k samples) | 1e-5 to 5e-5 | 16-32 | Start: 5, End: 20 | False |
| Medium (10k-100k) | 5e-5 to 1e-4 | 32-64 | Start: 5, End: 15 | True |
| Large (>100k) | 1e-4 to 2.5e-4 | 48-128 | Start: 1, End: 5 | True |

By combining these advanced features, you can achieve significantly improved performance on your audio classification tasks compared to standard training approaches.

Sources: [README.md:194-214]()

---

