<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 9 Python API and tf.function · fetched 2026-11-17 -->

# Python API and tf.function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/core/common_runtime/eager/copy_to_device_node.h](tensorflow/core/common_runtime/eager/copy_to_device_node.h)
- [tensorflow/core/common_runtime/eager/execute_node.h](tensorflow/core/common_runtime/eager/execute_node.h)
- [tensorflow/core/common_runtime/eager/kernel_and_device_test.cc](tensorflow/core/common_runtime/eager/kernel_and_device_test.cc)
- [tensorflow/core/util/BUILD](tensorflow/core/util/BUILD)
- [tensorflow/core/util/managed_stack_trace.h](tensorflow/core/util/managed_stack_trace.h)
- [tensorflow/python/client/BUILD](tensorflow/python/client/BUILD)
- [tensorflow/python/client/pywrap_tf_session.py](tensorflow/python/client/pywrap_tf_session.py)
- [tensorflow/python/client/tf_session_wrapper.cc](tensorflow/python/client/tf_session_wrapper.cc)
- [tensorflow/python/eager/BUILD](tensorflow/python/eager/BUILD)
- [tensorflow/python/eager/def_function.py](tensorflow/python/eager/def_function.py)
- [tensorflow/python/eager/function.py](tensorflow/python/eager/function.py)
- [tensorflow/python/eager/polymorphic_function/BUILD](tensorflow/python/eager/polymorphic_function/BUILD)
- [tensorflow/python/eager/polymorphic_function/polymorphic_function.py](tensorflow/python/eager/polymorphic_function/polymorphic_function.py)
- [tensorflow/python/eager/pywrap_tfe.h](tensorflow/python/eager/pywrap_tfe.h)
- [tensorflow/python/eager/pywrap_tfe_src.cc](tensorflow/python/eager/pywrap_tfe_src.cc)
- [tensorflow/python/framework/BUILD](tensorflow/python/framework/BUILD)
- [tensorflow/python/framework/auto_control_deps_test.py](tensorflow/python/framework/auto_control_deps_test.py)
- [tensorflow/python/framework/error_interpolation.py](tensorflow/python/framework/error_interpolation.py)
- [tensorflow/python/framework/error_interpolation_test.py](tensorflow/python/framework/error_interpolation_test.py)
- [tensorflow/python/framework/errors_impl.py](tensorflow/python/framework/errors_impl.py)
- [tensorflow/python/framework/function_test.py](tensorflow/python/framework/function_test.py)
- [tensorflow/python/framework/importer_test.py](tensorflow/python/framework/importer_test.py)
- [tensorflow/python/framework/meta_graph_test.py](tensorflow/python/framework/meta_graph_test.py)
- [tensorflow/python/framework/ops.py](tensorflow/python/framework/ops.py)
- [tensorflow/python/framework/ops_test.py](tensorflow/python/framework/ops_test.py)
- [tensorflow/python/keras/legacy_tf_layers/base.py](tensorflow/python/keras/legacy_tf_layers/base.py)
- [tensorflow/python/keras/legacy_tf_layers/convolutional.py](tensorflow/python/keras/legacy_tf_layers/convolutional.py)
- [tensorflow/python/keras/legacy_tf_layers/core.py](tensorflow/python/keras/legacy_tf_layers/core.py)
- [tensorflow/python/keras/legacy_tf_layers/pooling.py](tensorflow/python/keras/legacy_tf_layers/pooling.py)
- [tensorflow/python/keras/legacy_tf_layers/variable_scope_shim.py](tensorflow/python/keras/legacy_tf_layers/variable_scope_shim.py)
- [tensorflow/python/tools/api/generator/api_init_files.bzl](tensorflow/python/tools/api/generator/api_init_files.bzl)
- [tensorflow/python/tools/api/generator/api_init_files_v1.bzl](tensorflow/python/tools/api/generator/api_init_files_v1.bzl)
- [tensorflow/python/types/core.py](tensorflow/python/types/core.py)
- [tensorflow/python/types/distribute.py](tensorflow/python/types/distribute.py)
- [tensorflow/python/util/keras_deps.py](tensorflow/python/util/keras_deps.py)
- [tensorflow/python/util/stack_trace.cc](tensorflow/python/util/stack_trace.cc)
- [tensorflow/python/util/stack_trace.h](tensorflow/python/util/stack_trace.h)
- [tensorflow/python/util/tf_stack.cc](tensorflow/python/util/tf_stack.cc)
- [tensorflow/python/util/tf_stack.py](tensorflow/python/util/tf_stack.py)
- [tensorflow/python/util/tf_stack_test.py](tensorflow/python/util/tf_stack_test.py)
- [tensorflow/tools/api/golden/v1/tensorflow.types.experimental.-function-type.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.types.experimental.-function-type.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.types.experimental.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.types.experimental.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.function.-function.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.function.-function.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.function.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.function.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.__internal__.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.__internal__.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.-distributed-values.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.-distributed-values.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-atomic-function.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-atomic-function.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-callable.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-callable.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-concrete-function.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-concrete-function.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-function-type.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-function-type.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-generic-function.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.-generic-function.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.distributed.-mirrored.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.distributed.-mirrored.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.distributed.-per-replica.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.distributed.-per-replica.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.distributed.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.distributed.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.types.experimental.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.types.experimental.pbtxt)

</details>



TensorFlow’s Python API serves as the primary interface for model development, bridging high-level Python logic with the high-performance C++ core. This layer manages the conversion of Python code into optimized computational graphs, supports eager execution, and exposes a comprehensive suite of mathematical, array manipulation, and control flow operations. It orchestrates the interplay between Python-level abstractions and underlying runtime components through tracing, function polymorphism, and a flexible dispatch system.

---

## Core Architecture and Tracing

The Python API supports two principal execution modes: **Eager Execution** and **Graph Execution**. The transition between these is orchestrated through `tf.function`, a decorator that compiles a Python callable into a statically analyzable TensorFlow graph via a process called **tracing**.

### Tracing and Polymorphic Functions

When a Python function is decorated with `@tf.function`, TensorFlow internally creates a `PolymorphicFunction` object [tensorflow/python/eager/def_function.py:24]() that manages a cache of specialized `ConcreteFunction` instances [tensorflow/python/eager/function.py:26](). Each `ConcreteFunction` corresponds to a graph specialized to a unique signature of input types and shapes as defined by the **trace type system**.

The **TraceType** system generates signatures based on input tensors and data structures to uniquely identify the function variant needed.

Tracing occurs by recording operations executed inside a Python function body into a `FuncGraph` — a subclass of `Graph` [tensorflow/python/framework/func_graph.py:134-161](). The `FuncGraph` captures function inputs, operations, and any external resource captures, converting Python control flow and tensor operations into a graph representation.

At the lowest level, the traced graph is embodied in an `AtomicFunction` that wraps a `FunctionDef` proto representing the compiled function ready for execution [tensorflow/python/eager/function.py:28]().

This layered design allows:
- Specialized graphs for different input shapes or types (polymorphism)
- Reuse of traced graphs through caching
- Seamless integration with eager execution for dynamic behavior

For full details, see the child page [tf.function and Tracing](#9.1).

---

## Python Operation System

The Python API provides a rich ecosystem of operations (`ops`) implemented in Python, wrapping efficient C++ kernels.

### Ops Modules and Implementation

Common ops reside in modules like `math_ops`, `array_ops`, `image_ops`, and `resource_variable_ops` in the `tensorflow/python/ops/` tree. These Python ops often perform:
- Argument type conversions (e.g., Python scalars and NumPy arrays to `EagerTensor`)
- Input validation and shape inference
- Dispatch to specialized implementations depending on argument types

### Dispatch & Overloading

TensorFlow implements a **dispatch system** that handles overloading of ops for different argument types—e.g., `Tensor`, `RaggedTensor`, `SparseTensor`. The `dispatch` decorator enables functions to register distinct implementations that are selected dynamically at runtime based on input types.

### Functional Control Flow (V2)

TensorFlow’s modern control flow ops employ a functional style replacing legacy graph primitives.

- `cond_v2` implements conditional branching by tracing the “true” and “false” branch functions into separate `FuncGraph` instances [tensorflow/python/ops/cond_v2.py:30]().
- `while_v2` implements loops by tracing and composing condition and body functions into loop graphs, also supporting gradient calculations through functional backpropagation [tensorflow/python/ops/while_v2.py:58-67]().

These abstractions enable control flow constructs that work seamlessly in both eager and graph mode.

For further details, see the child page [Core Python Ops](#9.2).

---

## Entity Mapping: Python to Code Entities

The following diagrams illustrate key correspondences between high-level Python concepts and internal code entities in the TensorFlow codebase, bridging **Natural Language Space** to **Code Entity Space**:

### Polymorphic Function Architecture

```mermaid
graph TD
    subgraph "Python User Space"
        UserFunc["@tf.function"]
        Tensors["tf.Tensor / tf.Variable"]
    end

    subgraph "Python Framework (tensorflow/python/framework)"
        PF["PolymorphicFunction (def_function.py)"]
        FG["FuncGraph (func_graph.py)"]
        TS["TraceType & TypeSpec (type_spec.py)"]
    end

    subgraph "C++ Bindings (tensorflow/python/eager)"
        PYW["pywrap_tfe_src.cc"]
        ETH["EagerTensorHandle"]
    end

    UserFunc --> PF
    PF -- "manages cache of" --> FG
    Tensors -- "defined by" --> TS
    PF -- "executes via" --> PYW
    PYW -- "handles" --> ETH
```

### Execution Pipeline for `tf.function`

```mermaid
sequenceDiagram
    participant P as Python Caller
    participant PF as PolymorphicFunction
    participant FG as FuncGraph (Graph Build)
    participant CF as ConcreteFunction (Cached Graph)
    participant C as C++ Runtime (pywrap_tfe_src.cc)

    P->>PF: Call with inputs
    PF->>CF: Cache Lookup by TraceType
    alt Cache Miss
        PF->>FG: Trace Python Function
        FG->>CF: Create ConcreteFunction
        CF->>C: Register Graph & FunctionDef
    else Cache Hit
        PF->>CF: Retrieve Cached Graph
    end
    CF->>C: Execute AtomicFunction
    C-->>P: Return Results
```

Sources:  
- [tensorflow/python/eager/def_function.py:24-28]()  
- [tensorflow/python/eager/function.py:26-28]()  
- [tensorflow/python/framework/func_graph.py:134-161]()  
- [tensorflow/python/eager/pywrap_tfe_src.cc:128-147]()  
- [tensorflow/python/eager/polymorphic_function/polymorphic_function.py:10-60]()

---

## Subtopics

### [tf.function and Tracing](#9.1)

This child page covers the architecture of `polymorphic_function` including `ConcreteFunction` and `AtomicFunction`, the `FuncGraph` construction and lifecycle, the trace type system for input polymorphism, and the role of `auto_control_deps`. It also explains the relationship between traced functions and XLA computations.

### [Core Python Ops](#9.2)

This child page documents the core Python-level operation implementations including math and array ops, image ops, resource variable ops, and integration with NumPy and weak tensors. It covers the parallel-for (`pfor`) vectorization feature, the dispatch decorator system for type-specific overloads, and control flow ops like `while_v2` and `cond_v2`.

---

This page establishes the high-level perspective of TensorFlow’s Python API layer and `tf.function`. For comprehensive technical details, please consult the linked child pages.

Sources:  
- [tensorflow/python/eager/def_function.py:24-28]()  
- [tensorflow/python/eager/function.py:26-28]()  
- [tensorflow/python/framework/func_graph.py:134-161]()  
- [tensorflow/python/eager/pywrap_tfe_src.cc:128-147]()  
- [tensorflow/python/eager/polymorphic_function/polymorphic_function.py:10-60]()  
- [tensorflow/python/ops/cond_v2.py:30]()  
- [tensorflow/python/ops/while_v2.py:58-67]()  
- [tensorflow/python/ops/control_flow_ops.py:45]()

---

