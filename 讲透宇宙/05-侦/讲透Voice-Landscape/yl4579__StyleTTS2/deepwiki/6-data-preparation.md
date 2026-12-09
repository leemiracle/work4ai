<!-- source: DeepWiki mcp.deepwiki.com · repo yl4579/StyleTTS2 · page 6 Data Preparation · fetched 2026-12-09 -->

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data/OOD_texts.txt](Data/OOD_texts.txt)
- [Data/train_list.txt](Data/train_list.txt)
- [Data/val_list.txt](Data/val_list.txt)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document explains how to prepare data for training and fine-tuning StyleTTS 2 models. Proper data preparation is essential for achieving high-quality speech synthesis. For information about training procedures, see [Training Pipeline](#4).

## Overview

Data preparation for StyleTTS 2 involves organizing audio files, creating properly formatted data lists, and configuring parameters to ensure successful model training. The system supports both single-speaker and multi-speaker datasets with specific format requirements.

## Dataset Requirements

### Supported Datasets

StyleTTS 2 has been tested with the following datasets:

- **LJSpeech**: A single-speaker dataset consisting of 13,100 short audio clips with a total duration of approximately 24 hours
- **LibriTTS**: A multi-speaker dataset derived from LibriSpeech, containing 585 hours of speech data from 2,456 speakers
- **VCTK**: A multi-speaker dataset with 109 speakers

Custom datasets can also be used as long as they follow the required format.

### Audio Format Requirements

All audio data must meet these specifications:

- **Sample rate**: 24 kHz (required for pre-trained text aligner and pitch extractor)
- **Format**: WAV files
- **Duration**: Variable, but consider `max_len` setting in configuration to avoid memory issues

### Dataset Preparation Steps

1. Download and extract the dataset to your data folder
2. Upsample audio files to 24 kHz if they're not already in this format
3. For LibriTTS, combine train-clean-360 with train-clean-100 and rename the folder to train-clean-460

## Data List Format

StyleTTS 2 requires specific data list files for training and validation.

### Format Specification

Each line in the data list file must follow this format:

```
filename.wav|transcription|speaker
```

Where:
- `filename.wav`: Path to the audio file
- `transcription`: Text transcription of the audio
- `speaker`: Speaker identifier (critical for multi-speaker models)

For example:

```
LJSpeech/wavs/LJ001-0001.wav|Printing, in the only sense with which we are at present concerned, differs from most if not from all the arts and crafts represented in the Exhibition|LJ
```

For multi-speaker models, the speaker identifier is essential as it allows the model to sample reference audio for style diffusion model training.

Sources: [README.md:56-56]()

### Creating Data Lists

You need to create two main data lists:
- **Training list**: Contains the majority of your dataset
- **Validation list**: Contains a small subset for validation during training

See `Data/val_list.txt` for an example of a properly formatted data list.

## Out-of-Distribution (OOD) Data

OOD data is used for SLM (Speech Language Model) adversarial training in the second stage of training.

### Format

OOD data follows this specific format:
```
filepath|phonetic_transcription|speaker_id
```

Example from OOD_texts.txt:
```
LibriTTS/train-clean-360/3072/155948/3072_155948_000007_000011.wav|ʌv kˈoːɹs bˈɑːksɪŋ ʃˌʊd biː ɛŋkˈɜːɹɪdʒd ɪnðɪ ˈɑːɹmi ænd nˈeɪvi.|1037
```

Sources: [Data/OOD_texts.txt:1-106]()

### Configuration

The path to the OOD data file and related settings are specified in `config.yml`:

```yaml
OOD_data: ./Data/OOD_texts.txt  # Path to OOD texts
min_length: 50                  # Minimum length for OOD texts
```

Sources: [README.md:60-62]()

## Configuration Parameters

The following parameters in `config.yml` affect data processing:

| Parameter | Description |
|-----------|-------------|
| `OOD_data` | Path to out-of-distribution texts for SLM adversarial training |
| `min_length` | Minimum length of OOD texts for training |
| `max_len` | Maximum length of audio in frames (1 frame ≈ 0.0125 seconds at 24 kHz) |
| `multispeaker` | Set to true for multi-speaker models |
| `batch_percentage` | Controls batch size to avoid out-of-memory issues during SLM adversarial training |

Sources: [README.md:60-64]()

## Data Preparation Workflow

### Data Preparation Process

```mermaid
graph TD
    A["Download Dataset"] --> B["Extract Dataset"]
    B --> C["Upsample Audio to 24kHz"]
    C --> D["Organize Dataset Files"]
    D --> E["Create Data Lists"]
    E --> F["Format: filename.wav|transcription|speaker"]
    
    G["Prepare OOD Texts"] --> H["Format: filepath|phonetic_transcription|speaker_id"]
    H --> I["Configure in config.yml"]
    
    F --> J["Validate Data Format"]
    I --> J
    J --> K["Ready for Training"]
```

Sources: [README.md:42-43](), [README.md:56-56]()

### Data Processing Components

```mermaid
graph TD
    subgraph "Data Sources"
        A1["Audio Files (.wav)"]
        A2["Transcriptions"]
        A3["Speaker Information"]
        A4["OOD Texts"]
    end
    
    subgraph "Pre-trained Components"
        B1["Text Aligner (ASR)"]
        B2["Pitch Extractor (JDC)"]
        B3["PL-BERT Model"]
    end
    
    subgraph "Processing"
        C1["Text Alignment"]
        C2["Pitch Extraction"]
        C3["BERT Encoding"]
    end
    
    subgraph "Training Data"
        D1["Training List"]
        D2["Validation List"]
        D3["OOD Configuration"]
    end
    
    A1 --> C1
    A1 --> C2
    A2 --> C3
    A3 --> D1
    A4 --> D3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    
    C1 --> D1
    C2 --> D1
    C3 --> D1
    
    C1 --> D2
    C2 --> D2
    C3 --> D2
    
    D1 --> E["Training Process"]
    D2 --> E
    D3 --> E
```

Sources: [README.md:67-70]()

## Pre-trained Components

StyleTTS 2 uses several pre-trained models that process the prepared data:

### Text Aligner (ASR)

- Located in `Utils/ASR` folder
- Pre-trained on English (LibriTTS), Japanese (JVS), and Chinese (AiShell) corpus
- Generally works for most languages without fine-tuning
- Used to align text with audio during training

### Pitch Extractor (JDC)

- Located in `Utils/JDC` folder
- Pre-trained on English (LibriTTS) corpus
- Works for other languages as pitch (F0) is language-independent
- Used to extract pitch information from audio

### Language Model (PL-BERT)

- Located in `Utils/PLBERT` folder
- Pre-trained on English (Wikipedia) corpus
- May require training for other languages
- A multilingual PL-BERT is available that supports 14 languages

Sources: [README.md:67-70]()

## Code Entities for Data Preparation

```mermaid
graph TD
    subgraph "Data Preparation Files"
        DF1["Data/val_list.txt"] 
        DF2["Data/OOD_texts.txt"]
        DF3["Configs/config.yml"]
    end
    
    subgraph "Pre-trained Model Files"
        PM1["Utils/ASR/*"]
        PM2["Utils/JDC/*"]
        PM3["Utils/PLBERT/*"]
    end
    
    subgraph "Training Scripts"
        TS1["train_first.py"]
        TS2["train_second.py"]
        TS3["train_finetune.py"]
    end
    
    DF1 -->|"Validation data"| TS1
    DF1 -->|"Validation data"| TS2
    DF1 -->|"Validation data"| TS3
    
    DF2 -->|"OOD texts"| TS2
    
    DF3 -->|"Configuration"| TS1
    DF3 -->|"Configuration"| TS2
    DF3 -->|"Configuration"| TS3
    
    PM1 -->|"Text alignment"| TS1
    PM1 -->|"Text alignment"| TS2
    PM1 -->|"Text alignment"| TS3
    
    PM2 -->|"Pitch extraction"| TS1
    PM2 -->|"Pitch extraction"| TS2
    PM2 -->|"Pitch extraction"| TS3
    
    PM3 -->|"Text encoding"| TS1
    PM3 -->|"Text encoding"| TS2
    PM3 -->|"Text encoding"| TS3
```

Sources: [README.md:46-52](), [README.md:67-70]()

## Data Configuration Parameters Mapping

```mermaid
graph LR
    subgraph "Configuration Parameters"
        CP1["Dataset Path"]
        CP2["OOD Text Data"]
        CP3["Audio Length"]
        CP4["Speaker Model Type"]
        CP5["Batch Parameters"]
    end
    
    subgraph "config.yml Fields"
        CF1["data_path"]
        CF2["OOD_data"]
        CF3["min_length"]
        CF4["max_len"]
        CF5["multispeaker"]
        CF6["batch_percentage"]
        CF7["batch_size"]
    end
    
    CP1 --> CF1
    CP2 --> CF2
    CP2 --> CF3
    CP3 --> CF4
    CP4 --> CF5
    CP5 --> CF6
    CP5 --> CF7
```

Sources: [README.md:60-64]()

## Non-English Dataset Considerations

When preparing non-English datasets, consider:

1. The text aligner (ASR) generally works for most languages without fine-tuning
2. The pitch extractor should work for any language as pitch is language-independent
3. For the language model:
   - Use the pre-trained multilingual PL-BERT that supports 14 languages, or
   - Train a language-specific PL-BERT model for other languages

Sources: [README.md:75]()

## Common Issues and Solutions

### Memory Issues

- If encountering out-of-memory errors, reduce `batch_size` or `max_len` in config.yml
- For SLM adversarial training, reduce `batch_percentage` to handle memory constraints

### Batch Size Considerations

- For the first stage training, avoid using mixed precision with small batch sizes as it can cause NaN loss values
- Recommended batch size is 16 for most scenarios

### Non-English Datasets

- Use the multilingual PL-BERT that supports 14 languages
- For other languages, train a language-specific PL-BERT model

Sources: [README.md:73-75]()

## Fine-tuning Data Preparation

When fine-tuning StyleTTS 2 on new speakers, you need:

1. Prepare audio data from the target speaker (about 1 hour of speech data is recommended)
2. Create a data list in the same format: `filename.wav|transcription|speaker`
3. Use the `config_ft.yml` file instead of the standard configuration
4. Make sure the pre-trained model checkpoint is available

Sources: [README.md:78-87]()

---

