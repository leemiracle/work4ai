<!-- source: DeepWiki mcp.deepwiki.com · repo ddlBoJack/emotion2vec · extra page Feature Extraction for IEMOCAP · fetched 2026-12-09 -->

# Feature Extraction for IEMOCAP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [iemocap_downstream/scripts/emotion2vec_extract_features.sh](iemocap_downstream/scripts/emotion2vec_extract_features.sh)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



## Purpose and Scope

This page documents the process of extracting emotion2vec features from the Interactive Emotional Dyadic Motion Capture (IEMOCAP) dataset for downstream speech emotion recognition tasks. It covers the extraction workflow, available methods, and technical details of how features are generated and stored. For information about preparing the IEMOCAP dataset, see [Data Preparation](#3.1.1), and for downstream model training using these features, see [Model Training](#3.1.3).

## Feature Extraction Workflow

The feature extraction process transforms raw audio files from the IEMOCAP dataset into numerical representations (features) using the emotion2vec model. These features can then be used to train downstream classifiers for emotion recognition.

```mermaid
flowchart LR
    subgraph "Input"
        WAV["IEMOCAP .wav files"]
        MAN["Manifest files (.scp)"]
    end

    subgraph "Processing"
        E2V["emotion2vec model"]
        EXT["Feature Extractor"]
    end

    subgraph "Output"
        NPY["train.npy
        (Feature matrices)"]
        LEN["train.lengths
        (Sequence lengths)"]
        EMO["train.emo
        (Emotion labels)"]
    end

    WAV --> MAN
    MAN --> EXT
    E2V --> EXT
    EXT --> NPY
    EXT --> LEN
    EMO --> EMO
```

Sources: [iemocap_downstream/README.md:4-30](), [iemocap_downstream/scripts/emotion2vec_extract_features.sh:1-25]()

## Feature Extraction Methods

There are two ways to obtain emotion2vec features for the IEMOCAP dataset:

### Method 1: Extract Features from Scratch

This method involves processing the raw IEMOCAP audio files through the emotion2vec model to generate features.

```mermaid
sequenceDiagram
    participant User
    participant Scripts as "Shell Scripts"
    participant Model as "emotion2vec Model"
    participant Files as "File System"
    
    User->>Scripts: Run "iemocap_manifest_and_labels.sh"
    Scripts->>Files: Generate manifests & labels
    Note over Files: manifest_path/train.scp
    Note over Files: manifest_path/train.emo
    
    User->>Scripts: Run "emotion2vec_extract_features.sh"
    Scripts->>Model: Load checkpoint
    Scripts->>Files: Read manifest files
    Scripts->>Model: Extract features (layer 12)
    Model->>Files: Save features
    Note over Files: feat_path/train.npy
    Note over Files: feat_path/train.lengths
    
    User->>Scripts: Copy emotion labels
    Scripts->>Files: Copy train.emo to feat_path
```

Steps to extract features from scratch:

1. Generate manifest and emotion labels from the raw IEMOCAP dataset:
   ```bash
   bash scripts/iemocap_manifest_and_labels.sh $IEMOCAP_ROOT $manifest_path
   ```

2. Extract features using emotion2vec:
   ```bash
   bash scripts/emotion2vec_extract_features.sh $fairseq_root $manifest_path $model_path $checkpoint_path $feat_path
   ```

3. Copy the emotion labels to the feature directory:
   ```bash
   cp $manifest_path/train.emo $feat_path
   ```

Sources: [iemocap_downstream/README.md:6-26](), [iemocap_downstream/scripts/emotion2vec_extract_features.sh:1-25]()

### Method 2: Download Pre-extracted Features

To save time and computational resources, pre-extracted features can be downloaded directly:

| File | Purpose | Download Links |
|------|---------|---------------|
| `train.npy` | Feature matrices | [Google Drive](https://drive.google.com/file/d/1WI9rM9v-WIBKhzDRHWwkgvJNHY1ZkEhd/view?usp=sharing) \| [Baidu Netdisk](https://pan.baidu.com/s/1kWpT2X5gVc6pYULN0WdSdg?pwd=hsjt) |
| `train.lengths` | Sequence lengths | [Google Drive](https://drive.google.com/file/d/1wnPBKwxz19ucirrdjlvZdhqvjb3efaj2/view?usp=sharing) \| [Baidu Netdisk](https://pan.baidu.com/s/1pa7GHnGyTZw_fi-U1y4YgA?pwd=a99c) |
| `train.emo` | Emotion labels | [Google Drive](https://drive.google.com/file/d/1UQZwfGXqCh58XJaaOJsEvJH1cKNXAy-3/view?usp=sharing) \| [Baidu Netdisk](https://pan.baidu.com/s/1A_DTIoC7VbTxly5HzUZfpw?pwd=j9xv) |

Sources: [iemocap_downstream/README.md:32-36]()

## Feature Extraction Technical Details

### Feature Extraction Architecture

The feature extraction process leverages a pretrained emotion2vec model to transform audio signals into high-dimensional embeddings.

```mermaid
flowchart TD
    subgraph "Feature Extraction Process"
        direction TB
        
        WAV["Audio Input (.wav)"] --> NORM["Audio Normalization"]
        NORM --> E2V["emotion2vec Model"]
        E2V --> FEAT["Feature Extraction"]
        FEAT --> GRAN["Granularity Selection"]
        
        GRAN --> FR["Frame-level Features
        [T×768 dimensions]"]
        GRAN --> UT["Utterance-level Features
        [1×768 dimensions]"]
    end
    
    subgraph "Implementation Components"
        direction TB
        
        SHELL["emotion2vec_extract_features.sh"] --> SCRIPT["emotion2vec_speech_features.py"]
        SCRIPT --> CKPT["Pretrained Checkpoint"]
        SCRIPT --> LAYER["Layer Selection (12th layer)"]
    end
    
    WAV --> SHELL
    CKPT --> E2V
    LAYER --> FEAT
```

Sources: [scripts/extract_features.py:1-70](), [iemocap_downstream/scripts/emotion2vec_extract_features.sh:1-25]()

### Feature Granularity Options

The emotion2vec feature extractor supports two types of feature granularity:

1. **Frame-level features**:
   - Dimension: [T×768] where T is the number of frames
   - Provides temporal resolution for each audio segment
   - Useful for sequence modeling approaches

2. **Utterance-level features**:
   - Dimension: [1×768]
   - Computed by averaging frame-level features across time
   - Provides a single vector representation for each utterance
   - Useful for simple classification models

The feature extraction script for IEMOCAP extracts features from layer 12 (the final layer) of the emotion2vec model by default.

Sources: [scripts/extract_features.py:57-63]()

## Output Files Description

The feature extraction process generates three key files:

1. **`train.npy`**
   - Contains the extracted feature matrices
   - For frame-level extraction: shape is [N, T, 768] where N is the number of utterances and T varies by utterance length
   - For utterance-level extraction: shape is [N, 768]

2. **`train.lengths`**
   - Contains the length (number of frames) for each utterance
   - Used to properly handle variable-length sequences during model training

3. **`train.emo`**
   - Contains emotion labels for each utterance
   - Used as ground truth for training emotion recognition models
   - Standard IEMOCAP labels: happy, sad, angry, neutral

Sources: [iemocap_downstream/README.md:27-30]()

## Implementation Details

### Feature Extraction Script

The core feature extraction functionality is implemented in `extract_features.py`, which:

1. Loads a pretrained emotion2vec model
2. Reads audio files (WAV format)
3. Applies layer normalization if configured
4. Runs the audio through the model to extract features
5. Processes features according to the specified granularity (frame or utterance)
6. Saves the resulting features to a numpy (.npy) file

The script accepts parameters for:
- Source file (WAV file)
- Target file (NPY output)
- Model directory
- Checkpoint directory
- Granularity (frame or utterance)

Sources: [scripts/extract_features.py:10-21](), [scripts/extract_features.py:42-66]()

### IEMOCAP-Specific Extraction

For the IEMOCAP dataset, the `emotion2vec_extract_features.sh` script:

1. Sets up the environment and CUDA settings
2. Takes manifest path, model path, checkpoint path, and save directory as inputs
3. Extracts features specifically from layer 12 of the emotion2vec model
4. Processes all utterances listed in the manifest file
5. Saves the resulting features in the specified save directory

Sources: [iemocap_downstream/scripts/emotion2vec_extract_features.sh:1-25]()

## Using Extracted Features

After extracting the features, they can be used to train a downstream emotion recognition model:

```bash
feat_path=/path/to/feats
bash train.sh ${feat_path}/train
```

The standard evaluation approach uses a leave-one-session-out 5-fold cross-validation, where each fold uses one session from IEMOCAP as the test set and the remaining sessions for training.

Since frame-level features are provided, you can implement various downstream models:
- Simple linear layers for utterance-level classification
- Recurrent networks (LSTM/GRU) for sequence modeling
- Transformer-based models for contextual emotion recognition

For more information on model training and evaluation, see [Model Training](#3.1.3) and [Evaluation and Results](#3.1.4).

Sources: [iemocap_downstream/README.md:38-44]()

---

