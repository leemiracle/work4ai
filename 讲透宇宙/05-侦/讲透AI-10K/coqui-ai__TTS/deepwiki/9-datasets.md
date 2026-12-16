<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 9 Datasets · fetched 2026-11-19 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/VERSION](TTS/VERSION)
- [TTS/__init__.py](TTS/__init__.py)
- [TTS/bin/compute_embeddings.py](TTS/bin/compute_embeddings.py)
- [TTS/bin/find_unique_chars.py](TTS/bin/find_unique_chars.py)
- [docs/source/tts_datasets.md](docs/source/tts_datasets.md)
- [notebooks/dataset_analysis/AnalyzeDataset.ipynb](notebooks/dataset_analysis/AnalyzeDataset.ipynb)
- [notebooks/dataset_analysis/PhonemeCoverage.ipynb](notebooks/dataset_analysis/PhonemeCoverage.ipynb)
- [tests/data_tests/test_dataset_formatters.py](tests/data_tests/test_dataset_formatters.py)

</details>



## Introduction

This document provides comprehensive information about datasets in the Coqui TTS system - how they are configured, loaded, formatted, and processed for training and evaluating text-to-speech models. Datasets are a critical component of the TTS system, providing the speech data necessary for training models to generate natural-sounding speech.

For information about training on these datasets, see [Training System](#5).

## Dataset Architecture

Datasets in Coqui TTS are organized through a flexible formatting system that standardizes different dataset structures into a common format for model training and evaluation. The dataset system interfaces with the training pipeline to provide batched data for model training.

```mermaid
graph TD
    subgraph "Dataset System"
        DC["BaseDatasetConfig"] --> DF["Dataset Formatters"]
        DF --> DL["load_tts_samples()"]
        DL --> DS["Dataset Classes"]
        TP["Text Processing"] --> DS
        AP["Audio Processing"] --> DS
    end
    
    subgraph "External Data"
        RAW["Audio Files"] --> DF
        META["Metadata Files"] --> DF
    end
    
    subgraph "Training System"
        DS --> TR["Training Loop"]
    end
```

Sources: `TTS/bin/compute_embeddings.py`, `notebooks/dataset_analysis/AnalyzeDataset.ipynb`

## Dataset Loading Process

The dataset loading process in Coqui TTS follows a pipeline that converts raw dataset files into training-ready samples:

```mermaid
flowchart TD
    subgraph "Dataset Loading Process"
        CONFIG["Dataset Configuration"] --> LOAD["load_tts_samples()"]
        LOAD --> FORMATTER["Apply Dataset Formatter"]
        FORMATTER --> SAMPLES["Raw Samples"]
        SAMPLES --> SPLIT["Train/Eval Split"]
        SPLIT --> TRAIN["Training Samples"]
        SPLIT --> EVAL["Evaluation Samples"]
    end
    
    subgraph "Sample Format"
        ITEM["Sample Dictionary"] 
        TEXT["text: transcription"] --> ITEM
        AUDIO["audio_file: path to wav"] --> ITEM
        SPEAKER["speaker_name: speaker id"] --> ITEM
        UNIQUE["audio_unique_name: unique identifier"] --> ITEM
    end
```

Sources: `TTS/bin/compute_embeddings.py:33-49`, `TTS/bin/find_unique_chars.py:26-28`

## Dataset Configuration

Datasets are configured using the `BaseDatasetConfig` class, which specifies all the information needed to load and process a dataset:

```mermaid
classDiagram
    class BaseDatasetConfig {
        +formatter: str
        +dataset_name: str
        +path: str
        +meta_file_train: str
        +meta_file_val: str
        +language: str
    }
```

An example configuration:

```python
dataset_config = BaseDatasetConfig(
    formatter="ljspeech",
    dataset_name="LJSpeech-1.1",
    path="/path/to/LJSpeech-1.1/",
    meta_file_train="metadata.csv"
)
```

To load samples from this configuration:

```python
train_samples, eval_samples = load_tts_samples(dataset_config, eval_split=True)
```

Sources: `TTS/bin/compute_embeddings.py:32-44`, `notebooks/dataset_analysis/AnalyzeDataset.ipynb:46-49`

## Supported Dataset Formatters

Coqui TTS provides formatters for various dataset layouts. Each formatter converts a specific dataset structure into a standardized format used by the training pipeline. The formatter system makes it easy to integrate new datasets with minimal code.

Each formatter creates a list of dictionaries with at least:
- `text`: The text transcription
- `audio_file`: Path to the audio file
- `speaker_name`: Speaker identifier (for multi-speaker datasets)
- `audio_unique_name`: Unique identifier for each audio sample

Custom formatters can be created by following this pattern:

```python
def custom_formatter(root_path, meta_file, **kwargs):
    items = []
    # Process dataset-specific files
    # Create standardized items
    items.append({
        "text": text,
        "audio_file": audio_path,
        "speaker_name": speaker,
        "audio_unique_name": f"{dataset_name}#{audio_path}"
    })
    return items
```

Sources: `tests/data_tests/test_dataset_formatters.py:8-17`, `notebooks/dataset_analysis/AnalyzeDataset.ipynb:58-68`

## Dataset Analysis Tools

Coqui TTS includes utilities for analyzing datasets to ensure they have good characteristics for training TTS models:

### Text and Audio Statistics

The `AnalyzeDataset.ipynb` notebook provides tools to analyze:
- Text length distribution
- Audio duration statistics
- Text-duration correlation
- Word frequencies
- Outlier detection

This analysis helps identify potential issues in the dataset, such as incorrect alignments or unusual durations.

### Phoneme Coverage Analysis

The `PhonemeCoverage.ipynb` notebook analyzes phoneme distribution in a dataset, which is important for ensuring good coverage of all sounds in a language:

```python
# Example from the notebook
s = ""
phonemeString = s.join(phonemes)
d = {}
collections._count_elements(d, phonemeString)
sorted_d = dict(sorted(d.items(), key=operator.itemgetter(1), reverse=True))
```

The notebook generates visualizations showing the distribution of phonemes in your dataset, allowing you to identify potentially under-represented phonemes.

Sources: `notebooks/dataset_analysis/AnalyzeDataset.ipynb:135-190`, `notebooks/dataset_analysis/PhonemeCoverage.ipynb:158-172`

## Computing Speaker Embeddings

For multi-speaker TTS models, Coqui TTS provides a utility to compute speaker embeddings from a dataset:

```bash
python TTS/bin/compute_embeddings.py \
    --model_path speaker_encoder_model.pth \
    --config_path speaker_encoder_config.json \
    --config_dataset_path dataset_config.json \
    --output_path speakers.pth
```

This utility processes all audio files in a dataset and generates embeddings that represent the voice characteristics of each speaker, which can be used for voice cloning or speaker adaptation.

The embeddings are saved as a dictionary mapping unique audio identifiers to their speaker embeddings:

```python
speaker_mapping[embedding_key] = {}
speaker_mapping[embedding_key]["name"] = class_name
speaker_mapping[embedding_key]["embedding"] = embedd
```

Sources: `TTS/bin/compute_embeddings.py:15-97`

## Compatible Public Datasets

The following public datasets are known to work well with Coqui TTS:

| Dataset | Language | Description |
|---------|----------|-------------|
| [LJ Speech](https://keithito.com/LJ-Speech-Dataset/) | English | Single female speaker, ~24 hours |
| [Nancy](http://www.cstr.ed.ac.uk/projects/blizzard/2011/lessac_blizzard2011/) | English | Single speaker, high quality |
| [TWEB](https://www.kaggle.com/bryanpark/the-world-english-bible-speech-dataset) | English | Single speaker, audio book | 
| [LibriTTS](https://openslr.org/60/) | English | Multi-speaker, cleaned subset of LibriSpeech |
| [VCTK](https://datashare.ed.ac.uk/handle/10283/2950) | English | ~110 speakers with various accents |
| [M-AI-Labs](http://www.caito.de/2019/01/the-m-ailabs-speech-dataset/) | Multilingual | Various speakers and languages |
| [Thorsten OGVD](https://github.com/thorstenMueller/deep-learning-german-tts) | German | Single male speaker |
| [Kokoro](https://www.kaggle.com/kaiida/kokoro-speech-dataset-v11-small/version/1) | Japanese | Female speaker |
| [LADA](https://github.com/egorsmkv/ukrainian-tts-datasets/tree/main/lada) | Ukrainian | Female speaker |

Sources: `docs/source/tts_datasets.md:1-17`

## Creating Custom Datasets

To create a custom dataset for Coqui TTS:

1. Organize your audio files (preferably WAV format with 22050Hz sampling rate)
2. Create a metadata file that maps audio files to their transcriptions
3. Implement a custom formatter if needed, or use one of the existing formatters
4. Configure the dataset using `BaseDatasetConfig`

Example metadata format (LJSpeech style):
```
file1|The transcription for file one.
file2|Another transcription example.
```

Sources: `notebooks/dataset_analysis/AnalyzeDataset.ipynb:58-68`

## Finding Unique Characters in a Dataset

The `find_unique_chars.py` script allows you to analyze the character distribution in your dataset:

```bash
python TTS/bin/find_unique_chars.py --config_path config.json
```

This script:
1. Loads all text from the dataset
2. Finds all unique characters
3. Reports on character distributions (all characters, lowercase, etc.)

The output helps ensure your dataset covers all necessary characters for the target language.

Sources: `TTS/bin/find_unique_chars.py:9-45`

## What Makes a Good Dataset

For training high-quality TTS models, a dataset should have:

1. **Consistent audio quality**: Professional recording setup, minimal background noise
2. **Professional voice talent**: Clear pronunciation and consistent speaking style
3. **Good phoneme coverage**: All phonemes in the target language should be well-represented
4. **Appropriate length**: Typically 10+ hours for single-speaker models
5. **Accurate transcriptions**: Text should exactly match the audio content
6. **Balanced sentence lengths**: Mix of short, medium, and long sentences
7. **Varied prosody**: Natural variation in intonation, stress, and rhythm

The analysis tools mentioned above can help determine if your dataset meets these criteria.

Sources: `notebooks/dataset_analysis/PhonemeCoverage.ipynb:9-26`

---

