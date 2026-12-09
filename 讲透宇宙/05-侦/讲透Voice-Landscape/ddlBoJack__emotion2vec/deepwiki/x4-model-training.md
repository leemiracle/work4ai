<!-- source: DeepWiki mcp.deepwiki.com · repo ddlBoJack/emotion2vec · extra page Model Training · fetched 2026-12-09 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [iemocap_downstream/main.py](iemocap_downstream/main.py)
- [iemocap_downstream/model.py](iemocap_downstream/model.py)
- [iemocap_downstream/train.sh](iemocap_downstream/train.sh)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



This page documents the process of training a downstream model using emotion2vec features for speech emotion recognition tasks. It focuses specifically on the IEMOCAP downstream task, which uses a simple linear model trained on top of the pre-extracted emotion2vec features. For information about preparing the IEMOCAP dataset, see [Data Preparation](#3.1.1), and for feature extraction, see [Feature Extraction for IEMOCAP](#3.1.2).

## Model Architecture

The downstream model for IEMOCAP emotion recognition is a simple feed-forward neural network with linear layers, defined in the `BaseModel` class. This lightweight architecture leverages the powerful representations learned by emotion2vec, requiring minimal additional parameters to achieve strong performance.

```mermaid
flowchart LR
    subgraph "BaseModel Architecture"
        I["Input Features
        (768 dimensions)"] --> L1["Pre-Net
        Linear(768→256)"]
        L1 --> ACT["ReLU
        Activation"]
        ACT --> POOL["Mean Pooling
        Over Time"]
        POOL --> L2["Post-Net
        Linear(256→4)"]
        L2 --> O["Output
        (4 emotions)"]
    end
```

Sources: [iemocap_downstream/model.py:1-22]()

The model architecture consists of:
1. **Pre-Net**: A linear layer that reduces the 768-dimensional emotion2vec features to 256 dimensions
2. **Activation**: A ReLU activation function
3. **Pooling**: Mean pooling across the time dimension to handle variable-length inputs
4. **Post-Net**: A linear layer that projects the 256-dimensional features to the number of emotion classes (4 for IEMOCAP)

The model is designed to work with frame-level features from emotion2vec, pooling them to create utterance-level predictions.

## Training Process

The training process employs a leave-one-session-out 5-fold cross-validation approach, which is standard for IEMOCAP evaluation. Each fold uses one of the five IEMOCAP sessions as the test set and the remaining four sessions for training and validation.

```mermaid
flowchart TD
    subgraph "5-Fold Cross-Validation Process"
        LOAD["load_ssl_features()
        Load emotion2vec features"] --> SPLIT["Split Data
        (Leave-one-session-out)"]
        
        SPLIT --> |"Fold 1"| F1["Train: Sessions 2,3,4,5
        Test: Session 1"]
        SPLIT --> |"Fold 2"| F2["Train: Sessions 1,3,4,5
        Test: Session 2"]
        SPLIT --> |"Fold 3"| F3["Train: Sessions 1,2,4,5
        Test: Session 3"]
        SPLIT --> |"Fold 4"| F4["Train: Sessions 1,2,3,5
        Test: Session 4"]
        SPLIT --> |"Fold 5"| F5["Train: Sessions 1,2,3,4
        Test: Session 5"]
        
        F1 & F2 & F3 & F4 & F5 --> TRAIN["train_one_epoch()
        Train model"]
        
        TRAIN --> VAL["validate_and_test()
        Validate model"]
        
        VAL --> |"Best model"| SAVE["Save model
        (Based on validation WA)"]
        
        SAVE --> TEST["validate_and_test()
        Test on held-out session"]
        
        TEST --> AVG["Calculate average
        across all folds"]
    end
```

Sources: [iemocap_downstream/main.py:27-92]()

### Training Loop

For each fold, the training process follows these steps:

1. **Load features**: Load pre-extracted emotion2vec features
2. **Split data**: Determine which session will be used for testing
3. **Initialize model**: Create a new BaseModel instance
4. **Training loop**:
   - Train for a set number of epochs (default: 100)
   - For each epoch:
     - Train the model on the training set
     - Validate on the validation set
     - If validation weighted accuracy (WA) improves, save the model
5. **Evaluation**: Load the best model and evaluate on the test set
6. **Aggregation**: Calculate average performance across all folds

Sources: [iemocap_downstream/main.py:67-92]()

### Optimization Strategy

The training uses the following optimization configuration:

- **Optimizer**: RMSprop with momentum 0.9
- **Learning Rate Scheduler**: CyclicLR that cycles between base_lr and max_lr
- **Loss Function**: Cross-Entropy Loss

```mermaid
flowchart LR
    subgraph "Optimization Strategy"
        OPT["RMSprop Optimizer
        lr=5e-4, momentum=0.9"] --> SCH["CyclicLR Scheduler
        base_lr=5e-4, max_lr=1e-3"]
        
        SCH --> LOSS["CrossEntropyLoss
        For 4-class classification"]
    end
```

Sources: [iemocap_downstream/main.py:60-62](), [iemocap_downstream/train.sh:8-15]()

## Running the Training

The training process is executed using a simple bash script that configures the necessary parameters and calls the main Python script.

### Basic Usage

To train the model, run:

```bash
bash train.sh /path/to/features/train
```

Where `/path/to/features/train` is the path to the directory containing the extracted features (`train.npy`), lengths file (`train.lengths`), and emotion labels (`train.emo`).

Sources: [iemocap_downstream/README.md:38-43](), [iemocap_downstream/train.sh:1-15]()

### Configuration Parameters

The training script accepts the following parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| dataset._name | IEMOCAP | Dataset name |
| dataset.feat_path | (Required) | Path to feature files |
| model._name | BaseModel | Model architecture to use |
| dataset.batch_size | 128 | Batch size for training |
| optimization.epoch | 100 | Number of training epochs |
| optimization.lr | 5e-4 | Base learning rate |
| dataset.eval_is_test | false | Whether to use test set for validation |

Sources: [iemocap_downstream/train.sh:8-15]()

## Model Training Implementation Details

The training process is implemented in `main.py`, which handles the entire pipeline from data loading to evaluation. The key components are:

1. **Data Loading**: Uses the `load_ssl_features` function to load emotion2vec features and labels
2. **Dataloader Creation**: Splits data into train, validation, and test sets using the `train_valid_test_iemocap_dataloader` function
3. **Model Training**: Uses the `train_one_epoch` function to train the model for each epoch
4. **Model Validation**: Uses the `validate_and_test` function to validate and test the model
5. **Model Saving**: Saves the model with the best validation weighted accuracy

```mermaid
sequenceDiagram
    participant Script as "train.sh"
    participant Main as "main.py"
    participant Data as "data.py functions"
    participant Model as "BaseModel"
    participant Utils as "utils.py functions"
    
    Script->>Main: Run with config parameters
    
    Main->>Data: load_ssl_features()
    Data-->>Main: Return dataset
    
    Main->>Data: train_valid_test_iemocap_dataloader()
    Data-->>Main: Return train/val/test loaders
    
    Main->>Model: Initialize BaseModel(input_dim=768, output_dim=4)
    
    loop For each epoch
        Main->>Utils: train_one_epoch()
        Utils->>Model: Forward pass and optimization
        Utils-->>Main: Return training loss
        
        Main->>Utils: validate_and_test()
        Utils->>Model: Forward pass on validation set
        Utils-->>Main: Return validation metrics
        
        alt Best validation WA
            Main->>Model: Save model state_dict()
        end
    end
    
    Main->>Model: Load best model
    Main->>Utils: validate_and_test() on test set
    Utils-->>Main: Return test metrics
    
    Main->>Main: Calculate average across all folds
```

Sources: [iemocap_downstream/main.py:1-96]()

## Evaluation Metrics

The model is evaluated using three standard metrics for emotion recognition:

1. **Weighted Accuracy (WA)**: Accuracy weighted by class distribution (equivalent to standard accuracy)
2. **Unweighted Accuracy (UA)**: Average of per-class accuracies (accounts for class imbalance)
3. **F1 Score**: Harmonic mean of precision and recall

The performance of the model is reported as the average of these metrics across all five folds. The implementation prioritizes weighted accuracy (WA) for model selection during training.

Sources: [iemocap_downstream/main.py:85-92]()

## Summary

The model training process for emotion2vec on IEMOCAP leverages a simple architecture to demonstrate the effectiveness of the extracted features. The process follows a standardized evaluation protocol with 5-fold cross-validation and provides a strong baseline for speech emotion recognition. The simplicity of the model (just two linear layers) highlights the quality of the emotion2vec representations, as they contain sufficient information for emotion classification with minimal additional processing.

---

