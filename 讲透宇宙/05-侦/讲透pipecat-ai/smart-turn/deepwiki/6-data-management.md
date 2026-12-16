<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/smart-turn · page 6 Data Management · fetched 2026-11-25 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasets/scripts/raw_to_hf_dataset.py](datasets/scripts/raw_to_hf_dataset.py)
- [docs/data_generation_contribution_guide.md](docs/data_generation_contribution_guide.md)

</details>



This document provides an overview of the complete data management system for Smart Turn v3.1, covering dataset collection, processing, storage, and distribution. It describes the community-driven data contribution workflow, the processing pipeline that converts raw audio files into structured datasets, and the central registry system on HuggingFace Hub.

For detailed information about audio file formats and metadata requirements, see [Dataset Format and Structure](#6.1). For guidelines on contributing new training data, see [Contributing Data](#6.2). For technical documentation of the processing scripts, see [Dataset Processing Scripts](#6.3).

## Data Lifecycle Overview

The Smart Turn data management system implements a community-driven collection and processing pipeline that transforms raw audio contributions into versioned, validated datasets used for model training.

```mermaid
flowchart TD
    subgraph "Data Collection"
        TT["Turn Training Games<br/>turn-training.pipecat.ai"]
        Org["Organizational Contributors<br/>Liva AI, Midcentury, MundoAI"]
        Manual["Manual Submissions<br/>GitHub Issues"]
    end
    
    subgraph "Raw Data Storage"
        Raw["Raw Audio Files<br/>{language}/{label}/{uuid}.flac"]
    end
    
    subgraph "Processing"
        Script["raw_to_hf_dataset.py"]
        Validate["Validation<br/>- UUID format<br/>- Directory structure<br/>- Audio format"]
        Metadata["metadata.jsonl<br/>Generation"]
    end
    
    subgraph "Quality Control"
        Review["Manual Classification<br/>smart-turn-dataset.pipecat.ai"]
        Invalid["Invalid Sample<br/>Removal"]
    end
    
    subgraph "HuggingFace Registry"
        Train["smart-turn-data-v3.1-train"]
        Test["smart-turn-data-v3.1-test"]
    end
    
    subgraph "Training Pipeline"
        TrainPy["train.py"]
        Modal["train_modal.py"]
    end
    
    TT --> Raw
    Org --> Raw
    Manual --> Raw
    Raw --> Script
    Script --> Validate
    Validate --> Metadata
    Metadata --> Review
    Review --> Invalid
    Review --> Train
    Review --> Test
    Train --> TrainPy
    Train --> Modal
    Test --> TrainPy
    Test --> Modal
    
```

**Data Lifecycle: From Contribution to Training**

Sources: [README.md:153-170](), [docs/data_generation_contribution_guide.md]()

## Data Sources

Smart Turn v3.1 training data originates from multiple community-driven sources, ensuring linguistic and acoustic diversity across 23 languages.

| Source | Type | Description | Access Method |
|--------|------|-------------|---------------|
| Turn Training Games | Interactive Web App | Contributors play games that generate labeled audio samples | https://turn-training.pipecat.ai/ |
| Organizational Datasets | Bulk Contribution | Companies contribute professionally recorded datasets | Direct submission via GitHub |
| Manual Submissions | Individual Files | Contributors submit FLAC files following the format specification | GitHub Issues or shared storage |
| Manual Classification | Quality Control | Community members review and validate existing samples | https://smart-turn-dataset.pipecat.ai/ |

**Key Characteristics:**

- **Language Coverage**: All sources support the 23 languages listed in the model specification
- **License**: All contributions must grant rights for public redistribution under BSD 2-clause
- **Format Consistency**: All sources must produce FLAC audio following the requirements in [Dataset Format and Structure](#6.1)
- **Label Requirements**: Each sample must be classified as "complete" or "incomplete" with filler annotations

Sources: [README.md:169-193](), [docs/data_generation_contribution_guide.md:1-32]()

## Dataset Versions and Registry

HuggingFace Hub serves as the central registry for all Smart Turn datasets, providing versioned, immutable snapshots of training and test data.

```mermaid
graph TB
    subgraph "HuggingFace Organization"
        Org["pipecat-ai"]
    end
    
    subgraph "Dataset Repositories"
        TrainV3["smart-turn-data-v3.1-train<br/>Training Dataset"]
        TestV3["smart-turn-data-v3.1-test<br/>Test Dataset"]
    end
    
    subgraph "Dataset Structure"
        AudioFolder["audio/<br/>FLAC files"]
        MetadataFile["metadata.jsonl<br/>Labels & Metadata"]
    end
    
    subgraph "Access Patterns"
        Download["datasets.load_dataset<br/>Python API"]
        LocalCache["/data/datasets/<br/>Local Cache"]
    end
    
    Org --> TrainV3
    Org --> TestV3
    TrainV3 --> AudioFolder
    TrainV3 --> MetadataFile
    TestV3 --> AudioFolder
    TestV3 --> MetadataFile
    TrainV3 --> Download
    TestV3 --> Download
    Download --> LocalCache
```

**Dataset Registry Structure**

**Current Datasets:**

- **`pipecat-ai/smart-turn-data-v3.1-train`**: Primary training dataset containing the majority of labeled samples
- **`pipecat-ai/smart-turn-data-v3.1-test`**: Held-out test dataset for model evaluation

Both datasets are publicly accessible and follow the audiofolder format compatible with HuggingFace's `datasets` library.

**Version Naming Convention:**

Datasets follow the pattern `smart-turn-data-v{major}.{minor}-{split}` where:
- `v3.1` indicates the model version the dataset was prepared for
- `train` or `test` indicates the dataset split

Sources: [README.md:144-158](), [train.py]()

## Data Format Requirements

All audio files in the Smart Turn dataset must adhere to strict format requirements to ensure consistency during training and inference.

### Audio Specifications

| Property | Requirement | Notes |
|----------|-------------|-------|
| **Format** | FLAC (preferred) | Lossy formats (MP3, Opus) should be avoided |
| **Channels** | Mono | Single channel audio only |
| **Bit Depth** | 16 bits | Standard for training |
| **Sample Rate** | 16 kHz or higher | Model operates at 16 kHz; higher rates are acceptable |
| **Duration** | ≤ 16 seconds | Maximum length per sample |
| **Content** | Single turn, single speaker | No overlapping speech or multiple speakers |

### File Naming and Organization

Raw audio files must be organized in a hierarchical directory structure that encodes metadata:

```
{input_dir}/
├── {language}/
│   ├── complete-midfiller/
│   │   ├── {uuid}.flac
│   │   └── {uuid}.flac
│   ├── incomplete-endfiller/
│   │   ├── {uuid}.flac
│   │   └── {uuid}.flac
│   ├── complete-nofiller/
│   └── incomplete-midfiller-endfiller/
└── {language}/
    └── ...
```

- **Language Directory**: ISO 639 language code (e.g., `eng`, `spa`, `jpn`)
- **Label Directory**: Format `{complete|incomplete}-{filler_type}`
  - Filler types: `nofiller`, `midfiller`, `endfiller`, `midfiller-endfiller`
- **Filename**: Valid UUID v4 format (e.g., `b3799254-8d6c-11f0-a90e-e7e92780240b.flac`)

For complete specifications, see [Dataset Format and Structure](#6.1).

Sources: [docs/data_generation_contribution_guide.md:5-23](), [datasets/scripts/raw_to_hf_dataset.py:5-31]()

## Processing Pipeline

The processing pipeline transforms raw audio files from various contributors into standardized HuggingFace datasets ready for training.

```mermaid
flowchart LR
    subgraph "Input"
        RawDir["Raw Directory<br/>{lang}/{label}/{uuid}.flac"]
    end
    
    subgraph "raw_to_hf_dataset.py"
        Parse["parse_directory_suffix<br/>Extract labels"]
        ValidateUUID["is_valid_uuid<br/>Validate filenames"]
        Copy["Copy & Rename<br/>{lang}_{label}_{uuid}.flac"]
        GenMeta["Generate metadata.jsonl<br/>language, endpoint_bool<br/>midfiller, endfiller, id"]
    end
    
    subgraph "Temporary Structure"
        TmpAudio["tmp/{base_name}/audio/<br/>Renamed FLAC files"]
        TmpMeta["tmp/{base_name}/<br/>metadata.jsonl"]
    end
    
    subgraph "HuggingFace Processing"
        LoadDS["load_dataset<br/>audiofolder"]
        SaveDS["save_to_disk<br/>Arrow format"]
    end
    
    subgraph "Output"
        FinalDS["datasets/{base_name}/<br/>HuggingFace Dataset"]
    end
    
    RawDir --> Parse
    Parse --> ValidateUUID
    ValidateUUID --> Copy
    Copy --> TmpAudio
    Parse --> GenMeta
    GenMeta --> TmpMeta
    TmpAudio --> LoadDS
    TmpMeta --> LoadDS
    LoadDS --> SaveDS
    SaveDS --> FinalDS
```

**Processing Pipeline: Raw Audio to HuggingFace Dataset**

### Pipeline Stages

**1. Directory Parsing**

The script [datasets/scripts/raw_to_hf_dataset.py:43-76]() parses directory names to extract labels:
- `parse_directory_suffix()` validates directory names follow `{complete|incomplete}-{filler_type}` format
- Extracts three boolean flags: `endpoint_bool`, `midfiller`, `endfiller`
- Raises `ValueError` for invalid directory structures

**2. File Validation**

Each audio file undergoes validation [datasets/scripts/raw_to_hf_dataset.py:79-86]():
- `is_valid_uuid()` ensures filenames are valid UUID v4 format
- Rejects files with non-UUID names to maintain consistency
- Prevents accidental inclusion of metadata or documentation files

**3. File Copying and Renaming**

Audio files are copied and renamed [datasets/scripts/raw_to_hf_dataset.py:103-113]():
- New filename format: `{language}_{directory_name}_{uuid}.flac`
- Example: `eng_incomplete-endfiller_b3799254-8d6c-11f0-a90e-e7e92780240b.flac`
- Preserves original UUID for traceability

**4. Metadata Generation**

For each audio file, a metadata entry is created [datasets/scripts/raw_to_hf_dataset.py:115-124]():

```json
{
  "file_name": "audio/{language}_{label}_{uuid}.flac",
  "id": "{uuid}",
  "language": "{language}",
  "endpoint_bool": true,
  "midfiller": false,
  "endfiller": true
}
```

**5. Dataset Creation**

The script uses HuggingFace's `audiofolder` loader [datasets/scripts/raw_to_hf_dataset.py:192-198]():
- Reads `metadata.jsonl` and `audio/` directory
- Creates a Dataset object with automatic audio loading
- Saves to disk in Arrow format for efficient access

### Usage

```bash
python datasets/scripts/raw_to_hf_dataset.py <base_name> <input_dir> <output_dir> <tmp_dir>
```

**Arguments:**
- `base_name`: Name for the output dataset
- `input_dir`: Directory containing raw audio files in the expected structure
- `output_dir`: Final destination for the processed dataset
- `tmp_dir`: Temporary directory for intermediate files (deleted after processing)

For detailed script documentation, see [Dataset Processing Scripts](#6.3).

Sources: [datasets/scripts/raw_to_hf_dataset.py:1-205]()

## Quality Control and Validation

Smart Turn implements multiple validation layers to ensure dataset quality and consistency.

### Automated Validation

Performed during the processing pipeline:

| Validation | Location | Failure Mode |
|------------|----------|--------------|
| UUID Format | [datasets/scripts/raw_to_hf_dataset.py:79-86]() | Script exits with `ValueError` |
| Directory Structure | [datasets/scripts/raw_to_hf_dataset.py:43-76]() | Script exits with `ValueError` |
| File Extension | [datasets/scripts/raw_to_hf_dataset.py:103]() | Only `.flac` files processed |

### Manual Classification

The project provides a web interface for human review of training samples:

- **URL**: https://smart-turn-dataset.pipecat.ai/
- **Purpose**: Manual classification and invalid sample removal
- **Process**: Reviewers listen to samples and verify correct labeling
- **Outcome**: Invalid samples are removed before dataset publication

This manual review step is critical for identifying:
- Mislabeled samples (complete labeled as incomplete or vice versa)
- Audio quality issues (excessive noise, clipping, artifacts)
- Content violations (PII, background speech, incorrect language)
- Prosody mismatches (grammatically complete but prosody suggests continuation)

Sources: [README.md:162-167](), [docs/data_generation_contribution_guide.md:46-82]()

## Dataset Distribution Workflow

```mermaid
flowchart TD
    subgraph "Local Processing"
        Script["raw_to_hf_dataset.py<br/>Create Dataset"]
        Review["Manual Review<br/>Quality Control"]
    end
    
    subgraph "HuggingFace Hub Upload"
        UploadScript["upload-to-hub.py<br/>(referenced in docs)"]
        HFAuth["HuggingFace Authentication"]
    end
    
    subgraph "HuggingFace Registry"
        Repo["pipecat-ai/smart-turn-data-v3.1-*"]
    end
    
    subgraph "Downstream Consumers"
        TrainLocal["Local Training<br/>train.py"]
        TrainModal["Cloud Training<br/>train_modal.py"]
        Research["Research & Experimentation"]
    end
    
    Script --> Review
    Review --> UploadScript
    UploadScript --> HFAuth
    HFAuth --> Repo
    Repo --> TrainLocal
    Repo --> TrainModal
    Repo --> Research
```

**Dataset Distribution: From Processing to Consumption**

Once datasets are processed and validated, they are uploaded to HuggingFace Hub where they become publicly accessible. Training scripts automatically download these datasets on first use and cache them locally for subsequent runs.

Sources: [README.md:144-158](), [train.py]()

## Storage Requirements and Caching

### Local Storage

When using datasets locally or in training scripts:

- **Cache Location**: Determined by HuggingFace `datasets` library (typically `~/.cache/huggingface/datasets/`)
- **Size Considerations**: Full v3.1 train+test datasets require several GB of disk space
- **Automatic Management**: The `datasets` library handles caching and versioning

### Modal Cloud Storage

For cloud training on Modal [train_modal.py]():

- **Volume Name**: `endpointing`
- **Mount Point**: `/data`
- **Persistent Caching**: Datasets persist across training runs to avoid repeated downloads
- **Cache Path**: `/data/datasets/` for HuggingFace cache

This persistent volume strategy significantly reduces training startup time by eliminating redundant dataset downloads.

Sources: [train_modal.py]()

## Data Balance and Distribution

Smart Turn datasets maintain specific balance requirements to prevent model bias:

### Label Distribution

- **Complete vs Incomplete**: 50:50 split enforced during collection
- **Rationale**: Prevents model from learning dataset statistics rather than audio features
- **Validation**: Should be verified during quality control review

### Language Distribution

The v3.1 datasets include samples across 23 languages, though distribution may not be uniform. Training scripts support weighted sampling to balance language representation during training.

### Filler Types

Samples are distributed across multiple filler categories:
- `nofiller`: Samples with no filler words
- `midfiller`: Samples with fillers in the middle but not at the end
- `endfiller`: Samples with fillers at the end
- `midfiller-endfiller`: Samples with fillers in both positions

This categorization enables fine-grained analysis of model performance on different speech patterns.

Sources: [docs/data_generation_contribution_guide.md:46-53](), [datasets/scripts/raw_to_hf_dataset.py:43-76]()

## Integration with Training Pipeline

The data management system integrates seamlessly with the training infrastructure described in [Training Pipeline](#3):

1. **Dataset Loading**: [train.py]() uses `datasets.load_dataset()` to load datasets from HuggingFace Hub
2. **Preprocessing**: Audio is automatically loaded and resampled to 16 kHz during training
3. **Batching**: Datasets support efficient batching through the HuggingFace `DataLoader` interface
4. **Splits**: Separate train and test datasets enable proper evaluation without data leakage

The versioned dataset approach (v3.1-train, v3.1-test) ensures reproducibility across training runs and enables comparison of different model architectures on identical data.

Sources: [README.md:140-151]()

---

