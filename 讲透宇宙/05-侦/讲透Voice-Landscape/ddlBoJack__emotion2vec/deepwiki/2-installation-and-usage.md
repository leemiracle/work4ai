<!-- source: DeepWiki mcp.deepwiki.com · repo ddlBoJack/emotion2vec · page 2 Installation and Usage · fetched 2026-12-09 -->

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing and using the emotion2vec system. It covers both main components: emotion2vec (a universal speech emotion representation model) and emotion2vec+ (a series of speech emotion recognition foundation models).

For information about model architecture and capabilities, see [Model Architecture](#1.1). For performance details across different datasets and languages, see [Performance and Capabilities](#1.2).

## System Architecture Overview

The following diagram illustrates how the installation and usage components fit within the broader emotion2vec system:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        FI["FunASR Installation"]
        SI["Source Code Installation"]
    end
    
    subgraph "Usage Modes"
        UE["emotion2vec Usage
        (Feature Extraction)"]
        UEP["emotion2vec+ Usage
        (Emotion Recognition)"]
    end
    
    subgraph "Output Types"
        OF["Feature Outputs
        (Frame/Utterance)"]
        OE["Emotion Classification
        (9 Classes)"]
    end
    
    FI --> UE & UEP
    SI --> UE
    UE --> OF
    UEP --> OE & OF
    OF --> DT["Downstream Tasks"]
    OE --> AP["Applications"]
```

Sources: [README.md:38-60]()

## Installation Methods

There are two primary methods to install and use emotion2vec:

1. Using the FunASR toolkit (recommended for ease of use)
2. Installing from source code (recommended for customization)

### Installation via FunASR

FunASR provides a simple interface to use emotion2vec and emotion2vec+ models. This is the recommended approach for most users as mentioned in the repository's news section.

**Prerequisites:**
- Python 3.8+
- PyTorch 1.13+

**Installation steps:**

1. Install FunASR package:
```bash
pip install -U funasr
```

2. The models will be automatically downloaded when first used.

Sources: [README.md:87-92](), [README.md:189-193]()

### Installation from Source Code

**Prerequisites:**
- Python 3.8+
- PyTorch 1.13+ (tested with 2.01)
- fairseq

**Installation steps:**

1. Install fairseq and clone the repository:
```bash
pip install fairseq
git clone https://github.com/ddlBoJack/emotion2vec.git
```

2. Download the emotion2vec checkpoint from one of the following sources:
   - Google Drive
   - Baidu Netdisk (password: b9fq)
   - modelscope: `git clone https://www.modelscope.cn/damo/emotion2vec_base.git`

3. Modify and run the `scripts/extract_features.sh` script

Sources: [README.md:175-187]()

## Usage Patterns

The following diagram shows the typical usage patterns for both emotion2vec and emotion2vec+:

```mermaid
flowchart LR
    subgraph "Input Data"
        A["Audio Files (.wav)"]
        W["WAV Lists (wav.scp)"]
    end
    
    subgraph "Processing Components"
        AM["AutoModel
        (funasr.AutoModel)"]
        GM["model.generate()
        Method"]
        EF["extract_features.py
        Script"]
    end
    
    subgraph "Model Selection"
        EM["emotion2vec
        (iic/emotion2vec_base)"]
        EPS["emotion2vec+ seed
        (iic/emotion2vec_plus_seed)"]
        EPB["emotion2vec+ base
        (iic/emotion2vec_plus_base)"]
        EPL["emotion2vec+ large
        (iic/emotion2vec_plus_large)"]
    end
    
    A --> AM
    W --> AM
    AM --> GM
    
    GM --> EM & EPS & EPB & EPL
    
    EM --> FO["Feature Output
        {feats: [dim×768]}"]
    EPS & EPB & EPL --> EO["Emotion Output
        {labels, scores, [feats]}"]
    
    A & W --> EF
    EF --> NPY["Feature Files (.npy)"]
```

Sources: [README.md:93-139](), [README.md:194-224]()

### Using emotion2vec

The emotion2vec model extracts emotion-related features from speech audio that can be used in downstream tasks.

#### Using FunASR

```python
from funasr import AutoModel

model_id = "iic/emotion2vec_base"
model = AutoModel(
    model=model_id,
    hub="ms",  # "ms" or "modelscope" for China mainland users
                # "hf" or "huggingface" for other overseas users
)

wav_file = f"{model.model_path}/example/test.wav"
# For utterance-level features
rec_result = model.generate(wav_file, output_dir="./outputs", granularity="utterance")
# For frame-level features
# rec_result = model.generate(wav_file, output_dir="./outputs", granularity="frame")
print(rec_result)
```

The output `rec_result` will contain:
- For utterance-level: `{'feats': [1×768]}`
- For frame-level: `{'feats': [T×768]}` where T is the number of frames

FunASR also supports file list input in wav.scp (Kaldi style):
```
wav_name1 wav_path1.wav
wav_name2 wav_path2.wav
...
```

Sources: [README.md:194-224]()

#### Using Source Code

1. Modify and run the `scripts/extract_features.sh` script:
   - Update the paths for your audio files
   - Specify output location
   - Choose between utterance-level or frame-level features

Sources: [README.md:175-187]()

### Using emotion2vec+

emotion2vec+ models perform direct speech emotion recognition into 9 emotion classes.

#### Available emotion2vec+ models:

| Model | Fine-tuning Data (Hours) | Description |
|:-----:|:-----------------------:|:------------|
| emotion2vec+ seed | 201 | Fine-tuned with academic speech emotion data from EmoBox |
| emotion2vec+ base | 4788 | Fine-tuned with filtered large-scale pseudo-labeled data (~90M) |
| emotion2vec+ large | 42526 | Fine-tuned with filtered large-scale pseudo-labeled data (~300M) |

Sources: [README.md:33-36](), [README.md:72-74]()

#### Using FunASR

```python
from funasr import AutoModel

# Choose one of the following models
# model_id = "iic/emotion2vec_plus_seed"
# model_id = "iic/emotion2vec_plus_base"
model_id = "iic/emotion2vec_plus_large"

model = AutoModel(
    model=model_id,
    hub="ms",  # "ms" or "modelscope" for China mainland users
                # "hf" or "huggingface" for other overseas users
)

wav_file = f"{model.model_path}/example/test.wav"
rec_result = model.generate(wav_file, output_dir="./outputs", granularity="utterance", extract_embedding=False)
print(rec_result)
```

The output `rec_result` will contain:
- `labels`: The predicted emotion class
- `scores`: The confidence scores for each class
- `feats`: (If extract_embedding=True) The extracted features

The 9 emotion classes are:

| Index | Emotion |
|:-----:|:-------:|
| 0 | angry |
| 1 | disgusted |
| 2 | fearful |
| 3 | happy |
| 4 | neutral |
| 5 | other |
| 6 | sad |
| 7 | surprised |
| 8 | unknown |

Sources: [README.md:94-139]()

## Feature Extraction Process

The following sequence diagram illustrates the feature extraction process when using either method:

```mermaid
sequenceDiagram
    participant User
    participant FunASR as "FunASR Interface"
    participant SourceCode as "Source Code Scripts"
    participant Model as "emotion2vec Model"
    participant Files as "Output Files"
    
    alt Using FunASR
        User->>FunASR: Initialize AutoModel with "iic/emotion2vec_base"
        FunASR->>Model: Load model
        User->>FunASR: model.generate(wav_file, granularity="utterance"/"frame")
        FunASR->>Model: Process audio
        Model->>FunASR: Return features
        FunASR->>User: Return features as dictionary
    else Using Source Code
        User->>SourceCode: Run scripts/extract_features.sh
        SourceCode->>Model: Load checkpoint
        Model->>SourceCode: Process audio via extract_features.py
        SourceCode->>Files: Save .npy files
        Files->>User: Features ready for downstream tasks
    end
```

Sources: [README.md:165-224]()

## Downloading Pre-extracted Features

For convenience, pre-extracted features for the IEMOCAP dataset are available:

- Frame-level features: Available on Google Drive and Baidu Netdisk (password: zb3p)
- Utterance-level features: Available on Google Drive and Baidu Netdisk (password: qu3u)

These features are extracted from the last layer of emotion2vec. The features are stored in `.npy` format with a sample rate of 50Hz. Utterance-level features are computed by averaging the frame-level features.

Sources: [README.md:166-171]()

## Common Downstream Usage

Once you have extracted features, you can use them for downstream tasks. The repository provides an example framework for the IEMOCAP dataset in the `iemocap_downstream` folder.

A typical downstream workflow involves:

```mermaid
flowchart TD
    subgraph "Feature Preparation"
        FE["Feature Extraction
        extract_features.sh/py"]
        NPY["Feature Files (.npy)"]
    end
    
    subgraph "Model Training"
        DL["DataLoader
        iemocap_downstream/data.py"]
        ML["Model Definition
        iemocap_downstream/model.py"]
        TR["Training Script
        iemocap_downstream/train.sh"]
    end
    
    subgraph "Evaluation"
        CV["Cross-validation"]
        MT["Metrics: WA, UA, F1"]
    end
    
    FE --> NPY
    NPY --> DL
    DL --> TR
    ML --> TR
    TR --> CV
    CV --> MT
```

Sources: [README.md:227-228]()

## Troubleshooting

### Common Issues

1. **Model download failures**:
   - Try changing the `hub` parameter between "ms" and "hf"
   - For China mainland users, use "ms" or "modelscope"
   - For overseas users, use "hf" or "huggingface"
   - Download the checkpoint manually and use the source code approach

2. **Audio format issues**:
   - emotion2vec works best with .wav files
   - Ensure they are properly formatted audio files

3. **Memory issues**:
   - Process files in smaller batches
   - Use frame-level processing and then aggregate if needed

For more detailed information, refer to the FunASR documentation and examples.

Sources: [README.md:20-25](), [README.md:124-126](), [README.md:207-209]()

---

