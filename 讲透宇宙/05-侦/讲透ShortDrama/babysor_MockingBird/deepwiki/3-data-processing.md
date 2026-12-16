<!-- source: DeepWiki mcp.deepwiki.com · repo babysor/MockingBird · page 3 Data Processing · fetched 2026-11-12 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- Dockerfile
- datasets_download/CN.txt
- datasets_download/EU.txt
- datasets_download/US.txt
- datasets_download/datasets.sha256sum
- datasets_download/default.txt
- datasets_download/download.sh
- datasets_download/extract.sh
- docker-compose.yml
- models/synthesizer/preprocess.py
- models/synthesizer/preprocess_audio.py
- pre.py

</details>



This document explains how MockingBird acquires, processes, and transforms raw audio datasets into the structured data needed for training and inference. The data processing pipeline is a crucial first step that prepares audio data for use in the encoder, synthesizer, and vocoder components. For information about training models with the processed data, see [Model Training](#4).

## Supported Datasets

MockingBird primarily supports Mandarin Chinese speech datasets. The system is designed to work with the following datasets from OpenSLR:

| Dataset Name | Description | Source |
|-------------|------------|--------|
| aidatatang_200zh | 200-hour Mandarin speech corpus | OpenSLR Resource 62 |
| aidatatang_200zh_s | Simplified version of aidatatang_200zh | OpenSLR Resource 62 |
| magicdata | Mandarin speech corpus | OpenSLR Resource 68 |
| aishell3 | Multi-speaker Mandarin speech corpus | OpenSLR Resource 93 |
| data_aishell | Mandarin speech corpus | OpenSLR Resource 33 |

Sources: [pre.py:6-12](), [models/synthesizer/preprocess.py:12-40]()

## Data Processing Pipeline Overview

The overall data processing flow in MockingBird transforms raw audio files into a structured format suitable for training the three core models.

### Data Processing Flow

```mermaid
flowchart TD
    A["Raw Audio Datasets"] --> B["Dataset Download & Extraction"]
    B --> C["Audio Preprocessing"]
    C --> D["Feature Extraction"]
    
    D --> E["Mel Spectrograms"]
    D --> F["Speaker Embeddings"]
    D --> G["Emotion Embeddings (Optional)"]
    
    E --> H["Processed Data Directory Structure"]
    F --> H
    G --> H
    
    H --> I["Model Training"]
```

This pipeline is orchestrated primarily by the `pre.py` script, which serves as the entry point for the entire preprocessing workflow.

Sources: [pre.py:1-77](), [models/synthesizer/preprocess.py:45-104]()

## Dataset Acquisition

Datasets are downloaded from OpenSLR using one of several mirror URLs specified in the dataset download files:

```mermaid
flowchart TD
    A["aria2c Download Tool"] --> B["download.sh Script"]
    C["Mirror URL Files"] --> B
    
    B --> D["Downloaded Archives"]
    D --> E["extract.sh Script"]
    
    E --> F["Extracted Datasets"]
    F --> G["Dataset Directory Structure"]
    
    C --> H{{"Mirror Selection"}}
    H --> I["default.txt"]
    H --> J["US.txt"]
    H --> K["EU.txt"]
    H --> L["CN.txt"]
```

The process involves:
1. Selecting a mirror (controlled by `DATASET_MIRROR` environment variable)
2. Downloading dataset archives using `aria2c`
3. Verifying downloads with SHA256 checksums
4. Extracting archives to the appropriate directory structure

Sources: [datasets_download/download.sh](), [datasets_download/extract.sh](), [datasets_download/default.txt](), [datasets_download/US.txt](), [datasets_download/EU.txt](), [datasets_download/CN.txt]()

## Audio Preprocessing

The audio preprocessing pipeline transforms raw audio files into a format suitable for feature extraction:

```mermaid
flowchart TD
    A["Raw Audio File"] --> B["Load Audio (librosa)"]
    B --> C["Volume Normalization"]
    C --> D["Trim Silence (webrtcvad)"]
    D --> E["Denoise (logmmse)"]
    
    E --> F["Process Utterance"]
    F --> G["Skip If Too Short/Long"]
    F --> H["Compute Mel Spectrogram"]
    
    H --> I["Save as NumPy Arrays"]
    I --> J["audio-*.npy"]
    I --> K["mel-*.npy"]
    
    L["Text Transcript"] --> M["Pinyin Conversion"]
    M --> N["Processed Text"]
    N --> I
```

Key preprocessing steps include:
1. Loading audio with the specified sample rate
2. Normalizing and rescaling audio volume
3. Trimming silence at the beginning and end
4. Applying noise reduction using logmmse
5. Converting text to pinyin format (for Chinese)
6. Computing mel spectrograms
7. Saving processed audio and spectrograms as NumPy arrays

Sources: [models/synthesizer/preprocess_audio.py:47-83](), [models/synthesizer/preprocess_audio.py:86-103]()

## Feature Extraction

After preprocessing, the system extracts three types of features from the audio:

### Feature Extraction Process

```mermaid
flowchart TD
    A["Processed Audio (.npy)"] --> B["create_embeddings()"]
    A --> C["create_emo() (Optional)"]
    
    D["Encoder Model"] --> B
    B --> E["Speaker Embeddings"]
    E --> F["embeds/embed-*.npy"]
    
    G["Wav2Vec2 Model"] --> C
    C --> H["Emotion Embeddings"]
    H --> I["emo/emo-*.npy"]
    
    J["Metadata File (train.txt)"] --> K["Links Files Together"]
    F --> K
    I --> K
```

1. **Mel Spectrograms**: Generated during preprocessing, these represent the audio in a format suitable for the synthesizer.
2. **Speaker Embeddings**: Created by the encoder model, these capture the unique voice characteristics of each speaker.
3. **Emotion Embeddings (Optional)**: Created using a Wav2Vec2 model to capture emotional characteristics of the speech.

Sources: [models/synthesizer/preprocess.py:105-156](), [models/synthesizer/preprocess_audio.py:21-45]()

## Data Organization

The processed data is organized in a specific directory structure to facilitate model training:

```mermaid
flowchart TD
    A["SV2TTS/synthesizer/"] --> B["mels/"]
    A --> C["audio/"]
    A --> D["embeds/"]
    A --> E["emo/ (Optional)"]
    A --> F["train.txt"]
    
    B --> G["mel-*.npy Files"]
    C --> H["audio-*.npy Files"]
    D --> I["embed-*.npy Files"]
    E --> J["emo-*.npy Files"]
    
    F --> K["Metadata Entries:\nWAV_file|MEL_file|EMBED_file|AUDIO_length|MEL_frames|TEXT"]
```

The `train.txt` metadata file contains pipe-separated values for each utterance with:
- Audio filename
- Mel spectrogram filename
- Embedding filename
- Audio length in samples
- Mel frames count
- Text transcript

Sources: [pre.py:51-53](), [models/synthesizer/preprocess.py:55-103]()

## Processing Command Interface

The `pre.py` script serves as the main interface for data preprocessing:

```mermaid
sequenceDiagram
    participant User
    participant pre.py
    participant preprocess.py
    participant preprocess_audio.py
    
    User->>pre.py: python pre.py datasets_root [options]
    pre.py->>pre.py: Parse arguments
    pre.py->>preprocess.py: preprocess_dataset()
    
    preprocess.py->>preprocess.py: Read transcript data
    preprocess.py->>preprocess_audio.py: Process each speaker dir
    preprocess_audio.py->>preprocess_audio.py: _split_on_silences()
    preprocess_audio.py->>preprocess_audio.py: _process_utterance()
    
    preprocess_audio.py-->>preprocess.py: Return metadata
    preprocess.py-->>pre.py: Complete preprocessing
    
    pre.py->>preprocess.py: create_embeddings()
    preprocess.py->>preprocess.py: Generate speaker embeddings
    
    alt Emotion Extraction Enabled
        pre.py->>preprocess.py: create_emo()
        preprocess.py->>preprocess.py: Generate emotion embeddings
    end
    
    pre.py-->>User: Preprocessing complete
```

Key command-line options include:
- `--out_dir`: Output directory for processed files
- `--n_processes`: Number of parallel processing workers
- `--skip_existing`: Skip already processed files
- `--no_trim`: Disable silence trimming
- `--dataset`: Dataset to process (e.g., "aidatatang_200zh")
- `--emotion_extract`: Enable emotion embedding extraction

Sources: [pre.py:15-48](), [pre.py:72-77]()

## Multiprocessing Support

The system employs multiprocessing to speed up computationally intensive tasks:

```mermaid
flowchart LR
    A["Main Process"] --> B["Pool(n_processes)"]
    
    B --> C["Worker 1: Process Speaker"]
    B --> D["Worker 2: Process Speaker"]
    B --> E["Worker 3: Process Speaker"]
    B --> F["..."]
    
    G["Main Process"] --> H["Pool(n_processes_embed)"]
    
    H --> I["Worker 1: Create Embedding"]
    H --> J["Worker 2: Create Embedding"]
    H --> K["Worker 3: Create Embedding"]
    H --> L["..."]
```

Multiprocessing is implemented for:
1. Processing audio data from different speakers in parallel
2. Creating speaker embeddings in parallel
3. Creating emotion embeddings in parallel (if enabled)

The number of parallel processes can be controlled using the `--n_processes` and `--n_processes_embed` command-line options.

Sources: [models/synthesizer/preprocess.py:84-89](), [models/synthesizer/preprocess.py:137-138](), [models/synthesizer/preprocess.py:155-156]()

## Docker Integration

The data processing pipeline is integrated with Docker for simplified setup and execution:

```mermaid
flowchart TD
    A["docker-compose.yml"] --> B["Docker Container"]
    
    B --> C["docker-entrypoint.sh"]
    C --> D["Download Datasets"]
    D --> E["Extract Datasets"]
    E --> F["Preprocess Datasets"]
    F --> G["Train Models"]
    
    H["Environment Variables"] --> B
    H --> I["DATASET_MIRROR"]
    H --> J["TRAIN_DATASETS"]
    H --> K["TRAIN_SKIP_EXISTING"]
    
    L["Mounted Volumes"] --> M["datasets/"]
    L --> N["synthesizer/saved_models/"]
```

Docker environment variables control aspects of preprocessing:
- `DATASET_MIRROR`: Which mirror to use for downloads (default, US, EU, CN)
- `TRAIN_DATASETS`: Space-separated list of datasets to process
- `TRAIN_SKIP_EXISTING`: Whether to skip already processed files

Sources: [Dockerfile](), [docker-compose.yml]()

## Relationship to System Components

The processed data serves specific roles in each of MockingBird's core components:

```mermaid
flowchart TD
    subgraph "Data Processing"
        A["Raw Audio"] --> B["Processed Audio"]
        B --> C["Mel Spectrograms"]
        B --> D["Speaker Embeddings"]
        B --> E["Emotion Embeddings"]
    end
    
    subgraph "Core Components"
        F["Encoder"] 
        G["Synthesizer"]
        H["Vocoder"]
    end
    
    D --> F
    C --> G
    D --> G
    E --> G
    C --> H
    
    F --> I["Training: Speaker Recognition"]
    G --> J["Training: Text-to-Mel Generation"]
    H --> K["Training: Mel-to-Waveform Generation"]
```

- **Encoder**: Trained to convert audio into speaker embeddings that capture voice identity
- **Synthesizer**: Trained to generate mel spectrograms from text and speaker embeddings
- **Vocoder**: Trained to convert mel spectrograms back into audio waveforms

Sources: [pre.py:1-3](), [models/synthesizer/preprocess_audio.py:4-5]()

---

