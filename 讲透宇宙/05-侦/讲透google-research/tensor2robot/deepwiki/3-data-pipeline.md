<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 3 Data Pipeline · fetched 2026-11-24 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [input_generators/default_input_generator.py](input_generators/default_input_generator.py)
- [input_generators/default_input_generator_test.py](input_generators/default_input_generator_test.py)
- [utils/tensorspec_utils.py](utils/tensorspec_utils.py)
- [utils/tensorspec_utils_test.py](utils/tensorspec_utils_test.py)
- [utils/tfdata.py](utils/tfdata.py)
- [utils/tfdata_test.py](utils/tfdata_test.py)

</details>



The Data Pipeline system in Tensor2Robot manages the flow of data from raw files to model inputs, providing a comprehensive framework for data specification, loading, parsing, and preprocessing. This system handles multiple data formats (TFRecord, SSTable), supports complex nested data structures, and integrates with TensorFlow's `tf.data` API for efficient data processing.

For information about model training and evaluation infrastructure that consumes this data pipeline, see [Training & Evaluation](#4). For details about the core model abstractions that define data specifications, see [Model Interface & Abstractions](#2.1).

## Architecture Overview

The data pipeline consists of four main layers that transform raw data files into model-ready tensors:

```mermaid
graph TD
    subgraph "Data Specification Layer"
        ETS["ExtendedTensorSpec<br/>Enhanced tensor specifications"]
        TSS["TensorSpecStruct<br/>Hierarchical data organization"]
        UTIL["tensorspec_utils<br/>Validation and conversion"]
    end
    
    subgraph "Input Generation Layer"
        AIG["AbstractInputGenerator<br/>Base input generator"]
        DRIG["DefaultRecordInputGenerator<br/>TFRecord/SSTable reader"]
        WRIG["WeightedRecordInputGenerator<br/>Multi-dataset sampling"]
        RIG["RandomInputGenerator<br/>Synthetic data generation"]
    end
    
    subgraph "Data Pipeline Layer"
        PR["parallel_read()<br/>Parallel file reading"]
        STP["serialized_to_parsed()<br/>TFExample parsing"]
        PTFE["create_parse_tf_example_fn()<br/>Parsing function factory"]
        COMP["compress/decompress<br/>Image optimization"]
    end
    
    subgraph "Preprocessing Layer"
        PREPROC["preprocess_fn<br/>Data transformations"]
        IMGPROC["Image preprocessing<br/>Augmentation and normalization"]
        BATCH["Batching and shuffling<br/>tf.data operations"]
    end
    
    FILES["Raw Data Files<br/>TFRecord, SSTable"] --> AIG
    ETS --> TSS
    TSS --> UTIL
    UTIL --> AIG
    AIG --> DRIG
    AIG --> WRIG
    AIG --> RIG
    DRIG --> PR
    PR --> STP
    STP --> PTFE
    PTFE --> COMP
    COMP --> PREPROC
    PREPROC --> IMGPROC
    IMGPROC --> BATCH
    BATCH --> MODEL["Model Input<br/>Batched tensors"]
    
    style ETS fill:#e1f5fe
    style AIG fill:#fff3e0
    style PR fill:#e8f5e8
    style PREPROC fill:#f3e5f5
```

Sources: [utils/tensorspec_utils.py:1-1700](), [input_generators/default_input_generator.py:1-315](), [utils/tfdata.py:1-719]()

## Data Specification System

The foundation of the data pipeline is the tensor specification system, which defines the structure, types, and properties of data flowing through the pipeline.

### ExtendedTensorSpec

The `ExtendedTensorSpec` class extends TensorFlow's `TensorSpec` with additional capabilities:

```mermaid
classDiagram
    class ExtendedTensorSpec {
        +shape: TensorShape
        +dtype: tf.DType
        +name: str
        +is_optional: bool
        +is_sequence: bool
        +data_format: str
        +dataset_key: str
        +varlen_default_value: any
        +from_spec(spec, **kwargs)
        +from_tensor(tensor)
        +from_proto(proto)
        +to_proto()
    }
    
    class TensorSpecStruct {
        +OrderedDict functionality
        +Hierarchical access
        +Attribute-style access
        +from_proto(proto)
        +to_proto()
        +to_dict()
    }
    
    ExtendedTensorSpec --> TensorSpecStruct : "organized by"
```

Key features include:
- **Optional tensors**: `is_optional` flag for tensors that may not be present
- **Sequence support**: `is_sequence` for variable-length sequences  
- **Data format**: `data_format` for specifying encoding (e.g., 'jpeg', 'png')
- **Dataset keys**: `dataset_key` for multi-dataset scenarios
- **Variable length**: `varlen_default_value` for padded sequences

Sources: [utils/tensorspec_utils.py:40-279]()

### TensorSpecStruct

The `TensorSpecStruct` class provides hierarchical organization of tensor specifications:

| Feature | Description | Example |
|---------|-------------|---------|
| Hierarchical access | Nested attribute access | `spec.train.images` |
| Flat storage | Internal flat key-value storage | `'train/images'` |
| Mutable operations | Add, delete, modify specs | `spec.train.new_field = tensor_spec` |
| Serialization | Protocol buffer support | `to_proto()`, `from_proto()` |

Sources: [utils/tensorspec_utils.py:302-683]()

## Input Generation Layer

Input generators create `tf.data.Dataset` objects from various data sources, implementing the `AbstractInputGenerator` interface.

### Core Input Generators

```mermaid
graph TD
    subgraph "Input Generator Hierarchy"
        AIG["AbstractInputGenerator<br/>Base class"]
        DRIG["DefaultRecordInputGenerator<br/>File-based data"]
        FRIG["FractionalRecordInputGenerator<br/>Data ablation"]
        MERIG["MultiEvalRecordInputGenerator<br/>Multi-dataset evaluation"]
        WRIG["WeightedRecordInputGenerator<br/>Weighted sampling"]
        GIG["GeneratorInputGenerator<br/>Python generators"]
        RIG["DefaultRandomInputGenerator<br/>Synthetic data"]
        CIG["DefaultConstantInputGenerator<br/>Constant data"]
    end
    
    AIG --> DRIG
    DRIG --> FRIG
    DRIG --> MERIG
    DRIG --> WRIG
    AIG --> GIG
    GIG --> RIG
    GIG --> CIG
    
    DRIG --> TFRECORD["TFRecord Files"]
    DRIG --> SSTABLE["SSTable Files"]
    WRIG --> MULTI["Multiple Datasets"]
    RIG --> SYNTHETIC["Generated Data"]
```

### DefaultRecordInputGenerator

The primary input generator for file-based data supports multiple file formats:

```python
# Configuration options
file_patterns: str          # Comma-separated file patterns
dataset_map: Dict[str, str] # Multi-dataset mapping
batch_size: int            # Batch size for training
preprocess_fn: Callable    # Optional preprocessing function
```

Sources: [input_generators/default_input_generator.py:47-102]()

### Specialized Input Generators

| Generator | Purpose | Key Features |
|-----------|---------|--------------|
| `FractionalRecordInputGenerator` | Data ablation experiments | Selects subset of files |
| `MultiEvalRecordInputGenerator` | Multi-dataset evaluation | Uses `TF_CONFIG` environment |
| `WeightedRecordInputGenerator` | Weighted dataset sampling | Probabilistic file selection |
| `GeneratorInputGenerator` | Python generator support | Custom data generation |

Sources: [input_generators/default_input_generator.py:105-315]()

## Data Pipeline Processing

The tf.data pipeline utilities handle the core data processing operations, transforming serialized data into parsed tensors.

### File Reading and Data Format Detection

```mermaid
flowchart LR
    subgraph "File Pattern Processing"
        FP["File Patterns<br/>comma-separated"] --> IDF["infer_data_format()"]
        IDF --> FORMAT["Data Format<br/>tfrecord, sstable"]
        FORMAT --> GLOB["File Globbing<br/>tf.io.gfile.glob()"]
        GLOB --> FILELIST["File List"]
    end
    
    subgraph "Parallel Reading"
        FILELIST --> PR["parallel_read()"]
        PR --> SHUFFLE["Shard Shuffling"]
        SHUFFLE --> INTERLEAVE["Parallel Interleave"]
        INTERLEAVE --> DATASET["tf.data.Dataset"]
    end
    
    subgraph "Supported Formats"
        TFRECORD["TFRecordDataset"]
        SSTABLE["SSTableDataset"]
    end
    
    FORMAT --> TFRECORD
    FORMAT --> SSTABLE
```

The `parallel_read` function provides efficient multi-file reading:

```python
def parallel_read(file_patterns, num_shards=None, num_readers=None, num_epochs=None):
    # Returns: tf.data.Dataset of serialized examples
```

Sources: [utils/tfdata.py:174-211]()

### TFExample Parsing

The parsing system converts serialized TFExamples into structured tensors:

```mermaid
graph TD
    subgraph "Parsing Pipeline"
        SERIAL["Serialized TFExamples"] --> PARSE["create_parse_tf_example_fn()"]
        PARSE --> WRAPPER["parse_wrapper()"]
        WRAPPER --> FEATURES["Feature Extraction"]
        FEATURES --> DECODE["Image Decoding"]
        DECODE --> VARLEN["VarLen Processing"]
        VARLEN --> VALIDATE["Validation"]
        VALIDATE --> STRUCTURED["Structured Output"]
    end
    
    subgraph "Feature Types"
        FIXED["FixedLenFeature"]
        VARLEN_F["VarLenFeature"]
        SEQUENCE["FixedLenSequenceFeature"]
    end
    
    subgraph "Data Types"
        BFLOAT["bfloat16 Support"]
        IMAGES["Image Decoding"]
        SPARSE["Sparse Tensors"]
    end
    
    WRAPPER --> FIXED
    WRAPPER --> VARLEN_F
    WRAPPER --> SEQUENCE
    FEATURES --> BFLOAT
    DECODE --> IMAGES
    VARLEN --> SPARSE
```

Key parsing features:
- **Multi-dataset support**: Handles multiple datasets with `dataset_key` prefixes
- **Image decoding**: Automatic JPEG/PNG decoding for image specs
- **bfloat16 support**: Automatic dtype conversion for TPU training
- **VarLen features**: Padding and clipping for variable-length sequences

Sources: [utils/tfdata.py:273-543]()

### Data Format Support

| Format | Class | Features |
|--------|-------|----------|
| TFRecord | `tf.data.TFRecordDataset` | Standard TensorFlow format |
| SSTable | `sstable.SSTable` | Large-scale data storage |
| Images | Embedded encoding | JPEG/PNG with automatic decoding |
| Sequences | `SequenceExample` | Variable-length sequences |

Sources: [utils/tfdata.py:29-35]()

## Integration with Training Pipeline

The data pipeline integrates seamlessly with the training infrastructure through the input function pattern:

```mermaid
sequenceDiagram
    participant Model as "T2R Model"
    participant InputGen as "Input Generator"
    participant Pipeline as "tf.data Pipeline"
    participant Estimator as "Estimator"
    
    Model->>InputGen: "set_feature_specifications()"
    Model->>InputGen: "set_label_specifications()"
    InputGen->>Pipeline: "create_dataset()"
    Pipeline->>Pipeline: "parallel_read()"
    Pipeline->>Pipeline: "serialized_to_parsed()"
    Pipeline->>Pipeline: "preprocess_fn()"
    Pipeline->>Estimator: "input_fn()"
    Estimator->>Model: "features, labels"
```

The input function factory pattern enables flexible data pipeline configuration:

```python
def get_input_fn(feature_spec, label_spec, file_patterns, mode, batch_size, preprocess_fn):
    def input_fn(params=None):
        # Returns: tf.data.Dataset
    return input_fn
```

Sources: [utils/tfdata.py:692-719]()

## Data Validation and Error Handling

The pipeline includes comprehensive validation and error handling:

### Specification Validation

```python
# Key validation functions
assert_valid_spec_structure(spec)      # Validates spec structure
assert_equal(spec1, spec2)             # Compares specifications  
assert_required(required, provided)    # Checks required fields
validate_and_pack(spec, tensors)       # Validates and packs tensors
```

### Error Handling

| Error Type | Detection | Handling |
|------------|-----------|----------|
| Invalid data format | File pattern analysis | `ValueError` with format requirements |
| Missing required fields | Spec validation | `ValueError` with missing field names |
| Shape mismatches | Tensor validation | `ValueError` with shape details |
| Type mismatches | Dtype validation | `ValueError` with type information |

Sources: [utils/tensorspec_utils.py:685-1700]()

This data pipeline system provides a robust foundation for handling diverse data sources and formats while maintaining type safety and performance optimization throughout the T2R framework.

---

