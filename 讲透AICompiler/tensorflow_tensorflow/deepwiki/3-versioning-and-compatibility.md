<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 3 Versioning and Compatibility · fetched 2026-11-17 -->

# Versioning and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/BUILD](tensorflow/BUILD)
- [tensorflow/compiler/jit/ops/BUILD](tensorflow/compiler/jit/ops/BUILD)
- [tensorflow/core/public/version.h](tensorflow/core/public/version.h)
- [tensorflow/python/BUILD](tensorflow/python/BUILD)
- [tensorflow/python/__init__.py](tensorflow/python/__init__.py)
- [tensorflow/python/compat/compat.py](tensorflow/python/compat/compat.py)
- [tensorflow/python/keras/__init__.py](tensorflow/python/keras/__init__.py)
- [tensorflow/python/keras/activations.py](tensorflow/python/keras/activations.py)
- [tensorflow/python/keras/backend_config.py](tensorflow/python/keras/backend_config.py)
- [tensorflow/python/keras/mixed_precision/policy.py](tensorflow/python/keras/mixed_precision/policy.py)
- [tensorflow/python/keras/utils/data_utils.py](tensorflow/python/keras/utils/data_utils.py)
- [tensorflow/python/keras/utils/io_utils.py](tensorflow/python/keras/utils/io_utils.py)
- [tensorflow/python/modules_with_exports.py](tensorflow/python/modules_with_exports.py)
- [tensorflow/python/ops/BUILD](tensorflow/python/ops/BUILD)
- [tensorflow/python/ops/gradients_impl.py](tensorflow/python/ops/gradients_impl.py)
- [tensorflow/python/ops/state_ops.py](tensorflow/python/ops/state_ops.py)
- [tensorflow/python/saved_model/registration/tf_registration_test.py](tensorflow/python/saved_model/registration/tf_registration_test.py)
- [tensorflow/python/tools/api/generator/doc_srcs.py](tensorflow/python/tools/api/generator/doc_srcs.py)
- [tensorflow/python/tpu/ops/tpu_ops.py](tensorflow/python/tpu/ops/tpu_ops.py)
- [tensorflow/python/training/experimental/mixed_precision.py](tensorflow/python/training/experimental/mixed_precision.py)
- [tensorflow/python/training/experimental/mixed_precision_test.py](tensorflow/python/training/experimental/mixed_precision_test.py)
- [tensorflow/tensorflow.bzl](tensorflow/tensorflow.bzl)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.mixed_precision.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.mixed_precision.pbtxt)

</details>





## Purpose and Scope

This document provides a high-level overview of TensorFlow's versioning and compatibility guarantees across serialized computation graphs, checkpoints, API surfaces, and operation definitions. TensorFlow enforces rigorous backward compatibility for saved assets and structured forward compatibility windows for API evolution. 

As a parent page, this document summarizes the core versioning frameworks. For deep technical details, see the child pages:
- [GraphDef Versioning and Forward Compatibility](#3.1)
- [API Surface and Op Registry Goldens](#3.2)

**Sources:** [tensorflow/core/public/version.h:1-112](), [tensorflow/python/compat/compat.py:1-168]()

## Overview: TensorFlow Versioning Architecture

TensorFlow combines multiple subsystems to manage compatibility across releases, ensuring that models trained today can be consumed by older or newer runtimes according to well-defined version constraints.

```mermaid
graph TB
    subgraph "Code Entity Space"
        VersionH["tensorflow/core/public/version.h<br/>TF_GRAPH_DEF_VERSION<br/>TF_CHECKPOINT_VERSION"]
        CompatPy["tensorflow/python/compat/compat.py<br/>tf.compat.forward_compatible()<br/>tf.compat.forward_compatibility_horizon()"]
        OpsPbtxt["tensorflow/core/ops/ops.pbtxt<br/>OpDef Registry"]
        ApiGoldenFiles["tools/api/golden/<br/>*.pbtxt"]
    end
    
    subgraph "Natural Language Space"
        GraphDefSys["GraphDef & Checkpoint Versioning<br/>Backward Compatibility"]
        ForwardSys["Forward Compatibility Window<br/>3-Week Feature Gating"]
        OpRegistrySys["Operation Signature Stability<br/>OpDef Registry"]
        ApiSurfaceSys["Python API Surface Stability<br/>Golden File Enforcement"]
    end
    
    VersionH --> GraphDefSys
    CompatPy --> ForwardSys
    OpsPbtxt --> OpRegistrySys
    ApiGoldenFiles --> ApiSurfaceSys
```
**Sources:** [tensorflow/core/public/version.h:16-112](), [tensorflow/python/compat/compat.py:65-168](), [tensorflow/python/ops/BUILD:1-40](), [tensorflow/python/tools/api/generator/doc_srcs.py:1-144]()

---

## 3.1 GraphDef Versioning and Forward Compatibility

TensorFlow manages backward and forward compatibility through numeric versioning embedded in graph and checkpoint metadata, combined with date-based feature gating in the Python runtime. 

Graph serialization relies on `TF_GRAPH_DEF_VERSION`, `TF_GRAPH_DEF_MIN_CONSUMER`, and `TF_GRAPH_DEF_VERSION_MIN_PRODUCER` defined in [tensorflow/core/public/version.h:94-96]() These fields enforce that consumers verify graph producer versions before execution. Similarly, checkpoint metadata uses `TF_CHECKPOINT_VERSION` to track saved weights [tensorflow/core/public/version.h:110](). To accommodate newer features without breaking older binaries, the Python API utilizes `tf.compat.forward_compatible` inside [tensorflow/python/compat/compat.py:68-125]() to enforce a standard three-week forward compatibility window.

For comprehensive documentation on consumer/producer version checks, bad consumer filtering, `tf.compat.forward_compatible`, and checkpoint sharding versioning, see [GraphDef Versioning and Forward Compatibility](#3.1).

**Sources:** [tensorflow/core/public/version.h:24-112](), [tensorflow/python/compat/compat.py:65-168]()

---

## 3.2 API Surface and Op Registry Goldens

To prevent unintended breaking changes to public APIs and operation signatures, TensorFlow maintains golden-file testing systems and centralized operation definition registries.

Operation signatures are defined declaratively as `OpDef` protocol buffers in `tensorflow/core/ops/ops.pbtxt`, with historical changes tracked under `tensorflow/core/ops/compat/ops_history`. Additionally, Python API surface exports are validated against golden `.pbtxt` files located under `tools/api/golden`, generated using build rules such as `api_init_files.bzl` and metadata helpers like `doc_srcs.py`. The `tf_export` decorator, used throughout the Python codebase (e.g., [tensorflow/python/keras/activations.py:39](), [tensorflow/python/ops/gradients_impl.py:55]()), marks symbols for inclusion in the public API, which are then captured by the API generation process.

```mermaid
graph TD
    subgraph "Python API Generation"
        PythonSource["Python Source Files<br/>(e.g., tensorflow/python/ops/...)"]
        TfExportDecorator["@tf_export<br/>(e.g., tf.compat.forward_compatible)"]
        ApiGenerator["API Generator<br/>(e.g., tensorflow/python/tools/api/generator)"]
        ApiGoldenFiles["API Golden Files<br/>(tools/api/golden/...)"]
    end

    subgraph "C++ Op Registry"
        OpDefProto["OpDef Protocol Buffers<br/>(tensorflow/core/ops/ops.pbtxt)"]
        OpsHistory["Ops History<br/>(tensorflow/core/ops/compat/ops_history)"]
    end

    PythonSource -- "Decorates symbols" --> TfExportDecorator
    TfExportDecorator -- "Collects exported symbols" --> ApiGenerator
    ApiGenerator -- "Generates and validates" --> ApiGoldenFiles
    OpDefProto -- "Defines op signatures" --> OpsHistory
```
**Sources:** [tensorflow/python/tools/api/generator/doc_srcs.py:1-144](), [tensorflow/BUILD:61-76](), [tensorflow/python/keras/activations.py:39](), [tensorflow/python/ops/gradients_impl.py:55]()

For complete details on op signature compatibility checking, history tracking, and API golden file generation, see [API Surface and Op Registry Goldens](#3.2).

---

