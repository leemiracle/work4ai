<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 4 Data Processing and Datasets · fetched 2026-11-24 -->

# Data Processing and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/baseline.py](chirp/configs/baseline.py)
- [chirp/data/bird_taxonomy/bird_taxonomy.py](chirp/data/bird_taxonomy/bird_taxonomy.py)
- [chirp/data/bird_taxonomy/metadata/ssw_stats.json](chirp/data/bird_taxonomy/metadata/ssw_stats.json)
- [chirp/data/bird_taxonomy/premade_queries.py](chirp/data/bird_taxonomy/premade_queries.py)
- [chirp/data/filter_scrub_utils.py](chirp/data/filter_scrub_utils.py)
- [chirp/data/sampling_utils.py](chirp/data/sampling_utils.py)
- [chirp/data/soundevents/soundevents.py](chirp/data/soundevents/soundevents.py)
- [chirp/data/soundscapes/soundscapes_lib.py](chirp/data/soundscapes/soundscapes_lib.py)
- [chirp/path_utils.py](chirp/path_utils.py)

</details>



This document covers how raw audio data is processed, organized, and made available for training and inference in the Perch bioacoustics framework. The data processing system transforms diverse audio sources into standardized TensorFlow datasets with consistent features, labels, and metadata.

For information about the core audio processing algorithms and frontend models, see [Audio Processing Fundamentals](#3). For training-specific data pipelines and augmentation, see [Data Pipelines](#4.1).

## Overview

The Perch data processing system handles multiple types of bioacoustic datasets:

- **Bird Taxonomy Datasets**: Curated bird recordings from Xeno-Canto with taxonomic labels
- **Soundscape Datasets**: Long-form environmental recordings with temporal annotations  
- **Sound Events Datasets**: General audio event data from sources like FSD50K
- **Custom Datasets**: User-provided audio with flexible annotation formats

The system provides a unified interface through TensorFlow Datasets (TFDS) builders, with configurable processing pipelines that support various audio localization strategies, filtering operations, and metadata handling.

## Data Processing Architecture

### Core Data Flow

The following diagram shows how raw audio sources are transformed into structured datasets:

**Dataset Processing Pipeline**
```mermaid
graph TB
    subgraph "Raw Audio Sources"
        A1[Xeno-Canto Audio Files]
        A2[Soundscape Recordings]
        A3[FSD50K Audio Events]
        A4[Custom Audio Files]
    end
    
    subgraph "Metadata Processing"
        B1[taxonomy_info.json]
        B2[Annotation CSVs]
        B3[Class Lists]
        B4[filter_scrub_utils.QuerySequence]
    end
    
    subgraph "Dataset Builders"
        C1[BirdTaxonomy]
        C2[SoundscapesDataset]
        C3[Soundevents]
        C4[CustomDataset]
    end
    
    subgraph "Audio Processing"
        D1[librosa.load]
        D2[audio_utils.slice_peaked_audio]
        D3[audio_utils.pad_to_length_if_shorter]
        D4[Resampling & Clipping]
    end
    
    subgraph "TensorFlow Datasets"
        E1[TFRecord Files]
        E2[tfds_features.Int16AsFloatTensor]
        E3[ClassLabel Features]
        E4[Metadata Features]
    end
    
    A1 --> C1
    A2 --> C2
    A3 --> C3
    A4 --> C4
    
    B1 --> C1
    B2 --> C2
    B3 --> C1
    B4 --> C1
    
    C1 --> D1
    C2 --> D1
    C3 --> D1
    C4 --> D1
    
    D1 --> D2
    D1 --> D3
    D1 --> D4
    
    D2 --> E1
    D3 --> E1
    D4 --> E1
    
    E1 --> E2
    E1 --> E3
    E1 --> E4
```

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:83-541](), [chirp/data/soundscapes/soundscapes_lib.py:88-443](), [chirp/data/soundevents/soundevents.py:97-338]()

### Dataset Builder Architecture

The system uses a modular architecture with TFDS builders for each dataset type:

**TFDS Builder Architecture**
```mermaid
graph TB
    subgraph "Base TFDS Infrastructure"
        A1[tfds.core.GeneratorBasedBuilder]
        A2[tfds.core.BuilderConfig]
        A3[tfds.core.DatasetInfo]
    end
    
    subgraph "Perch Dataset Builders"
        B1[BirdTaxonomy]
        B2[SoundscapesDataset]
        B3[Soundevents]
        B4[BirdTaxonomyConfig]
        B5[SoundeventsConfig]
    end
    
    subgraph "Processing Components"
        C1[_generate_examples]
        C2[_process_example]
        C3[_split_generators]
        C4[localization_fn]
        C5[data_processing_query]
    end
    
    subgraph "Feature Definitions"
        D1[tfds_features.Int16AsFloatTensor]
        D2[tfds.features.ClassLabel]
        D3[tfds.features.Sequence]
        D4[tfds.features.Text]
        D5[tfds.features.Scalar]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B4
    A2 --> B5
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C1 --> C5
    
    B1 --> D1
    B1 --> D2
    B1 --> D3
    B1 --> D4
    B1 --> D5
```

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:62-82](), [chirp/data/soundevents/soundevents.py:84-96](), [chirp/data/tfds_features.py]()

## Dataset Configuration System

### Configuration Classes

Each dataset type uses a configuration class that extends `tfds.core.BuilderConfig`:

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `BirdTaxonomyConfig` | Bird taxonomy dataset variants | `sample_rate_hz`, `localization_fn`, `data_processing_query` |
| `SoundeventsConfig` | Sound events dataset variants | `sample_rate_hz`, `localization_fn`, `class_list_name` |
| Custom configs | User-defined dataset configurations | Depends on dataset type |

### Built-in Dataset Variants

The `BirdTaxonomy` builder includes several pre-configured variants:

| Variant Name | Localization | Description |
|--------------|--------------|-------------|
| `slice_peaked` | `slice_peaked_audio` | 6-second audio segments with peak detection |
| `full_length` | None | Complete audio recordings |
| `upstream_slice_peaked` | `slice_peaked_audio` | Upstream data split with peak detection |
| `downstream_slice_peaked` | `slice_peaked_audio` | Downstream data split with peak detection |
| `seabird_slice_peaked` | `slice_peaked_audio` | Seabird-specific dataset |

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:134-269]()

## Data Filtering and Scrubbing System

### Query-Based Processing

The system uses a sophisticated query-based approach for data filtering and scrubbing:

**Query Processing Architecture**
```mermaid
graph TB
    subgraph "Query Types"
        A1[Query]
        A2[QuerySequence]
        A3[QueryParallel]
        A4[QueryComplement]
    end
    
    subgraph "Operations"
        B1[MaskOp.IN]
        B2[MaskOp.CONTAINS_ANY]
        B3[MaskOp.CONTAINS_NO]
        B4[TransformOp.FILTER]
        B5[TransformOp.SCRUB]
        B6[TransformOp.SAMPLE]
    end
    
    subgraph "Processing Functions"
        C1[apply_query]
        C2[apply_sequence]
        C3[apply_parallel]
        C4[apply_complement]
    end
    
    subgraph "Data Transformations"
        D1[filter_df]
        D2[scrub]
        D3[sample_recordings]
        D4[is_in]
        D5[contains_any]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A1 --> B4
    A1 --> B5
    A1 --> B6
    
    A2 --> C2
    A3 --> C3
    A4 --> C4
    A1 --> C1
    
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D4
    C1 --> D5
```

Sources: [chirp/data/filter_scrub_utils.py:65-636]()

### Premade Query Configurations

The system includes several predefined query configurations for common data splits:

| Query Function | Purpose | Key Operations |
|----------------|---------|----------------|
| `get_upstream_data_query()` | Generate upstream training data | Filter out downstream species, sample AR species |
| `get_downstream_data_query()` | Generate downstream evaluation data | Complement of upstream, scrub irrelevant labels |
| `get_class_representatives_data_query()` | Generate class representative data | Combine multiple class lists, parallel processing |

Sources: [chirp/data/bird_taxonomy/premade_queries.py:34-264]()

## Dataset Types and Features

### Bird Taxonomy Datasets

The bird taxonomy datasets are built from Xeno-Canto recordings with the following feature schema:

```python
features = {
    'audio': Int16AsFloatTensor(shape=[audio_length], sample_rate=32000),
    'recording_id': Scalar(dtype=tf.uint64),
    'segment_id': Scalar(dtype=tf.int64),
    'segment_start': Scalar(dtype=tf.uint64),
    'segment_end': Scalar(dtype=tf.uint64),
    'label': Sequence(ClassLabel(names=class_names)),
    'bg_labels': Sequence(ClassLabel(names=class_names)),
    'filename': Text(),
    'quality_score': Text(),
    'license': Text(),
    # ... additional metadata fields
}
```

### Processing Pipeline

The bird taxonomy processing pipeline performs these steps:

1. **Metadata Loading**: Load `taxonomy_info.json` with species information and Xeno-Canto IDs
2. **Query Application**: Apply filtering and scrubbing queries to select relevant recordings
3. **Audio Processing**: Download and process audio files using librosa
4. **Localization**: Apply audio localization functions like `slice_peaked_audio`
5. **Feature Generation**: Create TensorFlow features with audio, labels, and metadata

Sources: [chirp/data/bird_taxonomy/bird_taxonomy.py:274-541]()

### Soundscape Datasets

Soundscape datasets handle long-form environmental recordings with temporal annotations:

**Soundscape Processing Flow**
```mermaid
graph TB
    subgraph "Input Data"
        A1[Audio Files]
        A2[Annotation CSVs]
        A3[Metadata Files]
    end
    
    subgraph "Segment Processing"
        B1[create_segments_df]
        B2[combine_annotations_with_metadata]
        B3[add_annotated_urls]
    end
    
    subgraph "Localization"
        C1[LocalizationFn]
        C2[get_labeled_intervals]
        C3[get_full_length_annotations]
    end
    
    subgraph "Output Features"
        D1[Audio Segments]
        D2[Temporal Labels]
        D3[Metadata]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B2
    
    B1 --> B2
    B2 --> B3
    
    B3 --> C1
    C1 --> C2
    C1 --> C3
    
    C2 --> D1
    C2 --> D2
    C3 --> D3
```

Sources: [chirp/data/soundscapes/soundscapes_lib.py:88-443]()

### Sound Events Datasets

Sound events datasets like FSD50K provide general audio event classification data:

- **Source**: FSD50K dataset with 200 AudioSet ontology classes
- **Processing**: Similar to bird taxonomy but with different class lists
- **Features**: Audio segments with multi-label classification targets

Sources: [chirp/data/soundevents/soundevents.py:97-338]()

## Data Sampling and Constraints

### Constrained Sampling

The system supports sophisticated sampling strategies for balanced datasets:

```python
def sample_recordings_under_constraints(
    df: pd.DataFrame,
    target_fg: Dict[str, int],  # Foreground targets per species
    target_bg: Dict[str, int],  # Background targets per species
    prng_seed: int
) -> pd.DataFrame
```

The sampling system uses depth-first search to find recording combinations that satisfy both foreground and background label constraints simultaneously.

Sources: [chirp/data/sampling_utils.py:85-198]()

### Statistics-Guided Sampling

For artificially rare species, the system uses pre-computed statistics to guide sampling decisions:

- **SSW Stats**: Statistics for artificially rare species after filtering
- **Constraint Satisfaction**: DFS algorithm to find valid recording combinations
- **Reproducibility**: Consistent PRNG seeding for deterministic results

Sources: [chirp/data/bird_taxonomy/metadata/ssw_stats.json:1-320](), [chirp/data/sampling_utils.py:85-198]()

## Integration with Training Pipelines

### Configuration Integration

Dataset configurations integrate with training pipelines through the configuration system:

```python
# Example from baseline.py
config.train_dataset_config = presets.get_supervised_train_pipeline(
    config,
    mixin_prob=0.75,
    train_dataset_dir='bird_taxonomy/slice_peaked:1.4.0',
)
```

### Data Loading

The processed datasets are loaded using TensorFlow's dataset API with support for:

- **Batch Processing**: Efficient batching for training
- **Shuffling**: Random sample ordering
- **Prefetching**: Overlapped data loading and computation
- **Caching**: In-memory caching for frequently accessed data

Sources: [chirp/configs/baseline.py:28-35]()

This data processing system provides a robust foundation for handling diverse bioacoustic datasets while maintaining consistency and flexibility for different research applications.

---

