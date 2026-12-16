<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 5 Model Conversion · fetched 2026-11-17 -->

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cmake/ctranslate2Config.cmake](cmake/ctranslate2Config.cmake)
- [docs/conversion.md](docs/conversion.md)
- [docs/guides/opennmt_py.md](docs/guides/opennmt_py.md)
- [docs/index.rst](docs/index.rst)
- [docs/memory.md](docs/memory.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/speech_recognition.md](docs/speech_recognition.md)
- [python/ctranslate2/converters/converter.py](python/ctranslate2/converters/converter.py)
- [python/ctranslate2/converters/fairseq.py](python/ctranslate2/converters/fairseq.py)
- [python/ctranslate2/converters/opennmt_py.py](python/ctranslate2/converters/opennmt_py.py)
- [python/ctranslate2/converters/opennmt_tf.py](python/ctranslate2/converters/opennmt_tf.py)
- [python/ctranslate2/converters/utils.py](python/ctranslate2/converters/utils.py)
- [python/ctranslate2/specs/__init__.py](python/ctranslate2/specs/__init__.py)
- [python/ctranslate2/specs/model_spec.py](python/ctranslate2/specs/model_spec.py)

</details>



Model conversion is the entry point to using CTranslate2. It transforms models from training frameworks into CTranslate2's optimized binary format, enabling efficient inference across different hardware backends. The conversion process reads model weights and architecture from the source framework, maps them to CTranslate2's internal representation through `ModelSpec` classes, applies optimizations like quantization and weight aliasing, and serializes the result to disk [docs/conversion.md:1-4]().

For details on the conversion pipeline internals, see [Conversion Pipeline and ModelSpec](#5.1). For framework-specific conversion details, see [Transformers Converter](#5.2) and [Other Converters](#5.3). For using converted models at runtime, see [Model Loading and Initialization](#3.1).

## Supported Frameworks

CTranslate2 provides converters for the following training frameworks:

| Framework | Converter Class | Primary Use Case |
|-----------|----------------|------------------|
| Hugging Face Transformers | `TransformersConverter` | Wide variety of architectures (BART, T5, GPT, Llama, etc.) |
| OpenNMT-py | `OpenNMTPyConverter` | PyTorch-based sequence-to-sequence models [python/ctranslate2/converters/opennmt_py.py:163-164]() |
| OpenNMT-tf | `OpenNMTTFConverter` | TensorFlow-based sequence-to-sequence models [python/ctranslate2/converters/opennmt_tf.py:18-19]() |
| Fairseq | `FairseqConverter` | Facebook's sequence modeling toolkit [python/ctranslate2/converters/fairseq.py:104-105]() |
| Marian | Via `TransformersConverter` | Neural machine translation models |
| OPUS-MT | Via `TransformersConverter` | Pre-trained translation models [docs/quickstart.md:94-94]() |

Each converter implements the abstract `Converter` base class defined in [python/ctranslate2/converters/converter.py:11-109]().

Sources: [python/ctranslate2/converters/converter.py:11-109](), [python/ctranslate2/converters/opennmt_py.py:163-175](), [python/ctranslate2/converters/opennmt_tf.py:18-70](), [python/ctranslate2/converters/fairseq.py:104-140](), [docs/conversion.md:5-15]()

## Conversion Workflow

Title: High-level model conversion workflow from source framework to CTranslate2 format

```mermaid
flowchart TB
    subgraph Input["Source Model"]
        Framework["Framework Model<br/>(PyTorch, TensorFlow, etc.)"]
        Weights["Model Weights"]
        Vocab["Vocabularies"]
        Config["Configuration"]
    end

    subgraph Conversion["Conversion Process"]
        Converter["Converter._load()"]
        ModelSpec["ModelSpec hierarchy<br/>(TransformerSpec, etc.)"]
        Validate["ModelSpec.validate()"]
        Optimize["ModelSpec.optimize()"]
    end

    subgraph Output["CTranslate2 Model"]
        Binary["model.bin"]
        JSON["config.json"]
        VocabFiles["vocabulary files"]
    end

    Framework --> Converter
    Weights --> Converter
    Config --> Converter
    Vocab --> Converter
    
    Converter --> ModelSpec
    ModelSpec --> Validate
    Validate --> Optimize
    
    Optimize --> Binary
    Optimize --> JSON
    Optimize --> VocabFiles
```

The conversion follows these steps:

1. **Load**: The converter's `_load()` method reads the source model, extracting weights, configuration, and vocabularies [python/ctranslate2/converters/converter.py:89-89]().
2. **Map**: Model parameters are mapped to a `ModelSpec` hierarchy that defines CTranslate2's expected variable layout [python/ctranslate2/specs/model_spec.py:1-4]().
3. **Validate**: The `validate()` method ensures all required weights are set and types are correct [python/ctranslate2/specs/model_spec.py:101-141]().
4. **Optimize**: The `optimize()` method applies quantization and variable aliasing to reduce model size and improve performance [python/ctranslate2/specs/model_spec.py:262-273]().
5. **Serialize**: The `save()` method writes the binary model file and configuration to the output directory [python/ctranslate2/specs/model_spec.py:364-380]().

Sources: [python/ctranslate2/converters/converter.py:57-105](), [python/ctranslate2/specs/model_spec.py:101-141](), [python/ctranslate2/specs/model_spec.py:169-273](), [python/ctranslate2/specs/model_spec.py:364-380]()

## Converter and ModelSpec Classes

Title: Converter class hierarchy and relationship to ModelSpec classes

```mermaid
classDiagram
    class Converter {
        <<abstract>>
        +convert(output_dir, vmap, quantization, force) str
        +convert_from_args(args) str
        #_load() ModelSpec
    }
    
    class OpenNMTPyConverter {
        -_model_path: str
        +__init__(model_path)
        #_load() ModelSpec
    }
    
    class OpenNMTTFConverter {
        -_model
        +from_config(config, ...) OpenNMTTFConverter
        #_load() ModelSpec
    }
    
    class FairseqConverter {
        -_model_path: str
        -_data_dir: str
        +__init__(model_path, data_dir, ...)
        #_load() ModelSpec
    }
    
    class ModelSpec {
        <<abstract>>
        +name: str
        +revision: int
        +config: ModelConfig
        +validate() void
        +optimize(quantization) void
        +save(output_dir) void
    }
    
    class SequenceToSequenceModelSpec {
        #_vocabularies: dict
        +register_source_vocabulary(tokens)
        +register_target_vocabulary(tokens)
    }
    
    class LanguageModelSpec {
        #_vocabulary: list
        +register_vocabulary(tokens)
    }
    
    class TransformerSpec {
        +encoder: TransformerEncoderSpec
        +decoder: TransformerDecoderSpec
    }
    
    Converter <|-- OpenNMTPyConverter
    Converter <|-- OpenNMTTFConverter
    Converter <|-- FairseqConverter
    
    ModelSpec <|-- SequenceToSequenceModelSpec
    ModelSpec <|-- LanguageModelSpec
    SequenceToSequenceModelSpec <|-- TransformerSpec
    
    OpenNMTPyConverter ..> ModelSpec : creates
    OpenNMTTFConverter ..> ModelSpec : creates
    FairseqConverter ..> ModelSpec : creates
```

Each `Converter` subclass:
- Loads models from its specific framework format via `_load()` [python/ctranslate2/converters/converter.py:107-109]().
- Maps weights to the appropriate `ModelSpec` subclass.
- Handles framework-specific parameter naming and transformations like fusing linear layers [python/ctranslate2/converters/utils.py:4-36]().

Each `ModelSpec` subclass:
- Defines the expected variable layout for a model type [python/ctranslate2/specs/model_spec.py:1-4]().
- Stores model weights as nested `LayerSpec` hierarchies [python/ctranslate2/specs/model_spec.py:98-100]().
- Manages vocabularies and configuration [python/ctranslate2/specs/model_spec.py:323-374]().

Sources: [python/ctranslate2/converters/converter.py:11-109](), [python/ctranslate2/specs/model_spec.py:98-100](), [python/ctranslate2/specs/model_spec.py:323-618](), [python/ctranslate2/converters/utils.py:4-36]()

## Key Conversion Concepts

### ModelSpec Hierarchy

The `ModelSpec` class hierarchy defines the expected variable layout. In the Python code, a model specification is represented as nested `LayerSpec` objects, where intermediate objects define weight scopes and leaf objects define weight names and values [docs/conversion.md:63-65]().

Title: ModelSpec class hierarchy for different model architectures

```mermaid
graph TB
    LayerSpec["LayerSpec<br/>Base class for all specifications"]
    
    ModelSpec["ModelSpec<br/>Top-level specification"]
    
    SeqToSeq["SequenceToSequenceModelSpec<br/>Encoder-decoder models"]
    LM["LanguageModelSpec<br/>Decoder-only models"]
    
    TransSpec["TransformerSpec<br/>Transformer encoder-decoder"]
    TransDecSpec["TransformerDecoderModelSpec<br/>Transformer decoder-only"]
    WhisperSpec["WhisperSpec<br/>Speech recognition"]
    
    LayerSpec --> ModelSpec
    ModelSpec --> SeqToSeq
    ModelSpec --> LM
    
    SeqToSeq --> TransSpec
    SeqToSeq --> WhisperSpec
    LM --> TransDecSpec
```

The spec hierarchy allows for complex architectures. For example, `TransformerSpec` contains `TransformerEncoderSpec` and `TransformerDecoderSpec` [python/ctranslate2/specs/transformer_spec.py](). See [Conversion Pipeline and ModelSpec](#5.1) for details on the spec structure and variable management.

Sources: [python/ctranslate2/specs/model_spec.py:98-278](), [python/ctranslate2/specs/model_spec.py:323-618](), [python/ctranslate2/specs/__init__.py:1-19]()

### Weight Mapping and Fusing

Converters map source framework weights to CTranslate2's variable names. This often involves transformations like fusing separate linear layers into one to optimize execution [python/ctranslate2/converters/utils.py:4-36](). For example, `fuse_linear` can concatenate multiple projection weights (like Q, K, V) into a single tensor [python/ctranslate2/converters/utils.py:17-17]().

Sources: [python/ctranslate2/converters/utils.py:4-36](), [python/ctranslate2/converters/opennmt_py.py:289-315]()

### Optimization

The `ModelSpec.optimize()` method applies two key optimizations before saving [python/ctranslate2/specs/model_spec.py:262-273]():

1. **Variable Aliasing**: Identifies duplicate weights (e.g., shared embeddings) and creates aliases to save disk space and memory [python/ctranslate2/specs/model_spec.py:169-189]().
2. **Weight Quantization**: Converts weights to lower precision formats (e.g., INT8, FP16) [python/ctranslate2/specs/model_spec.py:191-260]().

Sources: [python/ctranslate2/specs/model_spec.py:169-273]()

## Quantization Options

The converters support several quantization schemes to reduce model size and accelerate execution [docs/conversion.md:31-33](). Supported types include:

| Type | Description |
|------|-------------|
| `int8` | 8-bit integer quantization |
| `int16` | 16-bit integer quantization |
| `float16` | Half-precision floating point |
| `bfloat16` | Brain floating point |
| `int8_float16` | INT8 weights with FP16 compute |

Quantization is applied during the `optimize()` phase of conversion [python/ctranslate2/specs/model_spec.py:191-260](). For details, see [Quantization](#6.3).

Sources: [python/ctranslate2/specs/model_spec.py:27-36](), [python/ctranslate2/specs/model_spec.py:191-260]()

## Output Directory Structure

The conversion produces a directory containing everything needed for inference [docs/conversion.md:16-18]():

- `model.bin`: Optimized binary weights and architecture [docs/conversion.md:22-22]().
- `config.json`: Model configuration and metadata [docs/conversion.md:21-21]().
- `source_vocabulary.json` / `target_vocabulary.json`: Vocabulary files for the model [docs/conversion.md:23-24]().

Title: Files created during model conversion and their purposes

```mermaid
graph TB
    OutputDir["output_dir/"]
    
    ModelBin["model.bin<br/>Binary weights and architecture"]
    ConfigJson["config.json<br/>Runtime configuration"]
    
    Vocab["Vocabulary files"]
    SourceVocab["source_vocabulary.json"]
    TargetVocab["target_vocabulary.json"]
    SharedVocab["shared_vocabulary.json"]
    
    OutputDir --> ModelBin
    OutputDir --> ConfigJson
    OutputDir --> Vocab
    
    Vocab --> SourceVocab
    Vocab --> TargetVocab
    Vocab --> SharedVocab
```

The binary file uses a simple serialization format defined by `CURRENT_BINARY_VERSION = 6` [python/ctranslate2/specs/model_spec.py:25](). See [Conversion Pipeline and ModelSpec](#5.1) for serialization details.

Sources: [docs/conversion.md:16-25](), [python/ctranslate2/specs/model_spec.py:25](), [python/ctranslate2/specs/model_spec.py:364-380]()

---

