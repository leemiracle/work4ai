<!-- source: DeepWiki mcp.deepwiki.com · repo activeloopai/deeplake · page 3 Data Model · fetched 2026-11-16 -->

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/deeplake/__init__.py](python/deeplake/__init__.py)
- [python/deeplake/__init__.pyi](python/deeplake/__init__.pyi)
- [python/deeplake/_tensorflow.py](python/deeplake/_tensorflow.py)
- [python/deeplake/_torch.py](python/deeplake/_torch.py)
- [python/deeplake/core.py](python/deeplake/core.py)
- [python/deeplake/core.pyi](python/deeplake/core.pyi)
- [python/deeplake/formats.py](python/deeplake/formats.py)
- [python/deeplake/formats.pyi](python/deeplake/formats.pyi)
- [python/deeplake/schemas.py](python/deeplake/schemas.py)
- [python/deeplake/schemas.pyi](python/deeplake/schemas.pyi)
- [python/deeplake/storage.py](python/deeplake/storage.py)
- [python/deeplake/storage.pyi](python/deeplake/storage.pyi)
- [python/deeplake/tql.pyi](python/deeplake/tql.pyi)
- [python/deeplake/types.py](python/deeplake/types.py)
- [python/deeplake/types.pyi](python/deeplake/types.pyi)

</details>



This document explains the fundamental data abstractions in Deep Lake, including how data is structured, organized, and accessed in the system. For specific details about the implementation of Datasets and Columns, see [Datasets and Columns](#3.1). For information about specific data types, see [Supported Data Types](#3.2). For details on version control capabilities, see [Version Control System](#3.3).

## Core Abstractions

The Deep Lake data model is built around several key abstractions that enable efficient storage, retrieval, and processing of AI data:

1. **Dataset** - The primary container for data
2. **Columns** (also called Tensors) - The structures within datasets that hold data
3. **Data Types** - The various specialized types supported (images, embeddings, text, etc.)
4. **Metadata** - Information about datasets and columns
5. **Version Control** - Branches and tags for dataset versioning

These abstractions work together to provide a flexible system that can handle various AI data workloads while maintaining compatibility with popular deep learning frameworks.

Sources: [python/deeplake/__init__.pyi:35-75](), [README.md:25-31]()

## Data Model Architecture

Below is a diagram showing the hierarchical relationships between the core components of the Deep Lake data model:

```mermaid
graph TD
    DS["Dataset"] --> COL["Columns (Tensors)"]
    DS --> META["Metadata"]
    DS --> VCS["Version Control"]
    
    META --> DSM["Dataset Metadata"]
    META --> CM["Column Metadata"]
    
    VCS --> BR["Branches"]
    VCS --> TG["Tags"]
    
    COL --> DT["Data Types"]
    COL --> IDX["Indices"]
    
    subgraph "Data Types"
        DT --> IMG["Image"]
        DT --> EMB["Embedding"]
        DT --> TXT["Text"]
        DT --> AUD["Audio"]
        DT --> VID["Video"]
        DT --> NUM["Numeric"]
        DT --> BB["BoundingBox"]
        DT --> PLY["Polygon"]
        DT --> SM["SegmentMask"]
        DT --> SEQ["Sequence"]
        DT --> MED["Medical"]
    end
    
    subgraph "Indices"
        IDX --> TXTIDX["Text Indices"]
        TXTIDX --> BM["BM25"]
        TXTIDX --> INV["Inverted Index"]
        
        IDX --> EMBIDX["Embedding Indices"]
        EMBIDX --> CLUST["Clustered"]
        EMBIDX --> CLUSQ["ClusteredQuantized"]
    end
```

Sources: [python/deeplake/types.pyi:232-316](), [python/deeplake/types.pyi:54-97](), [python/deeplake/types.pyi:155-162](), [python/deeplake/types.pyi:163-207]()

## Dataset

The Dataset is the primary container for data in Deep Lake. It organizes data in a columnar format, similar to a table in a database, but specialized for AI and ML workloads. Datasets can be stored locally, in memory, or in cloud storage services like AWS S3, Google Cloud Storage, or Azure Blob Storage.

Key features of Datasets include:

- **Multi-modal data support**: Store different types of data (images, text, embeddings) in a single dataset
- **Version control**: Track changes with branches and tags
- **Metadata management**: Store information about the dataset and its columns
- **Query capabilities**: Filter and retrieve data using Tensor Query Language (TQL)

Sources: [python/deeplake/__init__.pyi:35-47](), [README.md:34-41]()

## Columns (Tensors)

Columns (also referred to as Tensors) are the structures within a dataset that hold specific types of data. Each column has a name, a data type, and optional metadata. Columns can be accessed and manipulated using a NumPy-like indexing syntax.

```mermaid
graph LR
    DS["Dataset"] --> COL1["Column 1"]
    DS --> COL2["Column 2"]
    DS --> COL3["Column 3"]
    
    COL1 --> DT1["Data Type"]
    COL1 --> MT1["Metadata"]
    COL1 --> IDX1["Optional Index"]
    
    COL2 --> DT2["Data Type"]
    COL2 --> MT2["Metadata"]
    
    COL3 --> DT3["Data Type"]
    COL3 --> MT3["Metadata"]
    COL3 --> IDX3["Optional Index"]
```

The column structure enables:

- **Lazy loading**: Data is only loaded when needed
- **Efficient filtering**: Only relevant columns are processed during queries
- **Parallelized operations**: Operations can be performed on columns independently

Sources: [python/deeplake/__init__.pyi:1100-1254](), [python/deeplake/__init__.pyi:38-45]()

## Data Types

Deep Lake supports a rich variety of data types specialized for AI and ML workloads. The type system is hierarchical, with `Type` as the base class for all complex data types.

Key data types include:

| Category | Types | Description |
|----------|-------|-------------|
| Basic | Int8, Int16, Int32, Int64, UInt8, UInt16, UInt32, UInt64, Float16, Float32, Float64, Bool | Numeric and boolean data types |
| Text | Text | Text data with optional indexing (BM25, Inverted) |
| Embedding | Embedding | Vector embeddings for ML models with optional indexing |
| Media | Image, Audio, Video | Media files with native compression support |
| Computer Vision | BoundingBox, SegmentMask, Polygon, Point | Types for computer vision tasks |
| Structured | Dict, Struct | Key-value pairs and structured data |
| Sequential | Sequence | Ordered lists of other data types |
| Medical | Medical | Medical imaging data (DICOM, NIfTI) |

Each data type can have specific attributes, such as compression settings for images or indexing for embeddings and text.

Sources: [python/deeplake/types.pyi:1-50](), [python/deeplake/types.pyi:232-316]()

## Metadata

Metadata in Deep Lake provides a flexible way to store additional information about datasets and columns. Metadata can be accessed and modified through the `metadata` property of datasets and columns.

```mermaid
graph TD
    DS["Dataset"] --> DSM["Dataset Metadata"]
    DS --> COL1["Column 1"]
    DS --> COL2["Column 2"]
    
    COL1 --> CM1["Column 1 Metadata"]
    COL2 --> CM2["Column 2 Metadata"]
    
    subgraph "Dataset Metadata Examples"
        DSM --> DM1["model_name: 'resnet50'"]
        DSM --> DM2["hyperparameters: {learning_rate: 0.001, batch_size: 32}"]
        DSM --> DM3["version: '1.0.2'"]
    end
    
    subgraph "Column Metadata Examples"
        CM1 --> CM1E1["mean: [0.485, 0.456, 0.406]"]
        CM1 --> CM1E2["std: [0.229, 0.224, 0.225]"]
        CM2 --> CM2E1["class_names: ['car', 'truck', 'bus']"]
    end
```

Metadata is useful for:

- **Storing preprocessing statistics**: Mean, standard deviation, etc.
- **Tracking model information**: Model parameters, hyperparameters
- **Defining data splits**: Train/validation/test splits
- **Custom annotations**: Any JSON-serializable information

Sources: [python/deeplake/__init__.pyi:390-540]()

## Version Control

Deep Lake includes a built-in version control system that allows tracking changes to datasets over time. This system is similar to Git but specialized for data.

Key components include:

- **Branches**: Alternative versions of a dataset that can evolve independently
- **Tags**: Named references to specific dataset versions
- **Commits**: Saving point-in-time snapshots of datasets

The version control system enables:

- **Experiment tracking**: Compare different versions of datasets
- **Collaboration**: Multiple users can work on different branches
- **Reproducibility**: Ensure models are trained on specific dataset versions

Sources: [python/deeplake/__init__.pyi:752-904](), [python/deeplake/__init__.pyi:905-1047]()

## Schema Management

Datasets in Deep Lake have a schema that defines the structure of the columns and their data types. The schema can be examined through the `schema` property of a dataset.

```mermaid
graph TD
    SCH["Schema"] --> COL1D["Column 1 Definition"]
    SCH --> COL2D["Column 2 Definition"]
    SCH --> COL3D["Column 3 Definition"]
    
    COL1D --> COL1N["Name"]
    COL1D --> COL1T["Data Type"]
    
    COL2D --> COL2N["Name"]
    COL2D --> COL2T["Data Type"]
    
    COL3D --> COL3N["Name"]
    COL3D --> COL3T["Data Type"]
```

Deep Lake also provides schema templates for common use cases, such as text embeddings for RAG applications and COCO-formatted image datasets.

Sources: [python/deeplake/schemas.pyi:1-132](), [python/deeplake/__init__.pyi:1048-1098]()

## Asynchronous Operations

The Deep Lake data model supports asynchronous operations for improved performance, especially when working with large datasets or in distributed environments.

Asynchronous operations are represented by two main classes:

- **Future**: Represents a future result of an asynchronous operation
- **FutureVoid**: Represents an asynchronous operation that doesn't return a value

These enable non-blocking data loading and processing, which is particularly important for AI applications.

Sources: [python/deeplake/__init__.pyi:147-388]()

## Integration with Deep Learning Frameworks

The Deep Lake data model is designed to integrate seamlessly with popular deep learning frameworks:

```mermaid
graph TD
    DS["Deep Lake Dataset"] --> TQL["Tensor Query Language"]
    DS --> PTDL["PyTorch DataLoader"]
    DS --> TFDL["TensorFlow DataLoader"]
    
    TQL --> FLT["Filtered Dataset"]
    FLT --> PTDL
    FLT --> TFDL
    
    PTDL --> TR["Model Training"]
    TFDL --> TR
```

The integration with deep learning frameworks allows:

- **Efficient data loading**: Stream data directly from storage to models
- **Preprocessing**: Apply transformations during data loading
- **Filtering**: Use TQL to select specific subsets of data

Sources: [python/deeplake/_torch.py:1-30](), [python/deeplake/_tensorflow.py:1-45]()

---

