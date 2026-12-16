<!-- source: DeepWiki mcp.deepwiki.com · repo ludwig-ai/ludwig · page 4 Feature System · fetched 2026-11-19 -->

# Feature System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ludwig/features/bag_feature.py](ludwig/features/bag_feature.py)
- [ludwig/features/base_feature.py](ludwig/features/base_feature.py)
- [ludwig/features/binary_feature.py](ludwig/features/binary_feature.py)
- [ludwig/features/category_feature.py](ludwig/features/category_feature.py)
- [ludwig/features/date_feature.py](ludwig/features/date_feature.py)
- [ludwig/features/h3_feature.py](ludwig/features/h3_feature.py)
- [ludwig/features/sequence_feature.py](ludwig/features/sequence_feature.py)
- [ludwig/features/set_feature.py](ludwig/features/set_feature.py)
- [ludwig/features/text_feature.py](ludwig/features/text_feature.py)
- [ludwig/features/timeseries_feature.py](ludwig/features/timeseries_feature.py)
- [ludwig/features/vector_feature.py](ludwig/features/vector_feature.py)

</details>



The Feature System is a core component of Ludwig that provides a unified framework for processing different types of data (text, images, numerical values, etc.) as both input and output features. It handles data preprocessing, feature transformation, encoding, decoding, and postprocessing throughout the model lifecycle.

For detailed information about specific feature types, see [Text and Sequence Features](#4.1), [Image and Audio Features](#4.2), and [Numeric and Categorical Features](#4.3).

## Architecture Overview

The Feature System is structured around a hierarchy of classes that define common interfaces and type-specific implementations:

```mermaid
classDiagram
    BaseFeatureMixin <|-- SequenceFeatureMixin
    BaseFeatureMixin <|-- BinaryFeatureMixin
    BaseFeatureMixin <|-- TextFeatureMixin
    BaseFeatureMixin <|-- CategoryFeatureMixin
    BaseFeatureMixin <|-- VectorFeatureMixin
    
    BaseFeature <|-- InputFeature
    BaseFeature <|-- OutputFeature
    
    InputFeature <|-- SequenceInputFeature
    InputFeature <|-- BinaryInputFeature
    InputFeature <|-- TextInputFeature
    InputFeature <|-- CategoryInputFeature
    InputFeature <|-- VectorInputFeature
    
    OutputFeature <|-- SequenceOutputFeature
    OutputFeature <|-- BinaryOutputFeature
    OutputFeature <|-- TextOutputFeature
    OutputFeature <|-- CategoryOutputFeature
    OutputFeature <|-- VectorOutputFeature
    
    SequenceFeatureMixin --|> SequenceInputFeature
    SequenceFeatureMixin --|> SequenceOutputFeature
    
    BinaryFeatureMixin --|> BinaryInputFeature
    BinaryFeatureMixin --|> BinaryOutputFeature
    
    TextFeatureMixin --|> TextInputFeature
    TextFeatureMixin --|> TextOutputFeature
    
    CategoryFeatureMixin --|> CategoryInputFeature
    CategoryFeatureMixin --|> CategoryOutputFeature
    
    VectorFeatureMixin --|> VectorInputFeature
    VectorFeatureMixin --|> VectorOutputFeature
    
    class BaseFeatureMixin {
        +type()
        +cast_column()
        +get_feature_meta()
        +add_feature_data()
    }
    
    class BaseFeature {
        +feature_name
        +column
        +proc_column
    }
    
    class InputFeature {
        +initialize_encoder()
        +forward()
        +input_shape
        +output_shape
        +create_preproc_module()
    }
    
    class OutputFeature {
        +initialize_decoder()
        +forward()
        +logits()
        +predictions()
        +train_loss()
        +eval_loss()
        +postprocess_predictions()
        +create_predict_module()
        +create_postproc_module()
    }
```

Sources:
- [ludwig/features/base_feature.py:57-118]()
- [ludwig/features/base_feature.py:145-166]()
- [ludwig/features/base_feature.py:167-202]()
- [ludwig/features/base_feature.py:202-537]()

### Key Components

The Feature System is composed of four main types of classes:

1. **BaseFeatureMixin**: Abstract base class for all feature mixins, providing common preprocessing functionality:
   - `type()`: Returns the feature type identifier (e.g., "text", "binary")
   - `cast_column()`: Casts raw data to appropriate types
   - `get_feature_meta()`: Extracts metadata from data (e.g., vocabularies, statistics)
   - `add_feature_data()`: Processes data into model-ready format

2. **InputFeature**: Base class for all input features, handling encoding:
   - `initialize_encoder()`: Sets up the feature's encoder
   - `forward()`: Encodes preprocessed data for model input
   - `create_preproc_module()`: Creates TorchScript-compatible preprocessing modules

3. **OutputFeature**: Base class for all output features, handling decoding and predictions:
   - `initialize_decoder()`: Sets up the feature's decoder
   - `logits()`: Transforms model outputs into logits
   - `predictions()`: Converts logits to predictions
   - `train_loss()`, `eval_loss()`: Compute losses for training and evaluation
   - `postprocess_predictions()`: Formats predictions for user output
   - `create_predict_module()`, `create_postproc_module()`: Create TorchScript-compatible modules

4. **Feature-Specific Implementations**: Type-specific classes that inherit from both the appropriate mixin and the input/output feature base class.

## Feature Processing Pipeline

The Feature System processes data through a series of stages, from raw input to model-ready tensors and back to human-readable output:

```mermaid
graph TD
    RawData["Raw Data"] --> |"cast_column()"| CastData["Cast Data"]
    CastData --> |"get_feature_meta()"| FeatureMeta["Feature Metadata"]
    FeatureMeta --> |"add_feature_data()"| ProcessedData["Processed Data"]
    
    subgraph "Training"
        ProcessedData --> |"InputFeature.forward()"| EncodedData["Encoded Data"]
        EncodedData --> |"Model"| ModelOutput["Model Output"]
        ModelOutput --> |"OutputFeature.forward()"| DecoderOutput["Decoder Output"]
        DecoderOutput --> |"OutputFeature.logits()"| Logits["Logits"]
        Logits --> |"Loss Computation"| Loss["Loss"]
    end
    
    subgraph "Inference"
        ProcessedData --> |"InputFeature.forward()"| EncodedData2["Encoded Data"]
        EncodedData2 --> |"Model"| ModelOutput2["Model Output"]
        ModelOutput2 --> |"OutputFeature.forward()"| DecoderOutput2["Decoder Output"]
        DecoderOutput2 --> |"OutputFeature.logits()"| Logits2["Logits"]
        Logits2 --> |"OutputFeature.prediction_module"| Predictions["Predictions"]
        Predictions --> |"OutputFeature.postprocess_predictions()"| PostprocessedPredictions["Postprocessed Predictions"]
    end
```

Sources:
- [ludwig/features/base_feature.py:414-435]()
- [ludwig/features/base_feature.py:262-292]()
- [ludwig/features/base_feature.py:357-371]()

### Pipeline Stages

1. **Preprocessing**:
   - Data type casting: Convert raw data to appropriate types
   - Metadata extraction: Build vocabularies, compute statistics
   - Data transformation: Tokenize text, convert categories to indices, etc.

2. **Encoding**:
   - Apply feature-specific encoders (embeddings, projections, etc.)
   - Transform preprocessed data into tensor representations

3. **Model Processing**:
   - Process encoded data through model architecture
   - Generate raw model outputs

4. **Decoding**:
   - Convert model outputs to logits
   - Transform logits to predictions
   - Calculate loss for training

5. **Postprocessing**:
   - Convert numerical predictions to human-readable format
   - Format predictions for output

## Supported Feature Types

Ludwig supports a wide range of feature types for different data modalities:

| Feature Type | Input | Output | Description | Source |
|--------------|:-----:|:------:|-------------|--------|
| Text | ✓ | ✓ | Text data (sentences, paragraphs) | [ludwig/features/text_feature.py]() |
| Binary | ✓ | ✓ | Binary/boolean values | [ludwig/features/binary_feature.py]() |
| Sequence | ✓ | ✓ | Sequences of tokens | [ludwig/features/sequence_feature.py]() |
| Category | ✓ | ✓ | Categorical values | [ludwig/features/category_feature.py]() |
| Vector | ✓ | ✓ | Fixed-size vectors | [ludwig/features/vector_feature.py]() |
| Set | ✓ | ✓ | Sets of tokens (unordered, no duplicates) | [ludwig/features/set_feature.py]() |
| Bag | ✓ | - | Bags of tokens (unordered, with duplicates) | [ludwig/features/bag_feature.py]() |
| Date | ✓ | - | Date/time values | [ludwig/features/date_feature.py]() |
| Timeseries | ✓ | ✓ | Time series data | [ludwig/features/timeseries_feature.py]() |
| H3 | ✓ | - | H3 geospatial indices | [ludwig/features/h3_feature.py]() |

Each feature type implements specific preprocessing, encoding, and decoding logic tailored to its data characteristics.

## TorchScript Support for Deployment

For production deployment, Ludwig provides TorchScript-compatible modules that encapsulate the feature processing logic:

```mermaid
graph TD
    RawInput["Raw Input"] --> PreprocessingModule["Feature Preprocessing Module"]
    PreprocessingModule --> ModelInput["Model Input"]
    ModelInput --> Model["Torchscript Model"]
    Model --> ModelOutput["Model Output"]
    ModelOutput --> PredictionModule["Feature Prediction Module"]
    PredictionModule --> Predictions["Predictions"]
    Predictions --> PostprocessingModule["Feature Postprocessing Module"]
    PostprocessingModule --> FormattedOutput["Formatted Output"]
```

Sources:
- [ludwig/features/sequence_feature.py:61-141]()
- [ludwig/features/binary_feature.py:47-68]()
- [ludwig/features/binary_feature.py:95-114]()
- [ludwig/features/binary_feature.py:71-92]()

### TorchScript Modules

1. **Preprocessing Modules** (e.g., `_SequencePreprocessing`, `_BinaryPreprocessing`):
   - Convert raw input data to tensor format
   - Implement feature-specific preprocessing logic
   - Created via `create_preproc_module()`

2. **Prediction Modules** (e.g., `_SequencePredict`, `_BinaryPredict`):
   - Convert model output logits to predictions
   - Implement feature-specific prediction logic
   - Created via `create_predict_module()`

3. **Postprocessing Modules** (e.g., `_SequencePostprocessing`, `_BinaryPostprocessing`):
   - Format predictions for human-readable output
   - Implement feature-specific formatting logic
   - Created via `create_postproc_module()`

## Example Feature Implementation: Binary Feature

The Binary Feature implementation demonstrates how the Feature System works in practice:

```mermaid
classDiagram
    BaseFeatureMixin <|-- BinaryFeatureMixin
    InputFeature <|-- BinaryInputFeature
    OutputFeature <|-- BinaryOutputFeature
    BinaryFeatureMixin --|> BinaryInputFeature
    BinaryFeatureMixin --|> BinaryOutputFeature
    
    class BinaryFeatureMixin {
        +type(): BINARY
        +cast_column()
        +get_feature_meta()
        +add_feature_data()
    }
    
    class BinaryInputFeature {
        +forward()
        +input_shape
        +output_shape
        +create_preproc_module()
    }
    
    class BinaryOutputFeature {
        +logits()
        +predictions()
        +create_predict_module()
        +postprocess_predictions()
        +threshold
    }
    
    class _BinaryPreprocessing {
        +forward()
    }
    
    class _BinaryPredict {
        +forward()
        +threshold
    }
    
    class _BinaryPostprocessing {
        +forward()
    }
    
    BinaryInputFeature --> _BinaryPreprocessing: creates
    BinaryOutputFeature --> _BinaryPredict: creates
    BinaryOutputFeature --> _BinaryPostprocessing: creates
```

Sources:
- [ludwig/features/binary_feature.py:117-142]()
- [ludwig/features/binary_feature.py:205-261]()
- [ludwig/features/binary_feature.py:264-398]()
- [ludwig/features/binary_feature.py:47-68]()
- [ludwig/features/binary_feature.py:95-114]()
- [ludwig/features/binary_feature.py:71-92]()

### BinaryFeatureMixin

The `BinaryFeatureMixin` implements binary-specific preprocessing:
- `cast_column()`: Converts values to boolean
- `get_feature_meta()`: Extracts mappings between string representations and boolean values
- `add_feature_data()`: Converts data to boolean values

### BinaryInputFeature

The `BinaryInputFeature` handles encoding of binary data:
- `forward()`: Passes binary values through an encoder
- `create_preproc_module()`: Creates a `_BinaryPreprocessing` module for TorchScript

### BinaryOutputFeature

The `BinaryOutputFeature` handles decoding and prediction:
- `logits()`: Converts hidden states to binary logits
- `predictions()`: Applies a threshold to logits to get binary predictions
- `postprocess_predictions()`: Formats binary predictions as True/False or custom labels
- `create_predict_module()`: Creates a `_BinaryPredict` module for TorchScript
- `create_postproc_module()`: Creates a `_BinaryPostprocessing` module for TorchScript

## Extending the Feature System

To add a new feature type to Ludwig, you need to:

1. Create a new feature mixin class that inherits from `BaseFeatureMixin`
2. Implement the required methods: `type()`, `cast_column()`, `get_feature_meta()`, and `add_feature_data()`
3. Create input and/or output feature classes that inherit from both the mixin and `InputFeature`/`OutputFeature`
4. Implement TorchScript-compatible preprocessing, prediction, and postprocessing modules

The modular design of the Feature System makes it straightforward to add support for new data types while leveraging the existing infrastructure.

---

