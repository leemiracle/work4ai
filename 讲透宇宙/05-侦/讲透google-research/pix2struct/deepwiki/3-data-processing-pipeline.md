<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 3 Data Processing Pipeline · fetched 2026-11-24 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pix2struct/preprocessing/__init__.py](pix2struct/preprocessing/__init__.py)
- [pix2struct/preprocessing/preprocessing_utils.py](pix2struct/preprocessing/preprocessing_utils.py)
- [pix2struct/tasks.py](pix2struct/tasks.py)

</details>



## Purpose and Scope

This document describes the data processing pipeline used in Pix2Struct to convert various raw datasets into standardized formats suitable for model training and evaluation. It covers the workflow from raw data acquisition through conversion, preprocessing, and task definition. For information about the specific preprocessing utilities used in this pipeline, see [Preprocessing Utilities](#3.1). For details on specific dataset converters, see [Dataset Converters](#3.2).

## Pipeline Overview

The Pix2Struct data processing pipeline transforms diverse input datasets (charts, screenshots, documents) into a consistent format that the model can process. The pipeline leverages Apache Beam for scalable data processing and integrates with SeqIO for task definition and feature specification.

```mermaid
graph LR
    RawData["Raw Datasets"] --> Converters["Dataset Converters"]
    Converters --> TFRecords["TFRecord Files"]
    TFRecords --> Tasks["SeqIO Tasks"]
    Tasks --> Training["Model Training"]
    
    PrepUtils["Preprocessing Utilities"] --> Converters
    PrepUtils["Preprocessing Utilities"] --> Tasks
```

**Diagram: Data Processing Pipeline Overview**

Sources: [pix2struct/tasks.py:15-190](), [pix2struct/preprocessing/preprocessing_utils.py:15-251]()

## Key Components

### 1. TFRecord Generation

The pipeline starts by converting dataset-specific formats into standardized TFRecord files, which contain serialized TensorFlow Example protocol buffers. Each example contains:

- Image data (as encoded bytes)
- Target text (parse sequences)
- Identifiers (id, group_id)

```mermaid
graph TD
    RawData["Raw Dataset Files"] --> Parse["Parse Dataset Format"]
    Parse --> ProcessImg["Process Images"]
    ProcessImg --> CreateExamples["Create TF Examples"]
    CreateExamples --> Split["Split Train/Val/Test"]
    Split --> WriteTFR["Write TFRecords"]
    
    subgraph "Preprocessing Utilities"
        ImgUtils["Image Utilities"]
        TFUtils["TFRecord Utilities"]
    end
    
    ImgUtils --> ProcessImg
    TFUtils --> CreateExamples
    TFUtils --> WriteTFR
```

**Diagram: TFRecord Generation Process**

Sources: [pix2struct/preprocessing/preprocessing_utils.py:32-67](), [pix2struct/preprocessing/preprocessing_utils.py:178-234]()

### 2. Task Definition

After generating TFRecords, the pipeline defines SeqIO tasks that specify:
- Data sources (pointing to TFRecord files)
- Preprocessing steps
- Output features
- Evaluation metrics

```mermaid
graph LR
    TFRecords["TFRecord Files"] --> Source["TFExampleDataSource"]
    Source --> TaskRegistry["SeqIO TaskRegistry"]
    
    Preprocessors["PREPROCESSORS"] --> TaskRegistry
    OutputFeatures["OUTPUT_FEATURES"] --> TaskRegistry
    MetricFns["Metric Functions"] --> TaskRegistry
    
    TaskRegistry --> ModelReady["Model-Ready Data"]
```

**Diagram: Task Definition Flow**

Sources: [pix2struct/tasks.py:41-48](), [pix2struct/tasks.py:59-83]()

## Feature Representation

Each TFRecord example has a specific structure defined in the `FEATURE_DESCRIPTION`:

| Feature | Type | Description |
|---------|------|-------------|
| id | string | Unique identifier for the example |
| image | string | Encoded image bytes |
| parse | string sequence | Target text sequence(s) |
| group_id | string | Identifier for grouping related examples |

Sources: [pix2struct/tasks.py:50-56]()

## Preprocessing Pipeline

The standard preprocessing steps applied to all examples:

```mermaid
graph TD
    TFExample["TF Example"] --> Rekey["Rekey Fields"]
    Rekey --> SampleOne["Sample One Target"]
    SampleOne --> DecodeImg["Decode Image"]
    DecodeImg --> NormalizeImg["Normalize Image"]
    NormalizeImg --> Patches["Convert to Patches"]
    Patches --> Tokenize["Tokenize & Append EOS"]
    Tokenize --> ModelInput["Model Input"]
```

**Diagram: Preprocessing Steps**

Sources: [pix2struct/tasks.py:41-48]()

## Data Splitting

The pipeline includes utilities for splitting datasets into training, validation, and test sets:

```mermaid
graph TD
    Examples["TF Examples"] --> Shuffle["Shuffle"]
    Shuffle --> Partition["Partition by Hash"]
    
    Partition --> Train["Training Set"]
    Partition --> Val["Validation Set"] 
    Partition --> Test["Test Set"]
    
    Train --> WriteTrain["Write Train TFRecord"]
    Val --> WriteVal["Write Validation TFRecord"]
    Test --> WriteTest["Write Test TFRecord"]
```

**Diagram: Data Splitting Process**

Sources: [pix2struct/preprocessing/preprocessing_utils.py:178-234]()

## Task Registration

The pipeline concludes by registering tasks for each dataset using the `add_pix2struct_task` function:

```mermaid
graph LR
    TaskFn["add_pix2struct_task()"] --> DefineSource["Define Data Source"]
    DefineSource --> SetPaths["Set File Paths"]
    SetPaths --> Register["Register with SeqIO"]
    Register --> AvailTask["Available Task"]
```

**Diagram: Task Registration Process**

Sources: [pix2struct/tasks.py:59-83](), [pix2struct/tasks.py:105-187]()

## Supported Datasets

The pipeline currently supports processing the following datasets:

| Dataset | Description | Task Type |
|---------|-------------|-----------|
| TextCaps | Image captioning with text focus | Caption generation |
| Screen2Words | Mobile UI screenshot captioning | Caption generation |
| DocVQA | Document visual question answering | Question answering |
| InfographicVQA | Infographic question answering | Question answering |
| OCRVQA | OCR-based visual question answering | Question answering |
| ChartQA | Chart question answering | Question answering |
| AI2D | Diagram understanding | Question answering |
| RefExp | Referring expression | Instance ranking |
| Widget Captioning | UI widget captioning | Caption generation |

Sources: [pix2struct/tasks.py:105-189]()

## Implementation Details

### TFRecord Feature Handling

The preprocessing utilities module provides functions for adding and retrieving features from TF Examples:

- `add_int_feature`, `add_bytes_feature`, `add_text_feature`: Add features to examples
- `get_bytes_feature`, `get_text_feature`, `get_int_feature`: Extract features from examples

Sources: [pix2struct/preprocessing/preprocessing_utils.py:32-67]()

### Image Processing

The pipeline includes utilities for image manipulation:

- `render_text`: Renders text as an image
- `render_header`: Adds a text header to an image
- `image_to_bytes`: Converts PIL images to bytes for storage

Sources: [pix2struct/preprocessing/preprocessing_utils.py:81-171]()

### Data Distribution

The `SplitAndWriteTFRecords` transform handles partitioning data into training, validation, and test sets based on hashing of example identifiers, ensuring consistency across runs.

Sources: [pix2struct/preprocessing/preprocessing_utils.py:178-234]()

## Extending the Pipeline

To add a new dataset to the pipeline:

1. Create a dataset converter that transforms raw data into TF Examples
2. Register the task using `add_pix2struct_task`
3. Optionally define custom metrics or postprocessing functions

```mermaid
graph TD
    NewData["New Dataset"] --> CreateConverter["Create Converter Script"]
    CreateConverter --> GenerateTFR["Generate TFRecords"]
    GenerateTFR --> RegisterTask["Register Task with add_pix2struct_task"]
    RegisterTask --> UseTask["Use Task for Training"]
```

**Diagram: Adding a New Dataset**

Sources: [pix2struct/tasks.py:59-83]()

---

