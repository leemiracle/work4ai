<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 10 SavedModel and Checkpointing · fetched 2026-11-19 -->

# SavedModel and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/core/example/example.proto](tensorflow/core/example/example.proto)
- [tensorflow/core/example/feature.proto](tensorflow/core/example/feature.proto)
- [tensorflow/core/framework/function.proto](tensorflow/core/framework/function.proto)
- [tensorflow/core/protobuf/saved_object_graph.proto](tensorflow/core/protobuf/saved_object_graph.proto)
- [tensorflow/core/protobuf/struct.proto](tensorflow/core/protobuf/struct.proto)
- [tensorflow/dtensor/python/d_checkpoint.py](tensorflow/dtensor/python/d_checkpoint.py)
- [tensorflow/python/checkpoint/BUILD](tensorflow/python/checkpoint/BUILD)
- [tensorflow/python/checkpoint/checkpoint.py](tensorflow/python/checkpoint/checkpoint.py)
- [tensorflow/python/checkpoint/checkpoint_test.py](tensorflow/python/checkpoint/checkpoint_test.py)
- [tensorflow/python/checkpoint/functional_saver.py](tensorflow/python/checkpoint/functional_saver.py)
- [tensorflow/python/checkpoint/functional_saver_test.py](tensorflow/python/checkpoint/functional_saver_test.py)
- [tensorflow/python/checkpoint/graph_view.py](tensorflow/python/checkpoint/graph_view.py)
- [tensorflow/python/checkpoint/restore.py](tensorflow/python/checkpoint/restore.py)
- [tensorflow/python/checkpoint/restore_test.py](tensorflow/python/checkpoint/restore_test.py)
- [tensorflow/python/checkpoint/save_util.py](tensorflow/python/checkpoint/save_util.py)
- [tensorflow/python/checkpoint/save_util_v1.py](tensorflow/python/checkpoint/save_util_v1.py)
- [tensorflow/python/checkpoint/sharding/BUILD](tensorflow/python/checkpoint/sharding/BUILD)
- [tensorflow/python/checkpoint/sharding/sharding_policies.py](tensorflow/python/checkpoint/sharding/sharding_policies.py)
- [tensorflow/python/checkpoint/sharding/sharding_policies_test.py](tensorflow/python/checkpoint/sharding/sharding_policies_test.py)
- [tensorflow/python/checkpoint/sharding/sharding_util.py](tensorflow/python/checkpoint/sharding/sharding_util.py)
- [tensorflow/python/checkpoint/sharding/sharding_util_test.py](tensorflow/python/checkpoint/sharding/sharding_util_test.py)
- [tensorflow/python/checkpoint/tensor_callable.py](tensorflow/python/checkpoint/tensor_callable.py)
- [tensorflow/python/checkpoint/tensor_callable_test.py](tensorflow/python/checkpoint/tensor_callable_test.py)
- [tensorflow/python/checkpoint/trackable_view.py](tensorflow/python/checkpoint/trackable_view.py)
- [tensorflow/python/checkpoint/trackable_view_test.py](tensorflow/python/checkpoint/trackable_view_test.py)
- [tensorflow/python/checkpoint/util.py](tensorflow/python/checkpoint/util.py)
- [tensorflow/python/distribute/distributed_variable_test.py](tensorflow/python/distribute/distributed_variable_test.py)
- [tensorflow/python/distribute/parallel_device/BUILD](tensorflow/python/distribute/parallel_device/BUILD)
- [tensorflow/python/distribute/sharded_variable.py](tensorflow/python/distribute/sharded_variable.py)
- [tensorflow/python/distribute/sharded_variable_test.py](tensorflow/python/distribute/sharded_variable_test.py)
- [tensorflow/python/distribute/vars_test.py](tensorflow/python/distribute/vars_test.py)
- [tensorflow/python/eager/polymorphic_function/atomic_function.py](tensorflow/python/eager/polymorphic_function/atomic_function.py)
- [tensorflow/python/eager/polymorphic_function/atomic_function_test.py](tensorflow/python/eager/polymorphic_function/atomic_function_test.py)
- [tensorflow/python/eager/polymorphic_function/concrete_function.py](tensorflow/python/eager/polymorphic_function/concrete_function.py)
- [tensorflow/python/eager/polymorphic_function/function_type_utils.py](tensorflow/python/eager/polymorphic_function/function_type_utils.py)
- [tensorflow/python/eager/polymorphic_function/saved_model_exported_concrete.py](tensorflow/python/eager/polymorphic_function/saved_model_exported_concrete.py)
- [tensorflow/python/kernel_tests/template_test.py](tensorflow/python/kernel_tests/template_test.py)
- [tensorflow/python/ops/boosted_trees_ops.py](tensorflow/python/ops/boosted_trees_ops.py)
- [tensorflow/python/ops/template.py](tensorflow/python/ops/template.py)
- [tensorflow/python/saved_model/BUILD](tensorflow/python/saved_model/BUILD)
- [tensorflow/python/saved_model/function_deserialization.py](tensorflow/python/saved_model/function_deserialization.py)
- [tensorflow/python/saved_model/function_serialization.py](tensorflow/python/saved_model/function_serialization.py)
- [tensorflow/python/saved_model/load.py](tensorflow/python/saved_model/load.py)
- [tensorflow/python/saved_model/load_options.py](tensorflow/python/saved_model/load_options.py)
- [tensorflow/python/saved_model/load_test.py](tensorflow/python/saved_model/load_test.py)
- [tensorflow/python/saved_model/load_v1_in_v2.py](tensorflow/python/saved_model/load_v1_in_v2.py)
- [tensorflow/python/saved_model/load_v1_in_v2_test.py](tensorflow/python/saved_model/load_v1_in_v2_test.py)
- [tensorflow/python/saved_model/model_utils/BUILD](tensorflow/python/saved_model/model_utils/BUILD)
- [tensorflow/python/saved_model/nested_structure_coder.py](tensorflow/python/saved_model/nested_structure_coder.py)
- [tensorflow/python/saved_model/nested_structure_coder_test.py](tensorflow/python/saved_model/nested_structure_coder_test.py)
- [tensorflow/python/saved_model/registration/BUILD](tensorflow/python/saved_model/registration/BUILD)
- [tensorflow/python/saved_model/registration/README.md](tensorflow/python/saved_model/registration/README.md)
- [tensorflow/python/saved_model/registration/__init__.py](tensorflow/python/saved_model/registration/__init__.py)
- [tensorflow/python/saved_model/registration/registration.py](tensorflow/python/saved_model/registration/registration.py)
- [tensorflow/python/saved_model/registration/registration_saving_test.py](tensorflow/python/saved_model/registration/registration_saving_test.py)
- [tensorflow/python/saved_model/registration/registration_test.py](tensorflow/python/saved_model/registration/registration_test.py)
- [tensorflow/python/saved_model/registration/test_util.py](tensorflow/python/saved_model/registration/test_util.py)
- [tensorflow/python/saved_model/registration/tf_checkpoint_saver_allowlist.txt](tensorflow/python/saved_model/registration/tf_checkpoint_saver_allowlist.txt)
- [tensorflow/python/saved_model/save.py](tensorflow/python/saved_model/save.py)
- [tensorflow/python/saved_model/save_options.py](tensorflow/python/saved_model/save_options.py)
- [tensorflow/python/saved_model/save_test.py](tensorflow/python/saved_model/save_test.py)
- [tensorflow/python/saved_model/signature_serialization.py](tensorflow/python/saved_model/signature_serialization.py)
- [tensorflow/python/saved_model/tracing_utils.py](tensorflow/python/saved_model/tracing_utils.py)
- [tensorflow/python/saved_model/tracing_utils_test.py](tensorflow/python/saved_model/tracing_utils_test.py)
- [tensorflow/python/trackable/BUILD](tensorflow/python/trackable/BUILD)
- [tensorflow/python/trackable/base.py](tensorflow/python/trackable/base.py)
- [tensorflow/python/trackable/python_state.py](tensorflow/python/trackable/python_state.py)
- [tensorflow/python/trackable/resource.py](tensorflow/python/trackable/resource.py)
- [tensorflow/python/trackable/trackable_utils.py](tensorflow/python/trackable/trackable_utils.py)
- [tensorflow/python/training/saving/BUILD](tensorflow/python/training/saving/BUILD)
- [tensorflow/python/training/saving/functional_saver.py](tensorflow/python/training/saving/functional_saver.py)
- [tensorflow/python/training/saving/saveable_object_util.py](tensorflow/python/training/saving/saveable_object_util.py)
- [tensorflow/python/training/saving/saveable_object_util_test.py](tensorflow/python/training/saving/saveable_object_util_test.py)
- [tensorflow/python/training/training.py](tensorflow/python/training/training.py)
- [tensorflow/tools/api/golden/v1/tensorflow.saved_model.-save-options.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.saved_model.-save-options.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.train.-int64-list.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.train.-int64-list.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.train.experimental.-max-shard-size-policy.-max-shard-size-partitioner.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.train.experimental.-max-shard-size-policy.-max-shard-size-partitioner.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.train.experimental.-max-shard-size-policy.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.train.experimental.-max-shard-size-policy.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.distribute.-sharded-variable.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.distribute.-sharded-variable.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.saved_model.load.-versioned-type-registration.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.saved_model.load.-versioned-type-registration.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.saved_model.load.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.saved_model.load.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.saved_model.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.saved_model.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.tracking.-object-graph-view.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.tracking.-object-graph-view.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.saved_model.-load-options.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.saved_model.-load-options.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.saved_model.-save-options.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.saved_model.-save-options.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.train.-int64-list.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.train.-int64-list.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.train.-trackable-view.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.train.-trackable-view.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.train.experimental.-max-shard-size-policy.-max-shard-size-partitioner.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.train.experimental.-max-shard-size-policy.-max-shard-size-partitioner.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.train.experimental.-max-shard-size-policy.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.train.experimental.-max-shard-size-policy.pbtxt)

</details>



This section documents TensorFlow's core mechanisms for model serialization and state persistence. The primary format, **SavedModel**, provides a language-neutral, hermetic representation of TensorFlow programs, encompassing the computation graphs, variables (checkpointed states), and named signatures for inference. Complementing it, the **Checkpointing** subsystem offers a fine-grained and extensible system to track and persist the state of Python objects derived from the `Trackable` interface.

---

## SavedModel Architecture

A **SavedModel** is stored as a directory containing:

- `saved_model.pb` or `saved_model.pbtxt`: a serialized `MetaGraphDef` protocol buffer describing the graph and associated information.
- `variables/`: a subdirectory holding the checkpoint files that persist model variable values [tensorflow/python/saved_model/builder_impl.py:81-96]().

Model serialization starts from a **Trackable** Python object graph. During a save operation (`tf.saved_model.save`), a breadth-first traversal of object dependencies produces a `SavedObjectGraph` protocol buffer that maps Python objects to their serialized representations. This ensures shared resources, like variables or assets, are uniquely stored once in the SavedModel [tensorflow/python/saved_model/save.py:150-160]().

### Key Components of SavedModel

- **Signatures**: User-defined named functions specifying input and output tensors for serving or inference. Signature serialization and deserialization are handled via dedicated modules [tensorflow/python/saved_model/signature_serialization.py]().

- **Fingerprinting**: Provides unique hash identifiers for SavedModels for consistency, versioning, and tracking the SavedModel's lineage across save/load cycles. Fingerprints are encoded in the SavedModel protocol buffers [tensorflow/python/saved_model/fingerprinting_utils.py, tensorflow/cc/saved_model/fingerprinting.h]().

- **Trackable Objects**: The `Trackable` base class offers tracking of dependencies and variables. It forms the basis of object state serialization in both SavedModel and checkpointing pipelines [tensorflow/python/trackable/base.py](). 

For a comprehensive explanation of the SavedModel directory structure, Python APIs (`tf.saved_model.save` and `tf.saved_model.load`), signature mechanics, function deserialization, and the internal trackable object graph traversal, see the child page **[SavedModel Format and Python API](#10.1)**.

---

## Checkpointing System

Checkpointing focuses on saving and restoring the tangible state of a model—namely, the variable values. Unlike legacy string-based checkpoints, TensorFlow uses an **object-based checkpointing system** where variable paths are tracked through the `Trackable` object graph [tensorflow/python/checkpoint/checkpoint.py:70-90]().

- The **FunctionalSaver** class encapsulates reading and writing checkpoint data in the "Bundle" format. It integrates tightly with the tracking system to serialize variable contents correctly [tensorflow/python/checkpoint/functional_saver.py:1-30]().

- Checkpoints persist data in files like `.index` and `.data-00000-of-00001` under the `variables/` directory inside the SavedModel directory, or independently for training checkpoints [tensorflow/python/checkpoint/checkpoint.py:116-125]().

- The checkpoint system supports advanced features like asynchronous checkpointing, sharding, and restoration with shape validation.

### Checkpoint and SavedModel Relationship

The SavedModel format references checkpoints to hold actual variable tensor values, linking higher-level semantic graph and function information to persistent storage.

```mermaid
graph TD
    subgraph "Python Layer"
        TFCheckpoint["tf.train.Checkpoint"]
        TrackableObjs["Trackable Objects"]
        Variables["tf.Variable"]
        TFCheckpoint -- "tracks" --> TrackableObjs
        TrackableObjs -- "hold state in" --> Variables
    end

    subgraph "Serialization Layer"
        ObjGraph["ObjectGraphView"]
        FuncSaver["FunctionalSaver"]
        ObjGraph -- "traverses dependencies of" --> TrackableObjs
        FuncSaver -- "saves/restores" --> Variables
    end

    subgraph "Disk Storage"
        CheckpointFiles["Checkpoint Files (.index/.data)"]
        SavedModelPB["saved_model.pb"]
        FuncSaver --> CheckpointFiles
        ObjGraph --> SavedModelPB
        SavedModelPB -- "references" --> CheckpointFiles
```
*Sources: [tensorflow/python/saved_model/save.py:100-116](), [tensorflow/python/checkpoint/checkpoint.py:71-90,116-125](), [tensorflow/python/checkpoint/functional_saver.py:1-30]()*


---

## TFRT-based SavedModel Execution

TensorFlow is progressively adopting the **TensorFlow Runtime (TFRT)** as a high-performance, modular execution backend for SavedModels. TFRT enables faster loading, execution, and extensibility compared to legacy execution.

Key TFRT components involved in SavedModel loading and inference include:

- **tfrt_stub::SavedModel**: A C++ runtime interface that loads SavedModels, supporting multiple execution modes. It can load legacy SavedModels or those transformed for the TFRT environment [tensorflow/core/tfrt/saved_model/saved_model.cc:15-17]().

- **GraphExecutor**: Manages the lifecycle of a loaded SavedModel including MLIR-based import, compilation to BEF (Binary Executable Format) or MLRT bytecode, and runtime execution [tensorflow/core/tfrt/graph_executor/graph_executor.cc:15-16]().

- **MLIR Import Pipeline**: Converts TensorFlow `GraphDef` representations into MLIR dialects, enabling optimization and lowering to runtime-compatible kernels [tensorflow/compiler/mlir/tfrt/translate/import_model.cc:16-17]().

- **Kernel Execution**: Supports dispatch to the TFRT HostContext or specialized kernels via the MLRT (Machine Learning Runtime) system, with possibilities for ahead-of-time (AOT) compilation and integration with IFRT (Interface for Runtime Distributed TensorFlow) serving [tensorflow/core/tfrt/saved_model/saved_model.cc:74-81]().

This runtime path underpins efficient SavedModel serving and deployment and coexists with the Python/C++ loader and checkpoint systems.

For detailed TFRT execution internals, including graph executor, kernel dispatch, MLIR transform passes, and IFRT integration, see **[TFRT SavedModel Execution](#10.2)**.

---

## System Map: From Python API to Load and Execution

This diagram links high-level Python constructs to the core C++ runtime components involved in SavedModel loading and execution.

```mermaid
graph LR
    subgraph "Python API Layer"
        PySave["tf.saved_model.save()"]
        PyLoad["tf.saved_model.load()"]
    end

    subgraph "SavedModel C++ Layer"
        SavedModelBundle["tensorflow::SavedModelBundle"]
        TFRTStubSavedModel["tfrt_stub::SavedModel"]
    end

    subgraph "Runtime Execution"
        GraphExecutor["tensorflow::tfrt_stub::GraphExecutor"]
        MLRTExecutable["mlrt::LoadedExecutable"]
        FallbackState["tensorflow::tfrt_stub::FallbackState"]
    end

    PyLoad --> SavedModelBundle
    SavedModelBundle --> TFRTStubSavedModel
    TFRTStubSavedModel --> GraphExecutor
    GraphExecutor --> MLRTExecutable
    GraphExecutor --> FallbackState
```
*Sources: [tensorflow/core/tfrt/saved_model/saved_model.h:89-130](), [tensorflow/core/tfrt/graph_executor/graph_executor.h:63-70](), [tensorflow/core/tfrt/fallback/fallback_state.h:1-20]()*


---

## Related Subsystems

| Subsystem                  | Relation to SavedModel                                      |
|----------------------------|-------------------------------------------------------------|
| **Grappler**               | Performs graph optimizations (e.g., constant folding) during model save/load to optimize graph structure [tensorflow/core/tfrt/graph_executor/graph_executor.cc:73-85](). |
| **tf.data Pipeline**       | Dataset state and iterators are checkpointed with models to enable training resumption and serving [tensorflow/python/saved_model/load_test.py:36-37](). |
| **IFRT (Interface for Runtime)** | Provides abstraction to distribute model execution for serving via TFRT [tensorflow/core/tfrt/saved_model/saved_model.cc:74-75](). |
| **Fingerprinting**         | Generates and validates unique identifiers for SavedModels to ensure compatibility and version tracking [tensorflow/python/saved_model/fingerprinting_utils.py]() and [tensorflow/cc/saved_model/fingerprinting.h](). |

---

This page provides a high-level overview of the SavedModel and Checkpointing systems and their relationship to the TFRT runtime execution path. For in-depth descriptions and technical details, please refer to the child pages:

- **[SavedModel Format and Python API](#10.1)**
- **[TFRT SavedModel Execution](#10.2)**

---

### References

- tensorflow/python/saved_model/save.py  
- tensorflow/python/saved_model/builder_impl.py  
- tensorflow/python/checkpoint/checkpoint.py  
- tensorflow/python/checkpoint/functional_saver.py  
- tensorflow/python/saved_model/load.py  
- tensorflow/core/tfrt/saved_model/saved_model.cc  
- tensorflow/core/tfrt/graph_executor/graph_executor.cc  
- tensorflow/core/tfrt/saved_model/saved_model.h  
- tensorflow/core/tfrt/graph_executor/graph_executor.h  
- tensorflow/core/tfrt/fallback/fallback_state.h  
- tensorflow/python/saved_model/signature_serialization.py  
- tensorflow/python/saved_model/fingerprinting_utils.py  
- tensorflow/python/trackable/base.py  

*Sources: All listed files above*

---

