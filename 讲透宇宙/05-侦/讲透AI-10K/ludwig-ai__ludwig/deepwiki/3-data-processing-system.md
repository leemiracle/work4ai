<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 3 Data Processing System · fetched 2026-11-19 -->

# Data Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/data/preprocessing.py](ludwig/data/preprocessing.py)
- [ludwig/schema/encoders/text/__init__.py](ludwig/schema/encoders/text/__init__.py)
- [ludwig/schema/encoders/text/hf_model_params.py](ludwig/schema/encoders/text/hf_model_params.py)
- [ludwig/utils/data_utils.py](ludwig/utils/data_utils.py)
- [tests/integration_tests/test_api.py](tests/integration_tests/test_api.py)
- [tests/integration_tests/test_experiment.py](tests/integration_tests/test_experiment.py)
- [tests/integration_tests/test_preprocessing.py](tests/integration_tests/test_preprocessing.py)
- [tests/integration_tests/utils.py](tests/integration_tests/utils.py)
- [tests/ludwig/utils/test_data_utils.py](tests/ludwig/utils/test_data_utils.py)
- [tests/ludwig/utils/test_server_utils.py](tests/ludwig/utils/test_server_utils.py)

</details>



The Data Processing System in Ludwig is responsible for ingesting data from various formats, preprocessing it, and preparing it for model training, evaluation, and prediction. This system supports a wide range of data formats and adapts the preprocessing workflow based on feature types and user configuration.

For information about specific feature implementations, see the [Feature System](#4) documentation.

## Architecture Overview

```mermaid
graph TD
    RawData["Raw Data"] --> FormatDetection["figure_data_format_dataset()"]
    FormatDetection --> Preprocessor["DataFormatPreprocessor"] 
    Preprocessor --> FeatureProcess["Feature-Specific Processing"]
    FeatureProcess --> DataSplit["Data Splitting"]
    DataSplit --> DatasetBuild["build_dataset()"]
    DatasetBuild --> ProcessedData["Processed Dataset"]
    ProcessedData --> ModelOperation["Model Training/Prediction"]
```

Sources: [ludwig/data/preprocessing.py:16-1122](ludwig/data/preprocessing.py:16-1122)

## Data Format Preprocessors

Ludwig uses a class hierarchy of preprocessors to handle different data formats:

```mermaid
classDiagram
    DataFormatPreprocessor <|-- DictPreprocessor
    DataFormatPreprocessor <|-- DataFramePreprocessor
    DataFormatPreprocessor <|-- CSVPreprocessor
    DataFormatPreprocessor <|-- TSVPreprocessor
    DataFormatPreprocessor <|-- JSONPreprocessor
    DataFormatPreprocessor <|-- JSONLPreprocessor
    DataFormatPreprocessor <|-- ExcelPreprocessor
    DataFormatPreprocessor <|-- ParquetPreprocessor
    DataFormatPreprocessor <|-- PicklePreprocessor
    DataFormatPreprocessor <|-- FatherPreprocessor
    DataFormatPreprocessor <|-- FWFPreprocessor
    DataFormatPreprocessor <|-- HTMLPreprocessor
    DataFormatPreprocessor <|-- ORCPreprocessor
    DataFormatPreprocessor <|-- SASPreprocessor
    DataFormatPreprocessor <|-- SPSSPreprocessor
    DataFormatPreprocessor <|-- StataPreprocessor
    DataFormatPreprocessor <|-- HDF5Preprocessor

    class DataFormatPreprocessor {
        <<abstract>>
        +preprocess_for_training()
        +preprocess_for_prediction()
        +prepare_processed_data()
    }
```

Sources: [ludwig/data/preprocessing.py:129-1121](ludwig/data/preprocessing.py:129-1121)

The `DataFormatPreprocessor` is an abstract base class that defines three key methods:

1. `preprocess_for_training()`: Processes input data for model training
2. `preprocess_for_prediction()`: Processes input data for making predictions
3. `prepare_processed_data()`: Handles already processed data

Each specific data format (CSV, JSON, Parquet, etc.) has its own preprocessor class that implements these methods to handle format-specific details.

## Supported Data Formats

Ludwig supports an extensive range of data formats:

| Format | Preprocessor | Reader Function |
|--------|-------------|-----------------|
| CSV | CSVPreprocessor | read_csv |
| TSV | TSVPreprocessor | read_tsv |
| JSON | JSONPreprocessor | read_json |
| JSONL | JSONLPreprocessor | read_jsonl |
| Parquet | ParquetPreprocessor | read_parquet |
| HDF5 | HDF5Preprocessor | read_hdf5 |
| Dictionary | DictPreprocessor | N/A |
| DataFrame | DataFramePreprocessor | N/A |
| Excel | ExcelPreprocessor | read_excel |
| Pickle | PicklePreprocessor | read_pickle |
| Feather | FatherPreprocessor | read_feather |
| FWF | FWFPreprocessor | read_fwf |
| HTML | HTMLPreprocessor | read_html |
| ORC | ORCPreprocessor | read_orc |
| SAS | SASPreprocessor | read_sas |
| SPSS | SPSSPreprocessor | read_spss |
| Stata | StataPreprocessor | read_stata |

Sources: [ludwig/utils/data_utils.py:73-108](ludwig/utils/data_utils.py:73-108)

## Data Reading Process

Ludwig detects the format of input data and uses the appropriate reader function:

```mermaid
graph TD
    DataSource["Data Source"] --> FormatDetection["figure_data_format_dataset()"]
    FormatDetection --> ReaderRegistry["data_reader_registry"]
    ReaderRegistry -->|CSV| ReadCSV["read_csv()"]
    ReaderRegistry -->|TSV| ReadTSV["read_tsv()"]
    ReaderRegistry -->|JSON| ReadJSON["read_json()"]
    ReaderRegistry -->|JSONL| ReadJSONL["read_jsonl()"]
    ReaderRegistry -->|Parquet| ReadParquet["read_parquet()"]
    ReaderRegistry -->|HDF5| ReadHDF5["read_hdf5()"]
    ReaderRegistry -->|DataFrame| Identity["identity"]
    ReaderRegistry -->|Dict| ToPandas["to_pandas"]
    ReadCSV --> DataFrame["DataFrame"]
    ReadTSV --> DataFrame
    ReadJSON --> DataFrame
    ReadJSONL --> DataFrame
    ReadParquet --> DataFrame
    ReadHDF5 --> DataFrame
    Identity --> DataFrame
    ToPandas --> DataFrame
```

Sources: [ludwig/utils/data_utils.py:173-386](ludwig/utils/data_utils.py:173-386)

Each reader function handles format-specific details and returns a DataFrame, creating a consistent interface for subsequent processing steps.

## Preprocessing Workflow

The data preprocessing workflow follows these steps:

```mermaid
graph TD
    InputData["Input Data"] --> PreprocessForTraining["preprocess_for_training()"]
    PreprocessForTraining --> FormatDetection["figure_data_format_dataset()"]
    FormatDetection --> PreprocessorRegistry["data_format_preprocessor_registry"]
    PreprocessorRegistry --> SelectedPreprocessor["Selected DataFormatPreprocessor"]
    SelectedPreprocessor --> BuildDataset["build_dataset()"]
    BuildDataset --> FeatureProcessing["Feature-Specific Processing"]
    FeatureProcessing --> DataSplitting["split_dataset()"]
    DataSplitting --> TrainingSet["Training Set"]
    DataSplitting --> ValidationSet["Validation Set"]
    DataSplitting --> TestSet["Test Set"]
    TrainingSet --> ReturnData["Return Preprocessed Data"]
    ValidationSet --> ReturnData
    TestSet --> ReturnData
```

Sources: [ludwig/data/preprocessing.py:174-206](ludwig/data/preprocessing.py:174-206), [ludwig/data/preprocessing.py:254-267](ludwig/data/preprocessing.py:254-267)

## Feature-Specific Processing

Different feature types require different preprocessing approaches:

```mermaid
graph TD
    Feature["Feature"] --> FeatureType{"Feature Type"}
    FeatureType -->|"text"| TextProcess["Text Preprocessing"]
    FeatureType -->|"image"| ImageProcess["Image Preprocessing"]
    FeatureType -->|"audio"| AudioProcess["Audio Preprocessing"]
    FeatureType -->|"category"| CategoryProcess["Category Preprocessing"]
    FeatureType -->|"number"| NumberProcess["Number Preprocessing"]
    FeatureType -->|"binary"| BinaryProcess["Binary Preprocessing"]
    FeatureType -->|"sequence"| SequenceProcess["Sequence Preprocessing"]
    FeatureType -->|"set"| SetProcess["Set Preprocessing"]
    FeatureType -->|"vector"| VectorProcess["Vector Preprocessing"]
    FeatureType -->|"date"| DateProcess["Date Preprocessing"]
    FeatureType -->|"h3"| H3Process["H3 Preprocessing"]
    
    TextProcess --> ProcessedFeature["Preprocessed Feature"]
    ImageProcess --> ProcessedFeature
    AudioProcess --> ProcessedFeature
    CategoryProcess --> ProcessedFeature
    NumberProcess --> ProcessedFeature
    BinaryProcess --> ProcessedFeature
    SequenceProcess --> ProcessedFeature
    SetProcess --> ProcessedFeature
    VectorProcess --> ProcessedFeature
    DateProcess --> ProcessedFeature
    H3Process --> ProcessedFeature
```

Sources: [tests/integration_tests/utils.py:246-526](tests/integration_tests/utils.py:246-526)

Each feature type has its own preprocessing logic:
- Text features: tokenization, vocabulary building
- Image features: resizing, normalization
- Audio features: feature extraction (e.g., spectrograms)
- Category features: one-hot encoding, vocabulary creation
- Number features: normalization, scaling
- Sequence features: padding/truncation, tokenization

## Data Splitting

Ludwig provides several methods for splitting data:

```mermaid
graph TD
    Dataset["Dataset"] --> SplitConfig{"Split Configuration"}
    SplitConfig -->|"type: random"| RandomSplit["RandomSplitter"]
    SplitConfig -->|"type: fixed"| FixedSplit["FixedSplitter"]
    SplitConfig -->|"type: stratified"| StratifiedSplit["StratifiedSplitter"]
    SplitConfig -->|"type: kfold"| KFoldSplit["KFoldSplitter"]
    RandomSplit --> GetSplitter["get_splitter()"]
    FixedSplit --> GetSplitter
    StratifiedSplit --> GetSplitter
    KFoldSplit --> GetSplitter
    GetSplitter --> SplitDataset["split_dataset()"]
    SplitDataset --> TrainingSet["Training Set"]
    SplitDataset --> ValidationSet["Validation Set"]
    SplitDataset --> TestSet["Test Set"]
```

Sources: [ludwig/data/preprocessing.py:671-685](ludwig/data/preprocessing.py:671-685)

The splitting logic is configured in the `preprocessing.split` section of the Ludwig configuration. Options include:

- **Random Split**: Randomly splits the data into training, validation, and test sets
- **Fixed Split**: Uses a column in the dataset to determine the split (0=training, 1=validation, 2=test)
- **Stratified Split**: Ensures that the distribution of a specified feature is maintained across splits
- **K-Fold Split**: Creates K splits for cross-validation

## Advanced Features

### Distributed Processing

Ludwig supports distributed data processing through backends like Ray and Dask:

```mermaid
graph TD
    LargeDataset["Large Dataset"] --> Backend{"Backend Type"}
    Backend -->|"local"| LocalBackend["LOCAL_BACKEND"]
    Backend -->|"ray"| RayBackend["RayBackend"]
    Backend -->|"dask"| DaskBackend["DaskBackend"]
    LocalBackend --> DFEngine["df_engine"]
    RayBackend --> DFEngine
    DaskBackend --> DFEngine
    DFEngine --> DataProcessing["Data Processing"]
    DataProcessing --> PreprocessedData["Preprocessed Data"]
```

Sources: [tests/integration_tests/test_preprocessing.py:60-209](tests/integration_tests/test_preprocessing.py:60-209)

The backend is specified when creating a LudwigModel and determines how data is processed:
- **Local Backend**: Processes data in-memory on a single machine
- **Ray Backend**: Distributes processing across a Ray cluster
- **Dask Backend**: Uses Dask for distributed processing

### Data Caching

To avoid reprocessing data, Ludwig provides caching mechanisms:

```mermaid
graph TD
    InputData["Input Data"] --> DatasetCache["DatasetCache"]
    DatasetCache --> CheckCache{"Cached?"}
    CheckCache -->|"Yes"| LoadCache["cache.load()"]
    CheckCache -->|"No"| ProcessData["Process Data"]
    ProcessData --> SaveCache["cache.save()"]
    LoadCache --> ReturnData["Return Data"]
    SaveCache --> ReturnData
```

Sources: [ludwig/data/cache/manager.py](ludwig/data/cache/manager.py)

Ludwig automatically caches processed datasets to avoid repeating computationally expensive preprocessing steps. This is particularly useful when:
- Iterating on model architecture without changing data
- Running multiple experiments with the same data
- Resuming training from a checkpoint

### Data Sampling

Ludwig provides options for sampling data during preprocessing:

- **sample_ratio**: Sample a fraction of the dataset (e.g., 0.5 for 50%)
- **sample_size**: Sample a fixed number of examples (e.g., 1000)

Sources: [tests/integration_tests/test_preprocessing.py:60-264](tests/integration_tests/test_preprocessing.py:60-264)

These options are useful for quick experimentation or when working with very large datasets.

## Integration with Ludwig API

The Data Processing System is deeply integrated with the Ludwig API:

```mermaid
graph TD
    LudwigModel["LudwigModel"] --> Preprocess["preprocess()"]
    Preprocess --> PreprocessForTraining["preprocess_for_training()"]
    LudwigModel --> Train["train()"]
    Train --> Preprocess
    LudwigModel --> Predict["predict()"]
    Predict --> PreprocessForPrediction["preprocess_for_prediction()"]
    LudwigModel --> Evaluate["evaluate()"]
    Evaluate --> PreprocessForPrediction
```

Sources: [tests/integration_tests/test_api.py:174-151](tests/integration_tests/test_api.py:174-151)

Users can access the preprocessing functionality directly through the `preprocess()` method of the `LudwigModel` class, or it can be automatically invoked as part of the `train()`, `predict()`, or `evaluate()` methods.

## Configuration Options

The data processing system can be configured in the `preprocessing` section of the Ludwig configuration:

```yaml
preprocessing:
  split:
    type: random  # or fixed, stratified, kfold
    split_probabilities: [0.7, 0.1, 0.2]  # For random split
    column: split_column_name  # For fixed split
  sample_ratio: 0.5  # Use only 50% of the data
  sample_size: 1000  # Use only 1000 examples
```

These options allow precise control over how data is processed, split, and sampled for model training and evaluation.

---

