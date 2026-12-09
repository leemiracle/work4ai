<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 4 Dataset System · fetched 2026-11-28 -->

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/hub/mcp/__init__.py](modelscope/hub/mcp/__init__.py)
- [modelscope/hub/mcp/api.py](modelscope/hub/mcp/api.py)
- [modelscope/msdatasets/__init__.py](modelscope/msdatasets/__init__.py)
- [modelscope/msdatasets/context/dataset_context_config.py](modelscope/msdatasets/context/dataset_context_config.py)
- [modelscope/msdatasets/data_files/data_files_manager.py](modelscope/msdatasets/data_files/data_files_manager.py)
- [modelscope/msdatasets/data_loader/data_loader.py](modelscope/msdatasets/data_loader/data_loader.py)
- [modelscope/msdatasets/data_loader/data_loader_manager.py](modelscope/msdatasets/data_loader/data_loader_manager.py)
- [modelscope/msdatasets/dataset_cls/__init__.py](modelscope/msdatasets/dataset_cls/__init__.py)
- [modelscope/msdatasets/dataset_cls/dataset.py](modelscope/msdatasets/dataset_cls/dataset.py)
- [modelscope/msdatasets/download/dataset_builder.py](modelscope/msdatasets/download/dataset_builder.py)
- [modelscope/msdatasets/download/download_config.py](modelscope/msdatasets/download/download_config.py)
- [modelscope/msdatasets/download/download_manager.py](modelscope/msdatasets/download/download_manager.py)
- [modelscope/msdatasets/meta/data_meta_manager.py](modelscope/msdatasets/meta/data_meta_manager.py)
- [modelscope/msdatasets/ms_dataset.py](modelscope/msdatasets/ms_dataset.py)
- [modelscope/msdatasets/utils/dataset_utils.py](modelscope/msdatasets/utils/dataset_utils.py)
- [modelscope/msdatasets/utils/hf_datasets_util.py](modelscope/msdatasets/utils/hf_datasets_util.py)
- [modelscope/msdatasets/utils/hf_file_utils.py](modelscope/msdatasets/utils/hf_file_utils.py)
- [modelscope/msdatasets/utils/maxcompute_utils.py](modelscope/msdatasets/utils/maxcompute_utils.py)
- [modelscope/msdatasets/utils/oss_utils.py](modelscope/msdatasets/utils/oss_utils.py)
- [modelscope/msdatasets/utils/upload_utils.py](modelscope/msdatasets/utils/upload_utils.py)
- [requirements/datasets.txt](requirements/datasets.txt)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/hub.txt](requirements/hub.txt)
- [tests/hub/test_ai_site.py](tests/hub/test_ai_site.py)
- [tests/msdatasets/test_general_datasets.py](tests/msdatasets/test_general_datasets.py)
- [tests/msdatasets/test_load_meta_jsonl.py](tests/msdatasets/test_load_meta_jsonl.py)
- [tests/msdatasets/test_ms_dataset.py](tests/msdatasets/test_ms_dataset.py)
- [tests/msdatasets/test_virgo_dataset.py](tests/msdatasets/test_virgo_dataset.py)

</details>



The Dataset System provides unified data access and management capabilities across multiple data sources, formats, and modalities in ModelScope. This system abstracts away the complexities of loading datasets from various hubs (ModelScope Hub, HuggingFace Hub), local storage, and streaming sources through a single `MsDataset` interface. It handles caching, download management, format conversion, and preprocessing pipelines to support both training and inference workflows.

For model loading and management, see [Models and Backbones](#2.3). For data preprocessing components, see [Preprocessors and Templates](#2.4). For training system integration, see [Training System](#5).

## Core Architecture

```mermaid
graph TB
    subgraph "User Interface"
        MsDataset["MsDataset"]
        LoadMethod["MsDataset.load()"]
    end
    
    subgraph "Data Source Layer"
        MSHub["ModelScope Hub"]
        HFHub["HuggingFace Hub"] 
        LocalFS["Local Files"]
        Streaming["Streaming Sources"]
    end
    
    subgraph "Data Loader Management"
        LoaderManager["DataLoaderManager"]
        LocalLoader["LocalDataLoaderManager"]
        RemoteLoader["RemoteDataLoaderManager"]
    end
    
    subgraph "Dataset Context & Config"
        ContextConfig["DatasetContextConfig"]
        MetaConfig["DataMetaConfig"]
        DownloadConfig["DataDownloadConfig"]
    end
    
    subgraph "Data Processing Pipeline"
        MetaManager["DataMetaManager"]
        FilesManager["DataFilesManager"]
        DownloadManager["DataDownloadManager"]
        StreamingManager["DataStreamingDownloadManager"]
    end
    
    subgraph "Dataset Builders"
        CsvBuilder["CsvDatasetBuilder"]
        IterableBuilder["IterableDatasetBuilder"]
        TaskBuilder["TaskSpecificDatasetBuilder"]
    end
    
    subgraph "Dataset Types"
        HFDataset["HuggingFace Dataset"]
        ExternalDataset["ExternalDataset"]
        NativeIterable["NativeIterableDataset"]
    end
    
    MsDataset --> LoadMethod
    LoadMethod --> ContextConfig
    ContextConfig --> LoaderManager
    
    LoaderManager --> LocalLoader
    LoaderManager --> RemoteLoader
    
    LocalLoader --> LocalFS
    RemoteLoader --> MSHub
    RemoteLoader --> HFHub
    
    RemoteLoader --> MetaManager
    MetaManager --> FilesManager
    FilesManager --> DownloadManager
    FilesManager --> StreamingManager
    
    FilesManager --> CsvBuilder
    FilesManager --> IterableBuilder
    FilesManager --> TaskBuilder
    
    CsvBuilder --> HFDataset
    IterableBuilder --> NativeIterable
    TaskBuilder --> ExternalDataset
    
    DownloadManager --> MSHub
    StreamingManager --> Streaming
```

**Sources:** [modelscope/msdatasets/ms_dataset.py:51-368](), [modelscope/msdatasets/data_loader/data_loader_manager.py:32-153](), [modelscope/msdatasets/context/dataset_context_config.py:11-105]()

## MsDataset Interface

The `MsDataset` class serves as the primary interface for dataset operations, providing a unified API for loading datasets from multiple sources.

```mermaid
graph LR
    subgraph "MsDataset Core Methods"
        Load["load()"]
        ToTorch["to_torch_dataset()"]
        ToTF["to_tf_dataset()"]
        ToHF["to_hf_dataset()"]
        ToCustom["to_custom_dataset()"]
    end
    
    subgraph "Dataset Sources"
        MSHubSource["hub=Hubs.modelscope"]
        HFHubSource["hub=Hubs.huggingface"] 
        LocalSource["Local files/directories"]
        ListSource["Python list"]
    end
    
    subgraph "Output Formats"
        TorchDataset["torch.utils.data.Dataset"]
        TFDataset["tf.data.Dataset"]
        HFDataset["datasets.Dataset"]
        CustomDataset["Custom Dataset Classes"]
    end
    
    Load --> MSHubSource
    Load --> HFHubSource
    Load --> LocalSource
    Load --> ListSource
    
    ToTorch --> TorchDataset
    ToTF --> TFDataset
    ToHF --> HFDataset
    ToCustom --> CustomDataset
```

The `MsDataset.load()` method supports extensive configuration options:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset_name` | `str` or `list` | Dataset identifier or list of data |
| `namespace` | `str` | Dataset namespace (for ModelScope Hub) |
| `hub` | `Hubs` | Source hub (modelscope, huggingface) |
| `subset_name` | `str` | Dataset subset identifier |
| `split` | `str` | Data split (train, test, validation) |
| `use_streaming` | `bool` | Enable streaming mode for large datasets |
| `cache_dir` | `str` | Local cache directory |
| `trust_remote_code` | `bool` | Allow execution of remote code |

**Sources:** [modelscope/msdatasets/ms_dataset.py:152-368](), [modelscope/msdatasets/ms_dataset.py:541-656]()

## Data Sources and Hub Integration

The system supports multiple data sources through a unified loading mechanism:

```mermaid
graph TB
    subgraph "Hub Integration Flow"
        HubDecision{"Hub Type?"}
        MSHubFlow["ModelScope Hub Flow"]
        HFHubFlow["HuggingFace Hub Flow"]
        LocalFlow["Local File Flow"]
    end
    
    subgraph "ModelScope Hub Processing"
        MSApi["HubApi"]
        DatasetInfo["get_dataset_id_and_type()"]
        GeneralDataset["DatasetFormations.general"]
        CustomDataset["Custom Dataset Types"]
    end
    
    subgraph "HuggingFace Integration"
        HFPatch["HF Integration Patches"]
        HFDatasetLoad["datasets.load_dataset()"]
        HFCompatible["HF Compatible Format"]
    end
    
    subgraph "Local Processing"
        PackagedModules["_PACKAGED_DATASETS_MODULES"]
        LocalLoader["LocalDataLoaderManager"]
        HFLocalLoader["HF_DATA_LOADER"]
    end
    
    HubDecision -->|modelscope| MSHubFlow
    HubDecision -->|huggingface| HFHubFlow  
    HubDecision -->|local| LocalFlow
    
    MSHubFlow --> MSApi
    MSApi --> DatasetInfo
    DatasetInfo --> GeneralDataset
    DatasetInfo --> CustomDataset
    
    HFHubFlow --> HFPatch
    HFPatch --> HFDatasetLoad
    HFDatasetLoad --> HFCompatible
    
    LocalFlow --> PackagedModules
    PackagedModules --> LocalLoader
    LocalLoader --> HFLocalLoader
```

The ModelScope Hub integration uses specialized utilities for handling different dataset formations:

**Sources:** [modelscope/msdatasets/ms_dataset.py:292-341](), [modelscope/msdatasets/utils/hf_datasets_util.py:113-201](), [modelscope/msdatasets/data_loader/data_loader_manager.py:95-153]()

## Dataset Loading Pipeline

The dataset loading process follows a structured pipeline with context management and caching:

```mermaid
graph TD
    subgraph "Loading Pipeline"
        ContextInit["DatasetContextConfig"]
        LoaderSelection["DataLoaderManager Selection"]
        MetaFetch["DataMetaManager.fetch_meta_files()"]
        StructureParse["parse_dataset_structure()"]
        FilesManager["DataFilesManager"]
        BuilderSelection["Builder Selection"]
        DataFetch["Data Download & Processing"]
    end
    
    subgraph "Context Configuration"
        AuthConfig["OssAuthConfig / VirgoAuthConfig"]
        DownloadConfig["DataDownloadConfig"]
        MetaConfig["DataMetaConfig"]
    end
    
    subgraph "Builder Types"
        CsvBuilder["CsvDatasetBuilder"]
        IterableBuilder["IterableDatasetBuilder"] 
        TaskBuilder["TaskSpecificDatasetBuilder"]
        VirgoBuilder["VirgoDataset"]
    end
    
    ContextInit --> AuthConfig
    ContextInit --> DownloadConfig
    ContextInit --> MetaConfig
    
    LoaderSelection --> MetaFetch
    MetaFetch --> StructureParse
    StructureParse --> FilesManager
    
    FilesManager --> BuilderSelection
    BuilderSelection --> CsvBuilder
    BuilderSelection --> IterableBuilder
    BuilderSelection --> TaskBuilder
    BuilderSelection --> VirgoBuilder
    
    BuilderSelection --> DataFetch
```

The pipeline handles different dataset formations and streaming modes:

- **CSV Datasets**: Use `CsvDatasetBuilder` for structured data with metadata files
- **Streaming Datasets**: Use `IterableDatasetBuilder` for large-scale data access
- **Task-Specific**: Use `TaskSpecificDatasetBuilder` for specialized dataset types
- **Virgo Datasets**: Use `VirgoDataset` for Virgo data source integration

**Sources:** [modelscope/msdatasets/data_loader/data_loader.py:65-160](), [modelscope/msdatasets/meta/data_meta_manager.py:20-198](), [modelscope/msdatasets/data_files/data_files_manager.py:20-117]()

## Dataset Types and Builders

The system supports multiple dataset types through specialized builder classes:

```mermaid
graph TB
    subgraph "Dataset Builder Hierarchy"
        BaseBuilder["DatasetBuilder (HF)"]
        CsvBuilder["CsvDatasetBuilder"]
        IterableBuilder["IterableDatasetBuilder"]
        TaskBuilder["TaskSpecificDatasetBuilder"]
    end
    
    subgraph "Dataset Output Types"
        HFDataset["datasets.Dataset"]
        HFDatasetDict["datasets.DatasetDict"]
        IterableDataset["datasets.IterableDataset"]
        ExternalDataset["ExternalDataset"]
        NativeIterable["NativeIterableDataset"]
    end
    
    subgraph "File Format Support"
        CSVFiles["CSV Files"]
        JSONFiles["JSON/JSONL Files"]
        ParquetFiles["Parquet Files"]
        ImageFiles["Image Files"]
        AudioFiles["Audio Files"]
    end
    
    BaseBuilder --> CsvBuilder
    BaseBuilder --> IterableBuilder
    CsvBuilder --> TaskBuilder
    
    CsvBuilder --> HFDataset
    CsvBuilder --> HFDatasetDict
    IterableBuilder --> IterableDataset
    IterableBuilder --> NativeIterable
    TaskBuilder --> ExternalDataset
    
    CsvBuilder --> CSVFiles
    IterableBuilder --> JSONFiles
    TaskBuilder --> ParquetFiles
    TaskBuilder --> ImageFiles
    TaskBuilder --> AudioFiles
```

### ExternalDataset

The `ExternalDataset` class handles custom dataset formats and directory structures:

```python
class ExternalDataset(object):
    def __init__(self, split_path_dict, config_kwargs):
        self.split_path_dict = split_path_dict
        self.config_kwargs = copy.deepcopy(config_kwargs)
        self.spec_extension_dataset = None
```

### NativeIterableDataset

The `NativeIterableDataset` extends HuggingFace's `IterableDataset` for streaming support:

```python
class NativeIterableDataset(IterableDataset):
    def __init__(self, ex_iterable, info, split, stream_batch_size=1):
        super().__init__(ex_iterable=ex_iterable, info=info, split=split)
        self.stream_batch_size = stream_batch_size
```

**Sources:** [modelscope/msdatasets/dataset_cls/dataset.py:23-91](), [modelscope/msdatasets/dataset_cls/dataset.py:93-183](), [modelscope/msdatasets/download/dataset_builder.py:38-253]()

## Caching and Download Management

The dataset system implements sophisticated caching and download management:

```mermaid
graph TB
    subgraph "Cache Management"
        CacheDir["MS_DATASETS_CACHE"]
        VersionCache["namespace/dataset/version/"]
        MetaCache["meta/"]
        DataCache["data_files/"]
    end
    
    subgraph "Download Strategies"
        ReuseMode["REUSE_DATASET_IF_EXISTS"]
        ForceMode["FORCE_REDOWNLOAD"]
        FileLock["FileLock Management"]
    end
    
    subgraph "OSS Integration"
        OssUtils["OssUtilities"]
        StsAuth["STS Authentication"]
        ResumableDownload["Resumable Downloads"]
    end
    
    subgraph "HF File Utils"
        HFCache["get_from_cache_ms()"]
        HttpGet["http_get_ms()"]
        HashFilename["hash_url_to_filename()"]
    end
    
    CacheDir --> VersionCache
    VersionCache --> MetaCache
    VersionCache --> DataCache
    
    ReuseMode --> FileLock
    ForceMode --> FileLock
    
    OssUtils --> StsAuth
    OssUtils --> ResumableDownload
    
    HFCache --> HttpGet
    HFCache --> HashFilename
```

The download configuration supports multiple parameters:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `DataDownloadConfig` | Download settings | Cache dir, force download, num processes |
| `OssUtilities` | OSS file operations | Authentication, resumable transfers |
| `FileLock` | Concurrent access control | Prevents parallel downloads |
| `get_from_cache_ms()` | File caching | ETag validation, resumable downloads |

**Sources:** [modelscope/msdatasets/download/download_config.py:8-24](), [modelscope/msdatasets/utils/oss_utils.py:26-168](), [modelscope/msdatasets/utils/hf_file_utils.py:140-347]()

## Data Processing and Transformation

The dataset system provides multiple transformation and processing options:

```mermaid
graph LR
    subgraph "Input Formats"
        RawData["Raw Data Files"]
        MetaCSV["Metadata CSV"]
        JSONLFiles["JSONL Files"]
        FileReferences["File References (:FILE)"]
    end
    
    subgraph "Processing Pipeline"
        FieldTransform["Field Transformation"]
        FileResolution["File Path Resolution"]
        Preprocessing["Preprocessor Application"]
        FormatConversion["Format Conversion"]
    end
    
    subgraph "Output Frameworks"
        TorchOutput["PyTorch Dataset"]
        TFOutput["TensorFlow Dataset"]
        HFOutput["HuggingFace Dataset"]
        CustomOutput["Custom Dataset"]
    end
    
    RawData --> FieldTransform
    MetaCSV --> FieldTransform
    JSONLFiles --> FieldTransform
    FileReferences --> FileResolution
    
    FieldTransform --> Preprocessing
    FileResolution --> Preprocessing
    Preprocessing --> FormatConversion
    
    FormatConversion --> TorchOutput
    FormatConversion --> TFOutput
    FormatConversion --> HFOutput
    FormatConversion --> CustomOutput
```

### Framework-Specific Conversions

The system provides optimized conversions for different ML frameworks:

**PyTorch Integration:**
- `to_torch_dataset()` creates `torch.utils.data.Dataset` instances
- Supports preprocessor pipelines and tensor conversion
- Handles numeric/non-numeric data type filtering

**TensorFlow Integration:**
- `to_tf_dataset()` creates `tf.data.Dataset` instances  
- Supports batch processing and shuffling
- Includes label column separation

**Sources:** [modelscope/msdatasets/ms_dataset.py:673-753](), [modelscope/msdatasets/ms_dataset.py:754-832](), [modelscope/msdatasets/download/dataset_builder.py:134-160]()

## Streaming and Large Dataset Support

For large-scale datasets, the system provides streaming capabilities:

```mermaid
graph TB
    subgraph "Streaming Architecture"
        StreamConfig["use_streaming=True"]
        StreamManager["DataStreamingDownloadManager"]
        IterableBuilder["IterableDatasetBuilder"]
        NativeIterable["NativeIterableDataset"]
    end
    
    subgraph "Streaming Features"
        ProgressiveDL["Progressive Download"]
        BatchProcessing["Batch Processing"]
        MemoryEfficent["Memory Efficient"]
        OnDemandAccess["On-Demand Access"]
    end
    
    subgraph "Use Cases"
        LargeDatasets["Large Scale Datasets"]
        RemoteData["Remote Data Access"]
        LimitedMemory["Limited Memory Environments"]
        RealTimeProcessing["Real-time Processing"]
    end
    
    StreamConfig --> StreamManager
    StreamManager --> IterableBuilder
    IterableBuilder --> NativeIterable
    
    NativeIterable --> ProgressiveDL
    NativeIterable --> BatchProcessing
    NativeIterable --> MemoryEfficent
    NativeIterable --> OnDemandAccess
    
    ProgressiveDL --> LargeDatasets
    BatchProcessing --> RemoteData
    MemoryEfficent --> LimitedMemory
    OnDemandAccess --> RealTimeProcessing
```

**Sources:** [modelscope/msdatasets/download/dataset_builder.py:303-454](), [modelscope/msdatasets/dataset_cls/dataset.py:93-183](), [modelscope/msdatasets/download/download_manager.py:45-74]()

## Integration with Training and Inference

The Dataset System integrates seamlessly with ModelScope's training and inference pipelines:

```mermaid
graph LR
    subgraph "Dataset Output"
        MsDataset["MsDataset"]
        TorchDataset["torch.utils.data.Dataset"] 
        CustomDataset["Custom Dataset Classes"]
    end
    
    subgraph "Training Integration"
        DataLoader["torch.utils.data.DataLoader"]
        Preprocessor["Preprocessor Pipeline"]
        Trainer["EpochBasedTrainer"]
    end
    
    subgraph "Inference Integration"
        Pipeline["Pipeline Components"]
        BatchInference["Batch Processing"]
        StreamingInference["Streaming Inference"]
    end
    
    MsDataset --> TorchDataset
    MsDataset --> CustomDataset
    
    TorchDataset --> DataLoader
    CustomDataset --> Preprocessor
    DataLoader --> Trainer
    Preprocessor --> Trainer
    
    MsDataset --> Pipeline
    Pipeline --> BatchInference
    Pipeline --> StreamingInference
```

The system supports multiple integration patterns for different use cases:

- **Training Workflows**: Direct integration with `EpochBasedTrainer` through PyTorch DataLoaders
- **Pipeline Processing**: Seamless data feeding to inference pipelines
- **Custom Preprocessing**: Extensible preprocessor system for domain-specific transformations
- **Multi-modal Support**: Unified handling of text, image, audio, and structured data

**Sources:** [modelscope/msdatasets/ms_dataset.py:834-1001](), [tests/msdatasets/test_ms_dataset.py:124-165](), [modelscope/msdatasets/dataset_cls/custom_datasets/builder.py:1-50]()

---

