<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tfjs · page 4 Model Conversion and Loading · fetched 2026-11-17 -->

# Model Conversion and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [e2e/integration_tests/metadata.py](e2e/integration_tests/metadata.py)
- [tfjs-converter/python/tensorflowjs/converters/BUILD.bazel](tfjs-converter/python/tensorflowjs/converters/BUILD.bazel)
- [tfjs-converter/python/tensorflowjs/converters/common.py](tfjs-converter/python/tensorflowjs/converters/common.py)
- [tfjs-converter/python/tensorflowjs/converters/converter.py](tfjs-converter/python/tensorflowjs/converters/converter.py)
- [tfjs-converter/python/tensorflowjs/converters/converter_test.py](tfjs-converter/python/tensorflowjs/converters/converter_test.py)
- [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py](tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py)
- [tfjs-converter/python/tensorflowjs/converters/fuse_prelu_test.py](tfjs-converter/python/tensorflowjs/converters/fuse_prelu_test.py)
- [tfjs-converter/python/tensorflowjs/converters/generate_test_model.py](tfjs-converter/python/tensorflowjs/converters/generate_test_model.py)
- [tfjs-converter/python/tensorflowjs/converters/graph_rewrite_util.py](tfjs-converter/python/tensorflowjs/converters/graph_rewrite_util.py)
- [tfjs-converter/python/tensorflowjs/converters/keras_tfjs_loader.py](tfjs-converter/python/tensorflowjs/converters/keras_tfjs_loader.py)
- [tfjs-converter/python/tensorflowjs/converters/normalize_bias_add.py](tfjs-converter/python/tensorflowjs/converters/normalize_bias_add.py)
- [tfjs-converter/python/tensorflowjs/converters/normalize_bias_add_test.py](tfjs-converter/python/tensorflowjs/converters/normalize_bias_add_test.py)
- [tfjs-converter/python/tensorflowjs/converters/tf_module_mapper.py](tfjs-converter/python/tensorflowjs/converters/tf_module_mapper.py)
- [tfjs-converter/python/tensorflowjs/converters/tf_module_mapper_test.py](tfjs-converter/python/tensorflowjs/converters/tf_module_mapper_test.py)
- [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py](tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py)
- [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2_test.py](tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2_test.py)
- [tfjs-converter/python/tensorflowjs/converters/wizard.py](tfjs-converter/python/tensorflowjs/converters/wizard.py)
- [tfjs-converter/python/tensorflowjs/converters/wizard_test.py](tfjs-converter/python/tensorflowjs/converters/wizard_test.py)
- [tfjs-converter/python/test_nightly_pip_package.py](tfjs-converter/python/test_nightly_pip_package.py)
- [tfjs-converter/python/test_pip_package.py](tfjs-converter/python/test_pip_package.py)
- [tfjs-converter/src/executor/graph_model.ts](tfjs-converter/src/executor/graph_model.ts)
- [tfjs-converter/src/executor/graph_model_test.ts](tfjs-converter/src/executor/graph_model_test.ts)
- [tfjs-core/src/io/http.ts](tfjs-core/src/io/http.ts)
- [tfjs-core/src/io/io.ts](tfjs-core/src/io/io.ts)
- [tfjs-core/src/io/io_utils.ts](tfjs-core/src/io/io_utils.ts)
- [tfjs-core/src/io/io_utils_test.ts](tfjs-core/src/io/io_utils_test.ts)
- [tfjs-core/src/io/progress.ts](tfjs-core/src/io/progress.ts)
- [tfjs-core/src/io/router_registry_test.ts](tfjs-core/src/io/router_registry_test.ts)
- [tfjs-core/src/io/types.ts](tfjs-core/src/io/types.ts)
- [tfjs-core/src/io/weights_loader.ts](tfjs-core/src/io/weights_loader.ts)
- [tfjs-core/src/io/weights_loader_test.ts](tfjs-core/src/io/weights_loader_test.ts)
- [tfjs-node/python/int64_model.py](tfjs-node/python/int64_model.py)
- [tfjs-node/python/unint8_model.py](tfjs-node/python/unint8_model.py)

</details>



This document covers the TensorFlow.js model conversion system and model loading mechanisms. The conversion system transforms TensorFlow models from various formats (SavedModel, Keras H5, Keras v3, TensorFlow Hub modules) into web-compatible formats that can be loaded and executed in browsers or Node.js environments. For information about the runtime execution of these converted models, see [Core Architecture](#2).

The system consists of two main components: a Python-based conversion pipeline that performs the actual model transformation, and JavaScript APIs for loading the converted models in web environments.

## Conversion System Architecture

The TensorFlow.js conversion system follows a modular architecture where different input formats are processed through format-specific converters that ultimately produce standardized web-friendly outputs.

```mermaid
graph TB
    subgraph "Input Formats"
        SM["tf_saved_model"]
        H5["keras (HDF5)"]
        V3["keras_keras (.keras)"]
        HUB["tf_hub"]
        FROZEN["tf_frozen_model"]
        KERAS_SM["keras_saved_model"]
    end
    
    subgraph "Converter Dispatch"
        DISPATCHER["converter.py: dispatch functions"]
        CLI["tensorflowjs_converter CLI"]
        WIZARD["wizard.py"]
    end
    
    subgraph "Format Processors"
        TF_CONV["tf_saved_model_conversion_v2.py"]
        H5_CONV["keras_h5_conversion.py"]
        V3_CONV["dispatch_keras_keras_to_tfjs_layers_model_conversion"]
    end
    
    subgraph "Graph Optimization"
        GRAPPLER["_run_grappler()"]
        FUSE_OPS["fuse_prelu.py, fuse_depthwise_conv2d.py"]
        NORM_OPS["normalize_bias_add.py"]
    end
    
    subgraph "Output Formats"
        GRAPH_MODEL["tfjs_graph_model"]
        LAYERS_MODEL["tfjs_layers_model"]
    end
    
    SM --> TF_CONV
    H5 --> H5_CONV
    V3 --> V3_CONV
    HUB --> TF_CONV
    FROZEN --> TF_CONV
    KERAS_SM --> H5_CONV
    
    DISPATCHER --> TF_CONV
    DISPATCHER --> H5_CONV
    DISPATCHER --> V3_CONV
    CLI --> DISPATCHER
    WIZARD --> DISPATCHER
    
    TF_CONV --> GRAPPLER
    GRAPPLER --> FUSE_OPS
    FUSE_OPS --> NORM_OPS
    
    TF_CONV --> GRAPH_MODEL
    H5_CONV --> LAYERS_MODEL
    V3_CONV --> LAYERS_MODEL
    
    NORM_OPS --> GRAPH_MODEL
```

**Conversion System Component Flow**

Sources: [tfjs-converter/python/tensorflowjs/converters/converter.py:42-103](), [tfjs-converter/python/tensorflowjs/converters/converter.py:105-186](), [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:15-50](), [tfjs-converter/python/tensorflowjs/converters/common.py:41-49]()

## Supported Model Formats

The conversion system supports multiple input and output formats with specific conversion pathways:

| Input Format | Description | Primary Converter | Output Formats |
|-------------|-------------|------------------|----------------|
| `tf_saved_model` | TensorFlow SavedModel | `tf_saved_model_conversion_v2` | `tfjs_graph_model` |
| `keras` | Keras HDF5 files | `keras_h5_conversion` | `tfjs_layers_model`, `tfjs_graph_model` |
| `keras_keras` | Keras v3 (.keras) files | `converter.py` | `tfjs_layers_model` |
| `tf_hub` | TensorFlow Hub modules | `tf_saved_model_conversion_v2` | `tfjs_graph_model` |
| `tf_frozen_model` | Frozen TensorFlow graphs | `tf_saved_model_conversion_v2` | `tfjs_graph_model` |
| `keras_saved_model` | Keras SavedModel format | `keras_h5_conversion` | `tfjs_layers_model` |

Sources: [tfjs-converter/python/tensorflowjs/converters/common.py:41-49](), [tfjs-converter/python/tensorflowjs/converters/converter.py:105-133]()

## Core Conversion Pipeline

The conversion process follows a standardized pipeline regardless of input format, with format-specific preprocessing followed by common optimization and serialization steps. For detailed information on Python-specific tools, see [Python Conversion Tools](#4.2).

### Graph Optimization and Fusion

The conversion pipeline applies several optimization passes to improve model performance:

- **Grappler Integration**: The system integrates TensorFlow's Grappler optimizer through the `_run_grappler()` function [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:123-131](). It includes pruning, constant folding, and arithmetic optimization [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:157-169]().
- **PReLU Fusion**: `fuse_ops_for_prelu()` combines separate Relu, Mul, and Neg operations into single PReLU ops [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py:29-131]().
- **Batch Norm Folding**: `fold_batch_norms.fold_batch_norms()` folds batch normalization parameters into weights of preceding operations [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:172-172]().

Sources: [tfjs-converter/python/tensorflowjs/converters/tf_saved_model_conversion_v2.py:132-211](), [tfjs-converter/python/tensorflowjs/converters/fuse_prelu.py:141-191]()

## Model Loading System

The JavaScript side of the system provides APIs for loading the converted models. For details on loading strategies and GraphModel vs LayersModel, see [Model Formats and Loading](#4.1).

### GraphModel Loading Architecture

The `GraphModel` class in `tfjs-converter` is responsible for loading and executing converted `SavedModel` artifacts.

```mermaid
graph TB
    subgraph "GraphModel (graph_model.ts)"
        LOAD["load()"]
        SYNC["loadSync()"]
        STREAM["loadStreaming()"]
        WMAP["loadWithWeightMap()"]
    end
    
    subgraph "IO System (tfjs-core/io)"
        HTTP["HTTPRequest.load()"]
        DECODE["decodeWeights()"]
        STREAM_DECODE["decodeWeightsStream()"]
    end
    
    LOAD --> HTTP
    HTTP --> SYNC
    HTTP --> STREAM
    SYNC --> DECODE
    STREAM --> STREAM_DECODE
    DECODE --> WMAP
    STREAM_DECODE --> WMAP
```

**GraphModel Loading and Decoding Logic**

Sources: [tfjs-converter/src/executor/graph_model.ts:44-94](), [tfjs-converter/src/executor/graph_model.ts:144-168](), [tfjs-converter/src/executor/graph_model.ts:176-181](), [tfjs-core/src/io/http.ts:188-193]()

### IO Handlers and Protocols

The `tfjs-core` package defines the `IOHandler` interface and implementations for various environments:
- **HTTP**: `HTTPRequest` uses the `fetch` API to retrieve `model.json` and binary weight shards [tfjs-core/src/io/http.ts:35-87]().
- **Decoding**: `decodeWeights` transforms flat `ArrayBuffer` data into a `NamedTensorMap` based on `WeightsManifestEntry` specifications [tfjs-core/src/io/io_utils.ts:119-135]().

Sources: [tfjs-core/src/io/http.ts:138-178](), [tfjs-core/src/io/io_utils.ts:185-210](), [tfjs-core/src/io/types.ts:76-110]()

## Quantization Support

The conversion system supports weight quantization to reduce model size by converting 32-bit floats to smaller types:

| Quantization Type | Flag | DType Mapping |
|------------------|------|-------------|
| Float16 | `QUANTIZATION_TYPE_FLOAT16` | `float16` (2 bytes) |
| UInt16 | `QUANTIZATION_TYPE_UINT16` | `uint16` (2 bytes) |
| UInt8 | `QUANTIZATION_TYPE_UINT8` | `uint8` (1 byte) |

Sources: [tfjs-converter/python/tensorflowjs/converters/common.py:58-61](), [tfjs-core/src/io/types.ts:23-31](), [tfjs-core/src/io/io_utils.ts:142-144]()

---

