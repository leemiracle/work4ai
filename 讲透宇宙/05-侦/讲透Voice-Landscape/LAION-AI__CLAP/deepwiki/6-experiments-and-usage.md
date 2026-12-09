<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/CLAP · page 6 Experiments and Usage · fetched 2026-12-09 -->

# Experiments and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/GTZAN_class_labels.json](class_labels/GTZAN_class_labels.json)
- [experiment_scripts/eval_retrieval_freesound.sh](experiment_scripts/eval_retrieval_freesound.sh)
- [experiment_scripts/finetune-esc50.sh](experiment_scripts/finetune-esc50.sh)
- [experiment_scripts/finetune-fsd50k.sh](experiment_scripts/finetune-fsd50k.sh)
- [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](experiment_scripts/htsat-roberta-large-dataset-fusion.sh)
- [experiment_scripts/train-htsat-roberta.sh](experiment_scripts/train-htsat-roberta.sh)
- [experiment_scripts/train-pann-roberta.sh](experiment_scripts/train-pann-roberta.sh)
- [experiment_scripts/zeroshot_esc50.sh](experiment_scripts/zeroshot_esc50.sh)
- [src/laion_clap/clap_module/utils.py](src/laion_clap/clap_module/utils.py)

</details>



This page documents how to run experiments and leverage the CLAP (Contrastive Language-Audio Pretraining) system for various audio-text applications. It covers experiment scripts, command-line parameters, and best practices for training, evaluating, and using CLAP models. For information about pre-trained models, see [Pre-trained Models](#6.1), and for details about the core CLAP module architecture, see [CLAP Core Module](#2).

## 1. Experiment Types

CLAP supports several types of experiments, categorized into training, evaluation, and finetuning.

```mermaid
flowchart TD
    subgraph "CLAP Experiments"
        Training["Training Experiments"] --> |"Train from scratch"| NewModel["New CLAP Model"]
        Training --> |"Continue training"| Resume["Resume from Checkpoint"]
        
        Evaluation["Evaluation Experiments"] --> ZeroShot["Zero-shot Classification"]
        Evaluation --> Retrieval["Audio-Text Retrieval"]
        Evaluation --> LinearProbe["Linear Probe Evaluation"]
        
        Finetuning["Finetuning Experiments"] --> ESC["ESC-50 Finetuning"]
        Finetuning --> FSD["FSD50K Finetuning"]
        
        NewModel --> Evaluation
        Resume --> Evaluation
        NewModel --> Finetuning
        Resume --> Finetuning
    end
```

Sources: [experiment_scripts/train-htsat-roberta.sh](), [experiment_scripts/zeroshot_esc50.sh](), [experiment_scripts/finetune-esc50.sh](), [experiment_scripts/finetune-fsd50k.sh](), [experiment_scripts/eval_retrieval_freesound.sh]()

### 1.1 Training Experiments

Training experiments create new CLAP models or continue training from existing checkpoints. They typically involve contrastive learning between audio and text encodings.

### 1.2 Evaluation Experiments

Evaluation experiments assess model performance using:

- **Zero-shot classification**: Tests models on classifying audio into textual categories without specific training on the target dataset
- **Retrieval evaluation**: Measures the model's ability to retrieve relevant audio given text queries and vice versa
- **Linear probe evaluation**: Evaluates representation quality by training a linear classifier on frozen embeddings

### 1.3 Finetuning Experiments

Finetuning experiments adapt pre-trained CLAP models to specific datasets or tasks, typically by training a classification head while keeping the base encoders frozen or applying minimal updates.

## 2. Running Experiments

CLAP experiments are executed via shell scripts that call Python modules with appropriate parameters.

```mermaid
flowchart LR
    subgraph "Experiment Execution Flow"
        ShellScript["Shell Script (.sh)"] --> |"calls"| PythonModule["Python Module"]
        PythonModule --> |"loads"| CLAPModel["CLAP Model"]
        PythonModule --> |"processes"| Dataset["Dataset"]
        
        CLAPModel --> |"trained on"| Dataset
        CLAPModel --> |"evaluated on"| Dataset
        
        Dataset --> |"uses"| ClassLabels["Class Label Mappings"]
        
        PythonModule --> |"generates"| Metrics["Performance Metrics"]
        PythonModule --> |"saves"| Checkpoint["Model Checkpoint"]
    end
```

Sources: [experiment_scripts/train-htsat-roberta.sh](), [experiment_scripts/zeroshot_esc50.sh](), [src/laion_clap/clap_module/utils.py:348-362]()

### 2.1 Common Parameters

Most experiment scripts share these key parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `--amodel` | Audio encoder model | `HTSAT-tiny`, `PANN-14` |
| `--tmodel` | Text encoder model | `roberta`, `bert` |
| `--batch-size` | Batch size for training/evaluation | `96`, `512` |
| `--datasetnames` | Datasets to use | `"Clotho" "audiocaps"` |
| `--datasetinfos` | Dataset splits | `"train" "test"` |
| `--precision` | Numerical precision | `"fp32"` |
| `--pretrained` | Path to pre-trained model | `"/path/to/checkpoints"` |
| `--data-filling` | Audio data filling strategy | `"repeatpad"` |
| `--data-truncating` | Audio data truncating strategy | `"rand_trunc"`, `"fusion"` |
| `--class-label-path` | Path to class labels JSON | `"../class_labels/ESC50_class_labels_indices_space.json"` |

Sources: [experiment_scripts/zeroshot_esc50.sh](), [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](), [experiment_scripts/train-htsat-roberta.sh]()

### 2.2 Dataset Configuration

Datasets are specified using the `--datasetnames` and `--datasetinfos` parameters, which determine which datasets and splits to use.

```mermaid
flowchart TD
    subgraph "Dataset Loading Process"
        DatasetNames["--datasetnames Parameter"] --> DatasetHandler["get_tar_path_from_dataset_name()"]
        DatasetInfos["--datasetinfos Parameter"] --> DatasetHandler
        
        DatasetHandler --> |"resolves to"| TarPaths["TAR File Paths"]
        TarPaths --> |"loads"| WebDataset["WebDataset Loader"]
        
        WebDataset --> |"processes"| AudioData["Audio Data"]
        WebDataset --> |"processes"| TextData["Text Data"]
        
        ClassLabelPath["--class-label-path"] --> |"loads"| ClassLabels["Class Labels"]
    end
```

Sources: [src/laion_clap/clap_module/utils.py:113-151](), [src/laion_clap/clap_module/utils.py:14-59]()

CLAP supports a wide range of datasets, defined in the `dataset_split` dictionary:

```python
dataset_split = {
    "audiocaps": ["train", "valid", "test"],
    "audioset": ["balanced_train", "unbalanced_train", "eval"],
    "esc50": ["train", "test"],
    "FSD50K": ["train", "test", "valid"],
    # and many more
}
```

Sources: [src/laion_clap/clap_module/utils.py:14-59]()

## 3. Experiment Examples

This section provides examples of common experiment types.

### 3.1 Training a CLAP Model

The following example trains a CLAP model with HTSAT-tiny audio encoder and RoBERTa text encoder:

```bash
python -m training.main \
    --batch-size=96 \
    --lr=1e-4 \
    --epochs=45 \
    --workers=6 \
    --amodel HTSAT-tiny \
    --tmodel roberta \
    --datasetnames "Clotho" "audiocaps" \
    --datasetinfos "train" "unbalanced_train" \
    --data-filling "repeatpad" \
    --data-truncating "rand_trunc" \
    --pretrained-audio /path/to/audio_pretrained_model.ckpt
```

This script initializes the audio encoder with pre-trained weights and trains the full model on Clotho and AudioCaps datasets.

Sources: [experiment_scripts/train-htsat-roberta.sh:37-66]()

### 3.2 Zero-shot Classification

Run zero-shot classification on ESC-50 dataset using a pre-trained model:

```bash
python -m evaluate.eval_zeroshot_classification \
    --dataset-type="webdataset" \
    --batch-size=512 \
    --amodel HTSAT-tiny \
    --tmodel roberta \
    --datasetnames "esc50_no_overlap" \
    --datasetinfos "train" \
    --data-filling "repeatpad" \
    --data-truncating "rand_trunc" \
    --freeze-text \
    --class-label-path="../class_labels/ESC50_class_labels_indices_space.json" \
    --pretrained="/path/to/checkpoints"
```

This evaluates the model's ability to classify sounds into ESC-50 categories without specific training on this task.

Sources: [experiment_scripts/zeroshot_esc50.sh:1-19]()

### 3.3 Finetuning on FSD50K

Finetune a pre-trained model on the FSD50K dataset:

```bash
python -m evaluate.eval_linear_probe \
    --batch-size=160 \
    --lr=1e-4 \
    --epochs=100 \
    --amodel PANN-14 \
    --tmodel roberta \
    --datasetnames "fsd50k_class_label" \
    --datasetinfos "train" \
    --freeze-text \
    --lp-loss="bce" \
    --lp-metrics="map" \
    --lp-mlp \
    --class-label-path="../class_labels/FSD50k_class_labels_indices.json" \
    --pretrained="/path/to/checkpoints" \
    --data-filling "repeatpad" \
    --data-truncating "rand_trunc"
```

This finetunes a model for multi-label classification on FSD50K, freezing the text encoder while training the audio encoder and a classification head.

Sources: [experiment_scripts/finetune-fsd50k.sh:37-69]()

### 3.4 Audio-Text Retrieval Evaluation

Evaluate a model's retrieval performance:

```bash
python -m evaluate.eval_retrieval_main \
    --batch-size=512 \
    --amodel HTSAT-tiny \
    --tmodel roberta \
    --datasetnames "freesound_no_overlap_noesc50" \
    --datasetinfos "train" \
    --freeze-text \
    --data-filling "repeatpad" \
    --data-truncating "rand_trunc" \
    --pretrained="/path/to/checkpoints"
```

This evaluates the model's audio-text retrieval capabilities on the Freesound dataset.

Sources: [experiment_scripts/eval_retrieval_freesound.sh:37-63]()

## 4. Model Variants and Configurations

CLAP supports various model configurations through its command-line parameters.

```mermaid
flowchart TD
    subgraph "CLAP Model Configurations"
        AudioEncoders["Audio Encoders"] --> HTSAT["HTSAT-tiny/base"]
        AudioEncoders --> PANN["PANN-14"]
        
        TextEncoders["Text Encoders"] --> RoBERTa["RoBERTa"]
        TextEncoders --> BERT["BERT"]
        
        DataProcessing["Data Processing Options"] --> Filling["Data Filling"]
        DataProcessing --> Truncating["Data Truncating"]
        
        Filling --> RepeatPad["repeatpad"]
        Truncating --> RandTrunc["rand_trunc"]
        Truncating --> Fusion["fusion"]
        
        FusionOptions["Fusion Options"] --> EnableFusion["--enable-fusion"]
        EnableFusion --> FusionType["--fusion-type"]
        FusionType --> AFF2D["aff_2d"]
    end
```

Sources: [experiment_scripts/htsat-roberta-large-dataset-fusion.sh:37-70](), [experiment_scripts/train-pann-roberta.sh:37-66](), [experiment_scripts/train-htsat-roberta.sh:37-66]()

### 4.1 Audio Encoders

- **HTSAT-tiny/base**: Hierarchical Token-Semantic Audio Transformer (smaller or larger variant)
- **PANN-14**: PANNs (Pre-trained Audio Neural Networks) with 14 layers

### 4.2 Text Encoders

- **RoBERTa**: Robustly optimized BERT approach
- **BERT**: Bidirectional Encoder Representations from Transformers

### 4.3 Fusion Options

Some configurations support fusion-based approaches:

```bash
python -m training.main \
    --amodel HTSAT-tiny \
    --tmodel roberta \
    --data-truncating "fusion" \
    --enable-fusion \
    --fusion-type "aff_2d"
```

This enables a fusion mechanism to enhance the connection between audio and text representations.

Sources: [experiment_scripts/htsat-roberta-large-dataset-fusion.sh:67-69]()

## 5. Best Practices

### 5.1 Training

- **Batch Size**: Use 96-160 for training, larger (512) for evaluation
- **Learning Rate**: 1e-4 is a good default value
- **Data Processing**: 
  - Use `"repeatpad"` for data filling
  - Use `"rand_trunc"` for standard training or `"fusion"` for fusion models
- **Model Selection**: 
  - HTSAT-tiny + RoBERTa for balanced performance
  - PANN-14 + RoBERTa for higher accuracy but slower inference

### 5.2 Evaluation

- **Zero-shot Classification**: 
  - Always provide appropriate class label mappings
  - Use `--freeze-text` to prevent updates to text encoder
- **Retrieval Evaluation**:
  - Use larger batch sizes (512) for more reliable results
  - Monitor mAP@10 as the primary metric
- **Linear Probing**:
  - Use `--lp-loss="bce"` for multi-label tasks (FSD50K)
  - Use `--lp-loss="ce"` for single-label tasks (ESC-50)
  - Include `--lp-mlp` for better performance

### 5.3 Working with Custom Datasets

To use a custom dataset:

1. Create a class label JSON file mapping class names to indices
2. Format your dataset following WebDataset standards
3. Add your dataset name and splits to the pipeline
4. Specify the path to your dataset with appropriate parameters

## 6. Conclusion

This guide provides an overview of how to run experiments and use the CLAP system for audio-text understanding tasks. By following the examples and best practices outlined here, you can effectively train, evaluate, and finetune CLAP models for various applications.

For more details on model architectures, see [CLAP Core Module](#2), or for specific information about evaluation methods, see [Evaluation System](#4).

Sources: [experiment_scripts/zeroshot_esc50.sh](), [experiment_scripts/htsat-roberta-large-dataset-fusion.sh](), [experiment_scripts/train-pann-roberta.sh](), [experiment_scripts/train-htsat-roberta.sh](), [experiment_scripts/finetune-fsd50k.sh](), [experiment_scripts/finetune-esc50.sh](), [experiment_scripts/eval_retrieval_freesound.sh](), [src/laion_clap/clap_module/utils.py]()

---

