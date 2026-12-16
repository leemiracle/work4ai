<!-- source: DeepWiki mcp.deepwiki.com · repo voice-cloning-app/Voice-Cloning-App · page 4 Dataset Creation · fetched 2026-11-12 -->

# Dataset Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- application/utils.py
- dataset/analysis.py
- dataset/clip_generator.py
- dataset/create_dataset.py
- dataset/extend_existing_dataset.py
- docs/dataset.md
- docs/images/manage-datasets.PNG
- docs/synthesis.md
- docs/training.md
- tests/test_dataset.py

</details>



This document covers the dataset creation process in the Voice Cloning App, explaining how raw audio and text are processed into structured training datasets for voice model training. For information about training models with these datasets, see [Model Training](#5).

## Introduction

The dataset creation system transforms audio recordings and corresponding text into a structured collection of short audio clips with matched transcriptions. These datasets are essential for training voice cloning models that can accurately reproduce a speaker's voice characteristics.

The system supports:
- Creating new datasets from scratch
- Extending existing datasets with additional audio
- Analyzing dataset metrics
- Importing externally created datasets

Sources: [dataset/create_dataset.py:18-66](), [dataset/extend_existing_dataset.py:21-67]()

## Dataset Creation Process Overview

```mermaid
flowchart TD
    A["Audio File + Text/Subtitles"] --> B["convert_audio()"]
    B --> C["clip_generator()"]
    C --> D["Forced Alignment / VAD"]
    D --> E["Audio Segmentation"]
    E --> F1["Transcription Model"]
    E --> F2["Audio Clips"]
    F1 --> G1["Text Transcription"]
    F2 --> G2["Audio Dataset"]
    G1 --> H["metadata.csv"]
    G2 --> I["wavs/ folder"]
    H --> J["Dataset Analysis"]
    I --> J
    J --> K["info.json"]

    subgraph "Key Components"
    B
    C
    D
    E
    F1
    end
```

The dataset creation process follows these main steps:
1. Convert input audio to the required format
2. Generate clips from text/subtitles using forced alignment or voice activity detection
3. Transcribe audio clips using a speech recognition model
4. Match transcriptions with original text
5. Create a structured dataset with metadata
6. Generate dataset statistics and analysis

Sources: [dataset/create_dataset.py:61-93](), [dataset/clip_generator.py:255-398]()

## Dataset Structure

A complete voice dataset consists of the following components:

```mermaid
graph TD
    A["Dataset Directory"] --> B["wavs/ - Audio Clips"]
    A --> C["unlabelled/ - Unmatched Clips"]
    A --> D["metadata.csv - Text Labels"]
    A --> E["info.json - Dataset Statistics"]
    A --> F["align.json - Alignment Data"]

    B --> G["Short WAV Files<br/>(1-10 seconds each)"]
    C --> H["Unidentified Audio Clips"]
    D --> I["Filename|Transcription<br/>Format"]
    E --> J["Duration, Clip Count<br/>Word Statistics"]
    F --> K["Detailed Alignment<br/>Information"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

Key components:
- **wavs/**: Directory containing segmented audio clips (WAV format)
- **unlabelled/**: Directory containing audio clips that couldn't be matched with text
- **metadata.csv**: Text file mapping audio filenames to transcriptions
- **info.json**: JSON file with dataset statistics
- **align.json**: JSON file with detailed alignment information (timestamps, confidence scores)

Sources: [dataset/create_dataset.py:65-70](), [dataset/clip_generator.py:389-395]()

## Creating a New Dataset

The `create_dataset` function is the main entry point for creating a new dataset:

```mermaid
sequenceDiagram
    participant User
    participant create_dataset as "create_dataset()"
    participant convert_audio as "convert_audio()"
    participant clip_generator as "clip_generator()"
    participant save_dataset_info as "save_dataset_info()"
    
    User->>create_dataset: text_path, audio_path
    create_dataset->>convert_audio: audio_path
    convert_audio-->>create_dataset: converted_audio
    create_dataset->>clip_generator: converted_audio, text_path
    clip_generator-->>create_dataset: clip_lengths
    create_dataset->>save_dataset_info: metadata, clips, info_path
    save_dataset_info-->>create_dataset: info.json created
    create_dataset-->>User: Dataset created
```

Key parameters:
- `text_path`: Path to source text or subtitles file
- `audio_path`: Path to audio file (WAV format)
- `transcription_model`: Speech recognition model instance
- `output_folder`: Destination folder for the dataset
- `min_length`: Minimum clip duration in seconds (default: 1.0)
- `max_length`: Maximum clip duration in seconds (default: 10.0)
- `min_confidence`: Minimum confidence threshold (default: 0.85)
- `combine_clips`: Whether to combine short clips (default: True)

Sources: [dataset/create_dataset.py:19-92]()

## Clip Generation Process

The clip generation process is the core of dataset creation and is implemented in `clip_generator.py`:

```mermaid
flowchart TD
    A["clip_generator()"] --> B{"Is subtitle file?"}
    B -->|Yes| C["generate_clips_from_subtitles()"]
    B -->|No| D["generate_clips_from_textfile()"]
    
    C --> E["Cut audio based on subtitle timestamps"]
    D --> F["Forced alignment with text"]
    
    E --> G["Transcribe clips"]
    F --> G
    
    G --> H["Score similarity of transcription vs original text"]
    H --> I{"Score > min_confidence?"}
    I -->|Yes| J["Keep clip"]
    I -->|No| K["Move to unlabelled"]
    
    J --> L{"combine_clips = True?"}
    L -->|Yes| M["clip_combiner()"]
    L -->|No| N["Final clips"]
    M --> N
    
    N --> O["Add silence padding"]
    O --> P["Generate metadata.csv"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style L fill:#f5f5f5,stroke:#333
```

The `clip_generator` function handles both text files and subtitle files:
- For subtitle files, it extracts clips based on subtitle timestamps
- For text files, it uses forced alignment to match audio with text
- Each clip is transcribed and scored for similarity with the original text
- Clips with high similarity scores are kept, others are moved to "unlabelled"
- If enabled, the `clip_combiner` function merges short clips together
- Silence is added to the end of each clip for better model training

Sources: [dataset/clip_generator.py:93-171](), [dataset/clip_generator.py:174-252](), [dataset/clip_generator.py:255-398]()

## Clip Combining

The clip combiner is used to merge short audio segments into longer clips when possible:

```mermaid
flowchart LR
    A["clip_combiner()"] --> B["Group sequential clips"]
    B --> C{"Combined length > max_length?"}
    C -->|Yes| D["Create new clip"]
    C -->|No| E["Continue grouping"]
    D --> F["Join text with commas"]
    E --> C
    F --> G["Cut combined audio"]
    G --> H["Average confidence scores"]
    H --> I["Return combined clips"]
    
    style A fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

The `clip_combiner` function:
- Takes a list of clip metadata and the original audio file
- Combines sequential clips as long as they don't exceed the maximum length
- Joins the text transcriptions with commas
- Creates a new audio file with the combined audio
- Averages the confidence scores of the combined clips

Sources: [dataset/clip_generator.py:20-90](), [tests/test_dataset.py:142-221]()

## Transcription Models

The system supports multiple transcription models through a common interface:

```mermaid
classDiagram
    class TranscriptionModel {
        <<Abstract>>
        +load_audio(path)
        +transcribe(path) str
    }
    
    class DeepSpeech {
        -model_path: str
        +load_audio(path)
        +transcribe(path) str
    }
    
    class Silero {
        -language: str
        +load_audio(path)
        +transcribe(path) str
    }
    
    TranscriptionModel <|-- DeepSpeech
    TranscriptionModel <|-- Silero
    TranscriptionModel <|-- FakeTranscriptionModel
    
    note for TranscriptionModel "Base class for all\ntranscription models"
    note for DeepSpeech "Mozilla DeepSpeech model"
    note for Silero "Silero speech-to-text model"
```

The transcription models are responsible for:
- Converting audio clips to text
- Providing consistent transcription for alignment
- Supporting different languages

The system includes:
- `DeepSpeech`: Mozilla's speech recognition model
- `Silero`: A lightweight speech-to-text model
- Custom transcription models can be implemented by extending the `TranscriptionModel` class

Sources: [dataset/transcribe.py](), [tests/test_dataset.py:31-37](), [tests/test_dataset.py:93-100]()

## Dataset Analysis and Statistics

The dataset analysis module collects statistics about the created dataset:

```mermaid
flowchart TD
    A["save_dataset_info()"] --> B["get_text()"]
    A --> C["get_clip_lengths()"]
    B --> D["Count words and unique words"]
    C --> E["Calculate duration statistics"]
    D --> F["Generate word statistics"]
    E --> F
    F --> G["Create info.json"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

The `info.json` file includes:
- Total duration of all clips
- Number of clips
- Mean/min/max clip duration
- Total word count
- Number of distinct words
- Mean words per clip

This information is useful for evaluating dataset quality and predicting training performance.

Sources: [dataset/analysis.py:75-108](), [dataset/create_dataset.py:91-92]()

## Extending Existing Datasets

The system supports extending existing datasets with new audio and text:

```mermaid
flowchart TD
    A["extend_existing_dataset()"] --> B["convert_audio()"]
    B --> C["clip_generator() with temp paths"]
    C --> D["Apply suffix to new filenames"]
    D --> E["Copy files to dataset folders"]
    E --> F["Append to metadata.csv"]
    F --> G["Update info.json"]
    
    style A fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Key features:
- Appends new audio clips to an existing dataset
- Adds a suffix to new filenames to avoid conflicts
- Updates the metadata file with new entries
- Recalculates dataset statistics

Sources: [dataset/extend_existing_dataset.py:21-123](), [tests/test_dataset.py:224-269]()

## Dataset Validation

The system provides validation to ensure a dataset has all required components:

```mermaid
flowchart TD
    A["validate_dataset()"] --> B{"metadata.csv or trainlist/vallist exists?"}
    B -->|No| C["Return error message"]
    B -->|Yes| D{"info.json exists?"}
    D -->|No| E["Return error message"]
    D -->|Yes| F{"wavs/ folder exists?"}
    F -->|No| G["Return error message"]
    F -->|Yes| H["Return None (valid)"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

The validation checks:
- Presence of metadata.csv or trainlist.txt/vallist.txt
- Presence of info.json file
- Presence of wavs folder
- Returns None if valid, or an error message if invalid

Sources: [dataset/analysis.py:151-173](), [tests/test_dataset.py:298-323]()

## Web Application Integration

The dataset creation process is integrated into the web application:

```mermaid
sequenceDiagram
    participant User
    participant WebApp as "Flask Web Application"
    participant SocketIO as "SocketIO Server"
    participant BackgroundTask as "Background Task"
    participant DatasetCreation as "Dataset Creation System"
    
    User->>WebApp: Upload audio and text
    WebApp->>SocketIO: Start progress tracking
    WebApp->>BackgroundTask: Start dataset creation
    BackgroundTask->>DatasetCreation: create_dataset()
    
    loop Progress Updates
        DatasetCreation->>SocketIO: Send progress messages
        SocketIO->>User: Update progress bar
    end
    
    DatasetCreation-->>BackgroundTask: Dataset created
    BackgroundTask-->>SocketIO: Send completion message
    SocketIO-->>User: Show completion notification
```

The web application:
- Accepts audio and text uploads from the user
- Starts a background task for dataset creation
- Uses SocketIO to provide real-time progress updates
- Notifies the user when the dataset is ready
- Provides error handling and feedback

The `SocketIOHandler` logging handler routes progress messages to the frontend.

Sources: [application/utils.py:18-43](), [application/utils.py:47-84]()

## Importing External Datasets

The system also supports importing pre-existing datasets:

```mermaid
flowchart TD
    A["import_dataset()"] --> B["Extract zip file"]
    B --> C{"Required files present?"}
    C -->|No| D["Raise error"]
    C -->|Yes| E["Create directories"]
    E --> F{"metadata.csv or trainlist/vallist?"}
    F -->|metadata.csv| G["Save metadata.csv"]
    F -->|trainlist/vallist| H["Save trainlist.txt and vallist.txt"]
    G --> I["Convert WAV files"]
    H --> I
    I --> J["Generate info.json"]
    
    style A fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

The import process:
- Accepts a ZIP file containing a dataset
- Verifies that required files are present
- Converts audio files to the required format
- Generates an info.json file if not present
- Supports both metadata.csv and trainlist.txt/vallist.txt formats

Sources: [application/utils.py:159-271]()

## Summary

The dataset creation system is a critical component of the Voice Cloning App that:
1. Processes raw audio and text into structured datasets
2. Provides tools for analysis and validation
3. Supports multiple transcription models
4. Integrates with the web application
5. Enables extending existing datasets and importing external ones

A high-quality dataset is essential for successful voice model training. The next step after dataset creation is [Model Training](#5), which uses the created dataset to train a voice cloning model.

---

