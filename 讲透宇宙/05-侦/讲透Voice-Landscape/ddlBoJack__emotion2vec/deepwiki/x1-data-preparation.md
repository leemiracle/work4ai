<!-- source: DeepWiki mcp.deepwiki.com · repo ddlBoJack/emotion2vec · extra page Data Preparation · fetched 2026-12-09 -->

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [iemocap_downstream/data.py](iemocap_downstream/data.py)
- [iemocap_downstream/scripts/emotion2vec_speech_features.py](iemocap_downstream/scripts/emotion2vec_speech_features.py)
- [iemocap_downstream/scripts/iemocap_manifest.py](iemocap_downstream/scripts/iemocap_manifest.py)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



## Purpose and Scope

This document details the process of preparing the IEMOCAP (Interactive Emotional Dyadic Motion Capture) dataset for use with emotion2vec models. The preparation process involves downloading the dataset, generating manifests and labels, and extracting features using the emotion2vec model. This is a prerequisite step before training downstream speech emotion recognition models.

For information about extracting features from prepared data, see [Feature Extraction for IEMOCAP](#3.1.2).

## IEMOCAP Dataset Overview

The IEMOCAP dataset is a standard benchmark for evaluating speech emotion recognition systems. It contains approximately 12 hours of audiovisual data from 10 actors in dyadic sessions. For the emotion2vec downstream evaluation, we use the standard subset of 5,531 utterances labeled with 4 emotions: happy, sad, angry, and neutral.

Sources: [iemocap_downstream/README.md:1-2]()

## Data Preparation Workflow

The overall workflow for preparing IEMOCAP data involves three main steps:

```mermaid
flowchart TD
    A["Download IEMOCAP Dataset"] --> B["Generate Manifests and Labels"]
    B --> C["Extract Features using emotion2vec"]
    C --> D["Prepare for Model Training"]
    
    subgraph "Scripts Used"
        E["iemocap_manifest_and_labels.sh"]
        F["emotion2vec_extract_features.sh"]
    end
    
    B -.-> E
    C -.-> F
```

Sources: [iemocap_downstream/README.md:6-26]()

## Detailed Preparation Steps

### 1. Downloading the IEMOCAP Dataset

The IEMOCAP dataset requires official access permissions and must be downloaded from the USC website.

1. Request access to the IEMOCAP dataset through the [official form](https://docs.google.com/forms/d/e/1FAIpQLScBecgI2K5bFTrXi_-05IYSSwOcqL5mX7dh57xcJV1m_NoznA/viewform?usp=sf_link)
2. Download the complete `IEMOCAP_full_release` package
3. Extract the dataset to a designated directory

Sources: [iemocap_downstream/README.md:7]()

### 2. Generating Manifests and Labels

The manifest generation process creates necessary index files that map audio data to their labels.

```mermaid
graph TD
    subgraph "Manifest Generation Process"
        A["IEMOCAP Raw Data"] -->|"iemocap_manifest.py"| B["Generate train.tsv"]
        A -->|"Parse emotion labels"| C["Generate train.emo"]
        B --> D["Manifest File: train.tsv"]
        C --> E["Label File: train.emo"]
    end
    
    subgraph "File Formats"
        D1["train.tsv format:
        path_to_audio\tframes"]
        E1["train.emo format:
        file_id\temotion_label"]
    end
    
    D --> D1
    E --> E1
```

The manifest generation is handled by the `iemocap_manifest_and_labels.sh` script which:

1. Parses the IEMOCAP directory structure
2. Identifies audio files and their corresponding emotion labels
3. Creates a TSV file that maps file paths to frame lengths
4. Creates an emotion label file (.emo) containing utterance IDs and emotion labels

Sources: [iemocap_downstream/scripts/iemocap_manifest.py:10-52]()

### 3. Feature Extraction

Once the manifests and labels are generated, features are extracted using the emotion2vec model.

```mermaid
flowchart LR
    A["Audio Files
    (.wav)"] --> B["emotion2vec_extract_features.sh"]
    
    subgraph "Feature Extraction Process"
        B --> C["Audio Processing"]
        C --> D["emotion2vec Model"]
        D --> E["Frame & Utterance Features"]
    end
    
    E --> F["Feature Files (.npy)"]
    E --> G["Length Files (.lengths)"]
    
    H["Labels (.emo)"] --> I["Prepared Dataset"]
    F --> I
    G --> I
```

The feature extraction is performed using `emotion2vec_extract_features.sh`, which:

1. Takes audio files from the manifest
2. Processes each file through the emotion2vec model
3. Extracts frame-level features (tensors of shape [T×768], where T is the number of frames)
4. Optionally computes utterance-level features (by averaging frame features, shape [1×768])
5. Stores features in .npy files and frame lengths in .lengths files

Sources: [scripts/extract_features.py:10-70](), [iemocap_downstream/scripts/emotion2vec_speech_features.py:22-123]()

### 4. Directory Structure and Output Files

After the preparation process, you should have the following files in your feature path directory:

| File | Description | Format |
|------|-------------|--------|
| `train.npy` | Extracted features from emotion2vec | NumPy array of float32 values, shape [N×768] where N is total frames |
| `train.lengths` | Number of frames per utterance | Text file with one integer per line |
| `train.emo` | Emotion labels for each utterance | Text file with format `utterance_id\temotion_label` |

Sources: [iemocap_downstream/README.md:27-31]()

## Complete Command Sequence

Here is the complete sequence of commands to prepare IEMOCAP data for use with emotion2vec:

```bash
# Set paths (replace with your actual paths)
IEMOCAP_ROOT=/path/to/IEMOCAP_full_release
manifest_path=/path/to/manifest
checkpoint_path=/path/to/emotion2vec_ckpt
feat_path=/path/to/feats
fairseq_root=/path/to/fairseq_root
model_path=../upstream

# Generate manifest and labels from raw dataset
bash scripts/iemocap_manifest_and_labels.sh $IEMOCAP_ROOT $manifest_path

# Generate features with emotion2vec
bash scripts/emotion2vec_extract_features.sh $fairseq_root $manifest_path $model_path $checkpoint_path $feat_path

# Copy emotion labels to feature path
cp $manifest_path/train.emo $feat_path
```

Sources: [iemocap_downstream/README.md:10-26]()

## Alternative: Using Pre-processed Data

If you don't want to process the data from scratch, pre-processed IEMOCAP features are available for download:

| File | Download Links |
|------|---------------|
| `train.npy` | [Google Drive](https://drive.google.com/file/d/1WI9rM9v-WIBKhzDRHWwkgvJNHY1ZkEhd/view?usp=sharing) / [Baidu Netdisk](https://pan.baidu.com/s/1kWpT2X5gVc6pYULN0WdSdg?pwd=hsjt) |
| `train.lengths` | [Google Drive](https://drive.google.com/file/d/1wnPBKwxz19ucirrdjlvZdhqvjb3efaj2/view?usp=sharing) / [Baidu Netdisk](https://pan.baidu.com/s/1pa7GHnGyTZw_fi-U1y4YgA?pwd=a99c) |
| `train.emo` | [Google Drive](https://drive.google.com/file/d/1UQZwfGXqCh58XJaaOJsEvJH1cKNXAy-3/view?usp=sharing) / [Baidu Netdisk](https://pan.baidu.com/s/1A_DTIoC7VbTxly5HzUZfpw?pwd=j9xv) |

Sources: [iemocap_downstream/README.md:32-36]()

## Data Loading Architecture

The prepared data is loaded during training using the `SpeechDataset` class in `data.py`:

```mermaid
classDiagram
    class load_dataset {
        +npy_data
        +sizes
        +offsets
        +emo_labels
    }
    
    class SpeechDataset {
        +feats
        +sizes
        +offsets
        +labels
        +shuffle
        +sort_by_length
        +__getitem__()
        +__len__()
        +collator()
    }
    
    class load_ssl_features {
        +feature_path
        +label_dict
        +max_speech_seq_len
    }
    
    class train_valid_test_iemocap_dataloader {
        +train_loader
        +val_loader
        +test_loader
    }
    
    load_dataset --> SpeechDataset: provides data
    load_ssl_features --> load_dataset: calls
    SpeechDataset --> train_valid_test_iemocap_dataloader: creates loaders
```

The data loading architecture implements:

1. `load_dataset()`: Loads features, sizes, offsets, and labels from prepared files
2. `SpeechDataset`: Custom dataset class to handle emotion2vec features and labels
3. `load_ssl_features()`: Helper function to prepare the dataset for training
4. `train_valid_test_iemocap_dataloader()`: Creates data loaders for training, validation, and testing with session-based splits

Sources: [iemocap_downstream/data.py:11-199]()

## Next Steps

After completing the data preparation steps outlined in this document, you can proceed to:

1. Extract features using emotion2vec (if not done already) - see [Feature Extraction for IEMOCAP](#3.1.2)
2. Train downstream models using the prepared features - see [Model Training](#3.1.3)
3. Evaluate the performance of your trained models - see [Evaluation and Results](#3.1.4)

---

