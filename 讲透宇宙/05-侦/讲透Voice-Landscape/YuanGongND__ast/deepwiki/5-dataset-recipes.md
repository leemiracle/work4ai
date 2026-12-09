<!-- source: DeepWiki mcp.deepwiki.com · repo YuanGongND/ast · page 5 Dataset Recipes · fetched 2026-12-09 -->

# Dataset Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the dataset recipes available in the Audio Spectrogram Transformer (AST) repository. Dataset recipes are organized scripts that automate the process of downloading datasets, preparing data, and training/evaluating AST models with optimized hyperparameters for specific audio classification tasks.

The repository currently includes recipes for three popular audio classification benchmarks:
- AudioSet (for general audio event classification)
- ESC-50 (Environmental Sound Classification)
- Speech Commands V2 (keyword spotting)

For detailed usage of AST models themselves, see [AST Model Architecture](#2). For information about the training and evaluation pipeline, see [Training and Evaluation](#4).

## Recipe Structure Overview

Dataset recipes in the AST repository follow a common structure but with dataset-specific implementations. The recipes are located in the `egs/` directory, with each dataset having its own subdirectory.

```mermaid
flowchart TD
    A["egs/ Directory"]
    A --> B["egs/audioset/"]
    A --> C["egs/esc50/"]
    A --> D["egs/speechcommands/"]
    
    B --> B1["run.sh (Primary script)"]
    B --> B2["gen_weight_file.py"]
    B --> B3["data/ (JSON files)"]
    
    C --> C1["run_esc.sh (Primary script)"]
    C --> C2["prep_esc50.py (Data preparation)"]
    C --> C3["exp/ (Results directory)"]
    
    D --> D1["run_sc.sh (Primary script)"]
    D --> D2["prep_sc.py (Data preparation)"]
    D --> D3["exp/ (Results directory)"]
    
    E["src/ Directory"]
    E --> E1["run.py (Main entry point)"]
    E --> E2["traintest.py (Training loop)"]
    E --> E3["dataloader.py (Data loading)"]
    E --> E4["models/ast_models.py (AST model)"]
    
    B1 --> E1
    C1 --> E1
    D1 --> E1
```

**Title: Dataset Recipe Structure and Relationships**

Sources: [README.md:39-39]()

Each dataset recipe typically consists of:

1. **Shell Script**: Entry point that sets hyperparameters and executes the workflow
2. **Data Preparation Scripts**: Python scripts for downloading and preprocessing data
3. **Results Directory**: Where training results, logs, and model checkpoints are stored

The shell scripts call the common implementation code in the `src/` directory, which includes the model definition, data loading, and training logic.

## Common Recipe Workflow

All dataset recipes follow a similar workflow, though with dataset-specific adaptations:

```mermaid
flowchart LR
    A["run.sh (Dataset Recipe)"] --> B["Data Preparation"]
    B --> C["Hyperparameter Setting"]
    C --> D["src/run.py (Entry Point)"]
    D --> E["Model Initialization"]
    E --> F["Data Loading"]
    F --> G["Training Loop"]
    G --> H["Evaluation"]
    H --> I["Results Storage"]
    
    subgraph "Dataset-Specific"
        B
        C
    end
    
    subgraph "Common Implementation"
        D
        E
        F
        G
        H
        I
    end
```

**Title: Dataset Recipe Workflow**

Sources: [README.md:39-39](), [README.md:125-137](), [README.md:138-149](), [README.md:151-169]()

## Available Dataset Recipes

### ESC-50 Recipe

The Environmental Sound Classification (ESC-50) recipe prepares and trains an AST model on the ESC-50 dataset, which contains 2,000 environmental sound recordings across 50 classes.

```mermaid
flowchart TD
    A["run_esc.sh"] --> B["prep_esc50.py"]
    B --> B1["Download ESC-50 dataset"]
    B1 --> B2["Resample audio to 16kHz"]
    B2 --> B3["Create JSON metadata files"]
    
    A --> C["Configure hyperparameters"]
    C --> D["Execute run.py"]
    
    D --> E["5-fold Cross-validation"]
    E --> F["Train model on each fold"]
    F --> G["Evaluate model"]
    G --> H["Aggregate results with<br>get_esc_result.py"]
    
    H --> I["Final metrics:<br>fold1-5 accuracies and average"]
```

**Title: ESC-50 Recipe Workflow**

Sources: [README.md:125-137]()

**Key Features:**
- Automatically downloads and resamples ESC-50 dataset to 16kHz
- Implements 5-fold cross-validation (standard evaluation protocol for ESC-50)
- Results stored in `egs/esc50/exp/[experiment_name]/acc_fold.csv`
- Achieves 95.75% accuracy with default configuration

### Speech Commands V2 Recipe

The Speech Commands recipe trains AST for keyword spotting on the Google Speech Commands V2 dataset, which contains 105,000 one-second audio clips of 35 words.

```mermaid
flowchart TD
    A["run_sc.sh"] --> B["prep_sc.py"]
    B --> B1["Download Speech Commands V2"]
    B1 --> B2["Process into JSON format"]
    
    A --> C["Configure hyperparameters"]
    C --> D["Execute run.py"]
    
    D --> E["Train model on training set"]
    E --> F["Validate on validation set"]
    F --> G["Test on evaluation set"]
    
    G --> H["Final metrics:<br>accuracy, AUC"]
```

**Title: Speech Commands Recipe Workflow**

Sources: [README.md:138-149]()

**Key Features:**
- Automatically downloads Speech Commands V2 dataset
- Prepares train/validation/test splits following the official protocol
- Results stored in `egs/speechcommands/exp/[experiment_name]/eval_result.csv`
- Achieves 98.12% accuracy with default configuration

### AudioSet Recipe

The AudioSet recipe is the most complex, training AST on AudioSet, a large-scale dataset of manually annotated audio events with 527 classes from YouTube videos.

```mermaid
flowchart TD
    A["run.sh"] --> B["Manual data preparation<br>(user responsibility)"]
    B --> B1["Create train_data.json"]
    B1 --> B2["Create eval_data.json"]
    
    B2 --> C["gen_weight_file.py<br>(Generate sampling weights)"]
    
    A --> D["Configure hyperparameters"]
    D --> E["Execute run.py"]
    
    E --> F["Train model"]
    F --> G["Evaluate on test set"]
    G --> H["Apply weight averaging<br>(optional)"]
    
    H --> I["Final metrics:<br>mAP, AUC, precision, recall"]
    
    J["ensemble.py<br>(Optional)"] --> K["Ensemble multiple models<br>for improved performance"]
```

**Title: AudioSet Recipe Workflow**

Sources: [README.md:151-169](), [README.md:170-172]()

**Key Features:**
- Requires manual preparation of JSON files due to YouTube video download requirements
- Includes sampling weight generation for balanced training
- Supports model weight averaging for improved performance
- Supports model ensembling through a separate script
- Results stored in `egs/audioset/exp/[experiment_name]/result.csv`
- Achieves 0.459 mAP with weight averaging (single model) and 0.485 mAP with model ensembling

## Recipe Hyperparameters

The dataset recipes expose key hyperparameters that can be adjusted in the shell scripts to experiment with different configurations:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `fstride` | Stride of patch splitting on frequency dimension | 10-16 |
| `tstride` | Stride of patch splitting on time dimension | 10-16 |
| `batch_size` | Training batch size | 12-128 |
| `learning_rate` | Initial learning rate | 1e-5 to 2.5e-4 |
| `n_epochs` | Maximum number of training epochs | 25-100 |
| `dataset_mean` | Dataset normalization mean | -4.27 (AudioSet) |
| `dataset_std` | Dataset normalization standard deviation | 4.57 (AudioSet) |
| `freqm` | Number of frequency bins to mask | 48 (out of 128) |
| `timem` | Percentage of time frames to mask | 20% |
| `mixup` | Mixup augmentation probability | 0.5 |
| `ema_factor` | Weight averaging coefficient | 0.999 |

Sources: [README.md:203-205]()

## Data Preparation Details

Each dataset recipe includes a specific approach to data preparation, corresponding to the dataset's structure and requirements:

```mermaid
flowchart LR
    A["Dataset Raw Data"] --> B["Dataset-specific<br>Preparation Script"]
    B --> C["JSON Metadata Files"]
    C --> D["AudiosetDataset<br>Class"]
    D --> E["PyTorch DataLoader"]
    
    subgraph "JSON File Format"
        F["[
  {
    'wav': '/path/to/audio.wav',
    'labels': [class_idx1, class_idx2, ...],
    'video_id': 'unique_id',  
    'audio_id': 'audio_id'  
  },
  ...
]"]
    end
    
    C --> F
```

**Title: Data Preparation Process**

Sources: [README.md:151-153](), [README.md:203-204]()

### ESC-50 Preparation
- Uses `prep_esc50.py` to download, extract, and resample the dataset
- Creates train/test splits for 5-fold cross-validation
- Generates JSON files with file paths and labels

### Speech Commands Preparation
- Uses `prep_sc.py` to download and organize the dataset
- Follows the official train/valid/test split
- Generates JSON files with file paths and labels

### AudioSet Preparation
- Requires manual preparation by the user
- Expects JSON files in a specific format
- Requires sampling weight file generation via `gen_weight_file.py`

## Creating Your Own Dataset Recipe

To adapt the AST system for a new dataset, you would need to:

1. Create a new directory in `egs/` for your dataset
2. Prepare a data preparation script that generates JSON files
3. Create a shell script that sets appropriate hyperparameters
4. Follow the pattern of existing recipes for training and evaluation

The minimum required files for a new dataset recipe are:

```mermaid
flowchart TD
    A["egs/your_dataset/"] --> B["run.sh"]
    A --> C["prep_data.py"]
    A --> D["data/"]
    D --> D1["train_data.json"]
    D --> D2["val_data.json"]
    D --> D3["test_data.json"]
```

**Title: Minimum Required Files for a New Dataset Recipe**

Sources: [README.md:195-211]()

Key considerations when creating a new dataset recipe:

1. Create JSON files with the format expected by `AudiosetDataset`
2. Adjust the hyperparameters in your shell script:
   - `dataset_mean` and `dataset_std` for input normalization
   - `audio_length` based on your audio file duration
   - `metrics` and `loss` type based on your task
   - Learning rate and scheduler parameters
   - SpecAug parameters for data augmentation

3. Ensure audio files are resampled to 16kHz to be compatible with pretrained models

Sources: [README.md:195-211]()

## Conclusion

The dataset recipes in the AST repository provide streamlined workflows for training and evaluating AST models on three popular audio classification benchmarks. They demonstrate how to achieve state-of-the-art performance through careful data preparation, hyperparameter setting, and advanced techniques like weight averaging and model ensembling.

For specific details on individual dataset recipes, see:
- [AudioSet Recipe](#5.1)
- [ESC-50 Recipe](#5.2)
- [Speech Commands Recipe](#5.3)

---

