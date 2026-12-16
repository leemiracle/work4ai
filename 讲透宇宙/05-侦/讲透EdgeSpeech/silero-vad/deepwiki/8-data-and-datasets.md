<!-- source: DeepWiki mcp.deepwiki.com · repo snakers4/silero-vad · page 8 Data and Datasets · fetched 2026-11-25 -->

# Data and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/README.md](datasets/README.md)

</details>



This document covers the training datasets, data formats, and speech corpora used by the Silero-VAD system. It explains the structure of annotated datasets, data access methods, and how the training data relates to model performance.

For information about model training and fine-tuning processes, see [Model Tuning](#5.4). For details on model loading and deployment, see [Model Loading System](#2.2).

## Overview

The Silero-VAD project provides access to a comprehensive dataset collection totaling over 150,000 hours of annotated speech data across 6,000+ languages. These datasets serve as the foundation for training robust voice activity detection models and enable researchers to evaluate VAD performance across diverse linguistic and acoustic conditions.

## Dataset Architecture

The dataset system uses a standardized `.feather` file format for efficient storage and access of speech annotations. Each dataset maintains consistent column structures while accommodating different audio access patterns.

### Dataset Collection Structure

```mermaid
graph TD
    subgraph "Silero-VAD Dataset Collection"
        A["datasets/README.md<br/>Dataset Documentation"]
        B["BibleIs.feather<br/>53,138 hours, 1,596 languages"]
        C["globalrecordings.feather<br/>9,743 hours, 6,171 languages"]
        D["VoxLingua107.feather<br/>6,628 hours, 107 languages"]
        E["common_voice.feather<br/>30,329 hours, 120 languages"]
        F["MLS.feather<br/>50,709 hours, 8 languages"]
    end
    
    subgraph "Data Access Methods"
        G["Direct Audio Links<br/>audio_link column"]
        H["ZIP Archive Links<br/>folder_link + audio_path"]
        I["Dataset Download<br/>External portal access"]
    end
    
    subgraph "Annotation Format"
        J["speech_timings<br/>List of start/end dictionaries"]
        K["language<br/>ISO language codes"]
        L["Temporal Resolution<br/>~30ms, num_samples=512"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> G
    C --> H
    D --> H
    E --> I
    F --> H
    
    B --> J
    C --> J
    D --> J
    E --> J
    F --> J
    
    J --> K
    J --> L
```

**Sources:** [datasets/README.md:1-85]()

### Annotation Data Structure

The standardized annotation format ensures consistency across all datasets in the collection:

```mermaid
graph LR
    subgraph "Feather File Structure"
        A["pandas.read_feather()"]
        B["speech_timings<br/>Column"]
        C["language<br/>Column"]
        D["Audio Access<br/>Columns"]
    end
    
    subgraph "speech_timings Format"
        E["List of Dictionaries"]
        F["{'start': START_SECOND}<br/>Speech segment start"]
        G["{'end': END_SECOND}<br/>Speech segment end"]
    end
    
    subgraph "Audio Access Variants"
        H["audio_link<br/>Direct URL access"]
        I["folder_link + audio_path<br/>Archive-based access"]
        J["audio_path<br/>Local file reference"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    E --> F
    E --> G
    
    D --> H
    D --> I
    D --> J
```

**Sources:** [datasets/README.md:12-16](), [datasets/README.md:6-10]()

## Dataset Specifications

The collection comprises five major speech corpora, each with specific access patterns and licensing terms:

| Dataset | Hours | Languages | Access Method | License |
|---------|-------|-----------|---------------|---------|
| Bible.is | 53,138 | 1,596 | Direct audio links (`audio_link`) | [Unique Terms](https://live.bible.is/terms) |
| globalrecordings.net | 9,743 | 6,171 | ZIP archives (`folder_link` + `audio_path`) | CC BY-NC-SA 4.0 |
| VoxLingua107 | 6,628 | 107 | ZIP archives (`folder_link` + `audio_path`) | CC BY 4.0 |
| Common Voice | 30,329 | 120 | Portal download (`audio_path` only) | CC0 |
| MLS | 50,709 | 8 | ZIP archives (`folder_link` + `audio_path`) | CC BY 4.0 |
| **Total** | **150,547** | **6,171+** | - | - |

**Sources:** [datasets/README.md:20-27]()

### Temporal Resolution Standard

All datasets maintain consistent temporal annotation at approximately 30-millisecond resolution:

- **Sample Window**: 512 samples
- **Temporal Precision**: ~30 milliseconds  
- **Annotation Granularity**: Speech segment start/end times in seconds

**Sources:** [datasets/README.md:18]()

## Data Access Patterns

### Direct Link Access (Bible.is)

```python
import pandas as pd

# Load dataset annotations  
df = pd.read_feather('BibleIs.feather')

# Access audio directly via URL
audio_url = df.iloc[0]['audio_link']
speech_segments = df.iloc[0]['speech_timings']
language_code = df.iloc[0]['language']
```

### Archive-Based Access (VoxLingua107, MLS, globalrecordings.net)

```python  
import pandas as pd

# Load dataset annotations
df = pd.read_feather('VoxLingua107.feather')

# Download ZIP archive first
archive_url = df.iloc[0]['folder_link']  
# Extract and locate specific audio file
audio_file_path = df.iloc[0]['audio_path']
speech_segments = df.iloc[0]['speech_timings']
```

### Portal-Based Access (Common Voice)

```python
import pandas as pd

# Load dataset annotations (requires prior dataset download)
df = pd.read_feather('common_voice.feather')

# Reference to downloaded MP3 file
mp3_filename = df.iloc[0]['audio_path']  # Unique .mp3 filename
speech_segments = df.iloc[0]['speech_timings']
```

**Sources:** [datasets/README.md:31-65]()

## Speech Timing Format

The `speech_timings` column contains structured annotations for each audio file:

```python
# Example speech_timings structure
speech_timings = [
    {'start': 0.512, 'end': 3.840},
    {'start': 4.352, 'end': 8.192},
    {'start': 9.216, 'end': 12.288}
]

# Each dictionary represents one continuous speech segment
# Times are in seconds with ~30ms precision
```

### Integration with VAD Processing

The annotation format directly corresponds to the output format of `get_speech_timestamps`:

```mermaid
graph LR
    subgraph "Dataset Annotations"
        A["speech_timings<br/>Ground Truth"]
        B["{'start': float, 'end': float}<br/>Segment Dictionary"]
    end
    
    subgraph "VAD Processing Output"
        C["get_speech_timestamps()<br/>Function Output"]
        D["List[Dict[str, float]]<br/>Same Format"]
    end
    
    subgraph "Model Training Loop"
        E["Audio Input<br/>Raw Waveform"]
        F["VAD Model<br/>silero_vad.onnx"]
        G["Prediction<br/>Speech Timestamps"]
        H["Loss Calculation<br/>vs Ground Truth"]
    end
    
    A --> B
    C --> D
    
    B -.-> H
    D --> H
    
    E --> F
    F --> G
    G --> C
    G --> H
```

**Sources:** [datasets/README.md:12-13]()

## Dataset Licensing and Usage

### License Summary

- **CC0**: Common Voice (30,329 hours) - Public domain
- **CC BY 4.0**: VoxLingua107 (6,628 hours), MLS (50,709 hours) - Attribution required  
- **CC BY-NC-SA 4.0**: globalrecordings.net (9,743 hours) - Non-commercial, share-alike
- **Unique Terms**: Bible.is (53,138 hours) - Custom licensing

### Collection License

The complete Silero-VAD dataset collection is distributed under **CC BY-NC-SA 4.0** license, requiring attribution and restricting commercial use.

**Sources:** [datasets/README.md:66-68]()

## Citation and Attribution

When using the dataset collection, use the following citation format:

```bibtex
@misc{Silero VAD Dataset,
  author = {Silero Team},
  title = {Silero-VAD Dataset: a large public Internet-scale dataset for voice activity detection for 6000+ languages},
  year = {2024},
  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{https://github.com/snakers4/silero-vad/datasets/README.md}},
  email = {hello@silero.ai}
}
```

**Sources:** [datasets/README.md:70-82]()

## Data Loading Example

Complete example for accessing and processing dataset annotations:

```python
import pandas as pd

def load_dataset_annotations(feather_path):
    """Load VAD dataset annotations from feather file."""
    df = pd.read_feather(feather_path)
    
    processed_data = []
    for idx, row in df.iterrows():
        entry = {
            'speech_segments': row['speech_timings'],
            'language_iso': row['language'],
            'total_speech_duration': sum(
                seg['end'] - seg['start'] 
                for seg in row['speech_timings']
            )
        }
        
        # Add audio access information based on dataset type
        if 'audio_link' in row:
            entry['audio_url'] = row['audio_link']
        elif 'folder_link' in row and 'audio_path' in row:
            entry['archive_url'] = row['folder_link']  
            entry['audio_path'] = row['audio_path']
        elif 'audio_path' in row:
            entry['audio_filename'] = row['audio_path']
            
        processed_data.append(entry)
    
    return processed_data

# Usage example
voxlingua_data = load_dataset_annotations('VoxLingua107.feather')
print(f"Loaded {len(voxlingua_data)} audio files")
print(f"First entry: {voxlingua_data[0]}")
```

**Sources:** [datasets/README.md:6-10](), [datasets/README.md:12-16]()

---

