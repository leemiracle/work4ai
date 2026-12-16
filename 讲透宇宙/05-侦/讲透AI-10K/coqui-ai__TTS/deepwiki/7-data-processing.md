<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 7 Data Processing · fetched 2026-11-19 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_embeddings.py](TTS/bin/compute_embeddings.py)
- [TTS/bin/find_unique_chars.py](TTS/bin/find_unique_chars.py)
- [TTS/tts/utils/text/__init__.py](TTS/tts/utils/text/__init__.py)
- [notebooks/dataset_analysis/AnalyzeDataset.ipynb](notebooks/dataset_analysis/AnalyzeDataset.ipynb)
- [notebooks/dataset_analysis/PhonemeCoverage.ipynb](notebooks/dataset_analysis/PhonemeCoverage.ipynb)
- [tests/data_tests/test_dataset_formatters.py](tests/data_tests/test_dataset_formatters.py)
- [tests/inputs/test_config.json](tests/inputs/test_config.json)

</details>



## Purpose

This document provides an overview of the data processing system in Coqui TTS, which handles the preparation of text and audio data for both training and inference. Data processing is a critical component that bridges raw input data and the models that generate speech. For specific details about text normalization, cleaning, and tokenization, see [Text Processing](#7.1). For details about audio preprocessing and feature extraction, see [Audio Processing](#7.2).

## Data Processing Overview

```mermaid
graph TD
    subgraph "Input Data"
        TextData["Raw Text Data"]
        AudioData["Raw Audio Files"]
    end
    
    subgraph "Data Processing"
        TextProcessing["Text Processing Pipeline"]
        AudioProcessing["Audio Processing Pipeline"]
        DatasetLoading["Dataset Loading & Formatting"]
    end
    
    subgraph "Output"
        ProcessedData["Processed Training Data"]
        TrainingReady["Training-Ready Features"]
    end
    
    TextData --> TextProcessing
    AudioData --> AudioProcessing
    TextProcessing --> DatasetLoading
    AudioProcessing --> DatasetLoading
    DatasetLoading --> ProcessedData
    ProcessedData --> TrainingReady
```

Sources: [TTS/bin/find_unique_chars.py:9-45](), [notebooks/dataset_analysis/PhonemeCoverage.ipynb]()

## Processing Pipeline

The complete data processing pipeline transforms raw text and audio into formats suitable for model training or inference:

```mermaid
graph LR
    subgraph "Text Processing"
        RawText["Raw Text"] --> TextCleaning["Text Cleaning"]
        TextCleaning --> TextNormalization["Text Normalization"]
        TextNormalization --> Tokenization["Tokenization (TTSTokenizer)"]
        Tokenization --> Phonemization["Phonemization (optional)"]
    end
    
    subgraph "Audio Processing"
        RawAudio["Raw Audio"] --> AudioLoading["Audio Loading"]
        AudioLoading --> FeatureExtraction["Spectrogram/Mel Extraction"]
        FeatureExtraction --> FeatureNormalization["Feature Normalization"]
    end
    
    subgraph "Dataset Processing"
        MetaFiles["Metadata Files"] --> Formatters["Dataset Formatters"]
        Formatters --> SampleLoading["load_tts_samples()"]
        Phonemization --> SampleLoading
        FeatureNormalization --> SampleLoading
        SampleLoading --> DatasetItems["Dataset Items"]
    end
```

Sources: [TTS/tts/utils/text/__init__.py:1-2](), [TTS/bin/compute_embeddings.py:15-99]()

## Dataset Loading and Formatting

Coqui TTS uses a flexible dataset loading system that supports multiple dataset formats and configurations:

```mermaid
classDiagram
    class BaseDatasetConfig {
        +formatter: str
        +path: str
        +meta_file_train: str
        +meta_file_val: str
    }
    
    class load_tts_samples {
        +loads training and eval samples
    }
    
    class DatasetFormatter {
        +parses dataset-specific metadata
        +returns list of items
    }
    
    class DatasetItem {
        +text: str
        +audio_file: str
        +speaker_name: str
    }
    
    BaseDatasetConfig --> load_tts_samples: configures
    load_tts_samples --> DatasetFormatter: uses
    DatasetFormatter --> DatasetItem: produces
```

Sources: [TTS/bin/find_unique_chars.py:23-28](), [tests/data_tests/test_dataset_formatters.py:1-17]()

### Dataset Items

Each dataset item typically contains:

| Field | Description |
|-------|-------------|
| `text` | The raw or normalized text |
| `audio_file` | Path to the corresponding audio file |
| `speaker_name` | Speaker identifier (for multi-speaker datasets) |
| `audio_unique_name` | Unique identifier for the audio clip |
| `root_path` | Root directory of the dataset |

Sources: [TTS/bin/compute_embeddings.py:58-74](), [notebooks/dataset_analysis/AnalyzeDataset.ipynb:58-68]()

### Dataset Formatters

Formatters are responsible for parsing dataset-specific metadata files and creating standardized items. Examples include:

- `ljspeech`: For the LJSpeech dataset format
- `common_voice`: For the Mozilla Common Voice dataset
- `vctk`: For the VCTK multi-speaker dataset

Sources: [tests/data_tests/test_dataset_formatters.py:9-17](), [notebooks/dataset_analysis/AnalyzeDataset.ipynb:46-68]()

## Data Analysis Tools

Coqui TTS provides several tools for analyzing datasets before training:

### Phoneme Coverage Analysis

```mermaid
graph TD
    Config["Configuration"] --> LoadDataset["Load Dataset"]
    LoadDataset --> TextProcessing["Process Text"]
    TextProcessing --> PhonemizeTexts["Phonemize Texts"]
    PhonemizeTexts --> CollectStats["Collect Statistics"]
    CollectStats --> Visualization["Visualize Distribution"]
```

The phoneme coverage tool analyzes the distribution of phonemes in a dataset to ensure balanced coverage, which is important for high-quality synthesis.

Sources: [notebooks/dataset_analysis/PhonemeCoverage.ipynb:36-222]()

### Dataset Statistics Analysis

```mermaid
graph TD
    LoadDataset["Load Dataset"] --> ExtractFeatures["Extract Features"]
    ExtractFeatures --> AnalyzeStats["Analyze Statistics"]
    AnalyzeStats --> WordFrequency["Word Frequency"]
    AnalyzeStats --> TextLengthDistribution["Text Length Distribution"]
    AnalyzeStats --> AudioDurationDistribution["Audio Duration Distribution"]
    AnalyzeStats --> TextVsAudioCorrelation["Text vs Audio Duration Correlation"]
```

This tool analyzes various statistics to identify potential issues:
- Outliers in audio duration
- Correlation between text length and audio duration
- Word frequency distribution

Sources: [notebooks/dataset_analysis/AnalyzeDataset.ipynb:136-396]()

## Speaker Embeddings Processing

For multi-speaker TTS models, speaker embeddings are computed from audio samples:

```mermaid
graph LR
    AudioFiles["Audio Files"] --> SpeakerEncoder["Speaker Encoder Model"]
    SpeakerEncoder --> Embeddings["Speaker Embeddings"]
    Embeddings --> SpeakerManager["SpeakerManager"]
    SpeakerManager --> TTSModel["TTS Model"]
```

The `compute_embeddings.py` script processes audio files to extract speaker embeddings, which are then stored in a mapping file for use during training and inference.

Sources: [TTS/bin/compute_embeddings.py:15-99]()

## Configuration

Data processing components are configured through JSON configuration files:

### Audio Configuration

```json
{
    "audio": {
        "num_mels": 80,
        "fft_size": 1024,
        "sample_rate": 22050,
        "hop_length": 256,
        "win_length": 1024,
        "preemphasis": 0.97,
        "min_level_db": -100,
        "ref_level_db": 20,
        "signal_norm": true,
        "symmetric_norm": true,
        "clip_norm": true
    }
}
```

This configures spectral analysis parameters, normalization options, and feature extraction settings.

Sources: [tests/inputs/test_config.json:2-24]()

### Text Processing Configuration

```json
{
    "characters": {
        "pad": "_",
        "eos": "~",
        "bos": "^",
        "characters": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!'(),-.:;? ",
        "punctuations": "!'(),-.:;? ",
        "phonemes": "iyɨʉɯuɪʏʊeøɘəɵɤoɛœɜɞʌɔæɐaɶɑɒᵻʘɓǀɗǃʄǂɠǁʛpbtdʈɖcɟkɡqɢʔɴŋɲɳnɱmʙrʀⱱɾɽɸβfvθðszʃʒʂʐçʝxɣχʁħʕhɦɬɮʋɹɻjɰlɭʎʟˈˌːˑʍwɥʜʢʡɕʑɺɧɚ˞ɫʲ"
    },
    "text_cleaner": "english_cleaners"
}
```

This configures the character set, special tokens, phoneme set, and text cleaning approach.

Sources: [tests/inputs/test_config.json:26-38]()

## Integration with Training and Inference

The data processing pipeline integrates with both training and inference workflows:

### Training Workflow

```mermaid
graph TD
    Config["Configuration"] --> DatasetLoading["Dataset Loading"]
    DatasetLoading --> TextProcessing["Text Processing"]
    DatasetLoading --> AudioProcessing["Audio Processing"]
    TextProcessing --> Batching["Batch Formation"]
    AudioProcessing --> Batching
    Batching --> ModelTraining["Model Training"]
```

During training, the processed text and audio features are batched and fed to the model. The text processing pipeline handles normalization, cleaning, and tokenization, while the audio processing pipeline extracts spectral features from raw audio.

### Inference Workflow

```mermaid
graph TD
    InputText["Input Text"] --> TextProcessing["Text Processing"]
    TextProcessing --> ModelInference["Model Inference"]
    SpeakerEmbedding["Speaker Embedding (optional)"] --> ModelInference
    ModelInference --> AudioFeatures["Generated Audio Features"]
    AudioFeatures --> AudioPostprocessing["Audio Post-processing"]
    AudioPostprocessing --> OutputAudio["Output Audio"]
```

During inference, only the text processing pipeline is used initially to prepare the input, while audio processing is applied to the generated output.

## Summary

The Coqui TTS data processing system provides a comprehensive framework for preparing text and audio data for both training and inference. It handles text normalization, cleaning, and tokenization, as well as audio feature extraction and normalization. The system is highly configurable and supports various dataset formats through a flexible loading mechanism.

For more detailed information about specific components, refer to:
- [Text Processing](#7.1)
- [Audio Processing](#7.2)
- [Datasets](#9)

---

