<!-- source: DeepWiki mcp.deepwiki.com · repo uxlfoundation/oneDNN · page 5 Graph API and Optimization · fetched 2026-11-17 -->

# Graph API and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/oneapi/dnnl/dnnl_common.h](include/oneapi/dnnl/dnnl_common.h)
- [include/oneapi/dnnl/dnnl_graph.h](include/oneapi/dnnl/dnnl_graph.h)
- [include/oneapi/dnnl/dnnl_graph.hpp](include/oneapi/dnnl/dnnl_graph.hpp)
- [include/oneapi/dnnl/dnnl_graph_ocl.h](include/oneapi/dnnl/dnnl_graph_ocl.h)
- [include/oneapi/dnnl/dnnl_graph_ocl.hpp](include/oneapi/dnnl/dnnl_graph_ocl.hpp)
- [include/oneapi/dnnl/dnnl_graph_sycl.h](include/oneapi/dnnl/dnnl_graph_sycl.h)
- [include/oneapi/dnnl/dnnl_graph_sycl.hpp](include/oneapi/dnnl/dnnl_graph_sycl.hpp)
- [include/oneapi/dnnl/dnnl_graph_types.h](include/oneapi/dnnl/dnnl_graph_types.h)
- [include/oneapi/dnnl/dnnl_ocl.hpp](include/oneapi/dnnl/dnnl_ocl.hpp)
- [include/oneapi/dnnl/dnnl_sycl.hpp](include/oneapi/dnnl/dnnl_sycl.hpp)
- [include/oneapi/dnnl/dnnl_threadpool.hpp](include/oneapi/dnnl/dnnl_threadpool.hpp)
- [src/graph/backend/dnnl/dnnl_backend.cpp](src/graph/backend/dnnl/dnnl_backend.cpp)
- [src/graph/backend/dnnl/dnnl_backend.hpp](src/graph/backend/dnnl/dnnl_backend.hpp)
- [src/graph/backend/dnnl/dnnl_partition_impl.cpp](src/graph/backend/dnnl/dnnl_partition_impl.cpp)
- [src/graph/backend/dnnl/dnnl_partition_impl.hpp](src/graph/backend/dnnl/dnnl_partition_impl.hpp)
- [src/graph/backend/dnnl/passes/memory_planning.hpp](src/graph/backend/dnnl/passes/memory_planning.hpp)
- [src/graph/backend/dnnl/patterns/binary_matmul_binary.cpp](src/graph/backend/dnnl/patterns/binary_matmul_binary.cpp)
- [src/graph/backend/dnnl/patterns/fusions.hpp](src/graph/backend/dnnl/patterns/fusions.hpp)
- [src/graph/backend/dnnl/patterns/pattern_matcher_pass.hpp](src/graph/backend/dnnl/patterns/pattern_matcher_pass.hpp)
- [src/graph/backend/fake/fake_backend.cpp](src/graph/backend/fake/fake_backend.cpp)
- [src/graph/backend/fake/fake_backend.hpp](src/graph/backend/fake/fake_backend.hpp)
- [src/graph/backend/fake/fake_partition_impl.hpp](src/graph/backend/fake/fake_partition_impl.hpp)
- [src/graph/backend/fake/transformation_pass.hpp](src/graph/backend/fake/transformation_pass.hpp)
- [src/graph/interface/c_types_map.hpp](src/graph/interface/c_types_map.hpp)
- [src/graph/interface/graph.cpp](src/graph/interface/graph.cpp)
- [src/graph/interface/graph.hpp](src/graph/interface/graph.hpp)
- [src/graph/interface/logical_tensor.cpp](src/graph/interface/logical_tensor.cpp)
- [src/graph/interface/logical_tensor.hpp](src/graph/interface/logical_tensor.hpp)
- [src/graph/interface/op.cpp](src/graph/interface/op.cpp)
- [src/graph/interface/op.hpp](src/graph/interface/op.hpp)
- [src/graph/interface/op_def.hpp](src/graph/interface/op_def.hpp)
- [src/graph/interface/op_def_constraint.cpp](src/graph/interface/op_def_constraint.cpp)
- [src/graph/interface/op_def_constraint.hpp](src/graph/interface/op_def_constraint.hpp)
- [src/graph/interface/op_schema.cpp](src/graph/interface/op_schema.cpp)
- [src/graph/interface/op_schema.hpp](src/graph/interface/op_schema.hpp)
- [src/graph/interface/opset.hpp](src/graph/interface/opset.hpp)
- [src/graph/interface/partition.cpp](src/graph/interface/partition.cpp)
- [src/graph/interface/partition.hpp](src/graph/interface/partition.hpp)
- [src/graph/interface/partition_impl.hpp](src/graph/interface/partition_impl.hpp)
- [src/graph/interface/shape_infer.cpp](src/graph/interface/shape_infer.cpp)
- [src/graph/interface/shape_infer.hpp](src/graph/interface/shape_infer.hpp)
- [src/graph/interface/tensor.cpp](src/graph/interface/tensor.cpp)
- [src/graph/interface/tensor.hpp](src/graph/interface/tensor.hpp)
- [src/graph/interface/value.hpp](src/graph/interface/value.hpp)
- [src/graph/utils/attribute_value.hpp](src/graph/utils/attribute_value.hpp)
- [src/graph/utils/debug.cpp](src/graph/utils/debug.cpp)
- [src/graph/utils/debug.hpp](src/graph/utils/debug.hpp)
- [src/graph/utils/id.hpp](src/graph/utils/id.hpp)
- [src/graph/utils/pm/dag_check_pass.hpp](src/graph/utils/pm/dag_check_pass.hpp)
- [src/graph/utils/pm/nested_matcher.cpp](src/graph/utils/pm/nested_matcher.cpp)
- [src/graph/utils/pm/nested_matcher.hpp](src/graph/utils/pm/nested_matcher.hpp)
- [src/graph/utils/pm/op_depth_check_pass.hpp](src/graph/utils/pm/op_depth_check_pass.hpp)
- [src/graph/utils/utils.hpp](src/graph/utils/utils.hpp)
- [src/graph/utils/verbose.cpp](src/graph/utils/verbose.cpp)
- [src/graph/utils/verbose.hpp](src/graph/utils/verbose.hpp)
- [tests/gtests/graph/api/test_c_api_compile.cpp](tests/gtests/graph/api/test_c_api_compile.cpp)
- [tests/gtests/graph/api/test_c_api_logical_tensor.cpp](tests/gtests/graph/api/test_c_api_logical_tensor.cpp)
- [tests/gtests/graph/api/test_cpp_api_logical_tensor.cpp](tests/gtests/graph/api/test_cpp_api_logical_tensor.cpp)
- [tests/gtests/graph/api/test_cpp_api_op.cpp](tests/gtests/graph/api/test_cpp_api_op.cpp)
- [tests/gtests/graph/api/test_cpp_api_partition.cpp](tests/gtests/graph/api/test_cpp_api_partition.cpp)
- [tests/gtests/graph/api/test_cpp_api_tensor.cpp](tests/gtests/graph/api/test_cpp_api_tensor.cpp)
- [tests/gtests/graph/unit/interface/test_tensor.cpp](tests/gtests/graph/unit/interface/test_tensor.cpp)
- [tests/gtests/graph/unit/utils/test_pattern_matcher_cpu.cpp](tests/gtests/graph/unit/utils/test_pattern_matcher_cpu.cpp)

</details>



## Purpose and Scope

The Graph API provides a high-level abstraction for deep learning computations, allowing users to define a computational graph that oneDNN then optimizes as a whole. Unlike the primitive-level API, the Graph API backend performs multi-pass compilation to identify fusion opportunities, optimize memory layouts, and automate kernel selection. This system is designed to bridge the gap between framework-level graphs and high-performance hardware-specific implementations.

For details on the internal design and components, see [Graph Backend Architecture](#5.1). For details on the specific optimization passes, see [Graph Transformation Passes](#5.2).

---

## System Architecture

The Graph API is built on a hierarchy of entities: `graph`, `op`, `logical_tensor`, and `partition`. The backend translates these high-level entities into executable code through a sophisticated compilation pipeline.

### Entity Relationship

```mermaid
graph TD
    subgraph "Frontend API Space"
        G["dnnl::graph::graph"]
        OP["dnnl::graph::op"]
        LT["dnnl::graph::logical_tensor"]
        P["dnnl::graph::partition"]
        CP["dnnl::graph::compiled_partition"]
    end

    subgraph "Internal Code Space"
        IG["dnnl::impl::graph::graph_t"]
        IOP["dnnl::impl::graph::op_t"]
        ILW["dnnl::impl::graph::logical_tensor_wrapper_t"]
        IP["dnnl::impl::graph::partition_impl_t"]
        BK["dnnl::impl::graph::backend_t"]
    end

    G -- "wraps" --> IG
    OP -- "wraps" --> IOP
    LT -- "accessed via" --> ILW
    P -- "contains" --> IP
    BK -- "generates" --> P
    CP -- "executes" --> IP
```

**Sources:** [include/oneapi/dnnl/dnnl_graph.hpp:43-115](), [src/graph/interface/graph.hpp:58-86](), [src/graph/interface/op.hpp:68-83](), [src/graph/interface/partition.hpp:151-180]()

### The Compilation Pipeline

The core of the Graph API is the `get_partitions` process, which segments the user's graph into "partitions"—subgraphs that can be executed as a single optimized unit.

| Stage | Code Entity | Description |
|:---|:---|:---|
| **Graph Construction** | `graph_t::add_op` | Validates ops against `op_schema_t` and adds them to the graph. [src/graph/interface/graph.hpp:124-147]() |
| **Partitioning** | `backend_t::get_partitions` | Backends (like `dnnl_backend_t`) run passes to group ops. [src/graph/backend/dnnl/dnnl_backend.cpp:94-131]() |
| **Compilation** | `partition_t::compile` | Lowers the partition to a `compiled_partition_t` containing executable kernels. [src/graph/interface/partition.cpp:213-250]() |
| **Execution** | `compiled_partition_t::execute` | Binds `tensor` objects to logical tensors and runs the kernels. [include/oneapi/dnnl/dnnl_graph.hpp:1150-1165]() |

---

## Key Abstractions

### Logical Tensors and Metadata
Logical tensors (`logical_tensor_t`) describe the metadata of inputs and outputs without requiring actual data buffers. They support "any" layout (`dnnl_graph_layout_type_any`), allowing the library to choose the most efficient format during compilation.

- **Layout Types**: `strided`, `opaque`, or `any`. [include/oneapi/dnnl/dnnl_graph_types.h:52-65]()
- **Properties**: `variable` or `constant` (allows for weight pre-packing). [include/oneapi/dnnl/dnnl_graph_types.h:68-82]()

### Operation Definitions (Ops)
Ops are the nodes of the graph. Each op is defined by a kind (e.g., `Convolution`, `MatMul`, `Relu`) and a set of attributes. oneDNN uses an `op_schema_t` to validate attributes and perform shape inference.

- **Shape Inference**: Logic for calculating output shapes based on inputs and attributes (e.g., `infer_pool_output_shape`). [src/graph/interface/shape_infer.cpp:204-216]()
- **Attributes**: Typed values (int, float, string, etc.) that modify op behavior. [src/graph/interface/op.hpp:71-75]()

**Sources:** [src/graph/interface/op_def.hpp:31-94](), [src/graph/interface/shape_infer.cpp:1-25]()

---

## Optimization Strategy

The Graph API optimizes performance through three primary mechanisms:

### 1. Pattern Matching and Fusion
The backend uses a `nested_matcher_t` to identify specific sequences of operations (e.g., `Conv + Bias + ReLU`) that can be fused into a single hardware kernel. This reduces memory bandwidth requirements by keeping intermediate data in caches/registers.

- **Commutative Ops**: The matcher handles ops like `Add` where input order doesn't change the pattern. [src/graph/utils/pm/nested_matcher.cpp:73-84]()
- **Optional Inputs**: Supports matching patterns where certain inputs (like bias) may or may not be present. [src/graph/utils/pm/nested_matcher.cpp:145-160]()

### 2. Layout Propagation
When a partition is compiled, the backend determines the best memory layout for every internal edge. If the user provides `any` layout for a tensor, the backend can propagate a blocked layout (e.g., `nChw16c`) across multiple operations to avoid costly reorders.

### 3. Memory Planning
The graph system analyzes the lifetime of all intermediate tensors within a partition. It identifies opportunities for:
- **In-place execution**: Reusing an input buffer for an output (e.g., element-wise `ReLU`).
- **Buffer sharing**: Reusing memory from a tensor whose lifetime has ended for a new tensor.

For details, see [Graph Backend Architecture](#5.1).

---

## Backend Registration and Selection

oneDNN supports multiple backends (e.g., `dnnl_backend`, `fake_backend`). The `backend_registry_t` manages these, and the library automatically selects the appropriate backend based on the `engine_kind` and the operations present in the graph.

```mermaid
graph LR
    subgraph "Backend Registry"
        REG["backend_registry_t"]
        DNNL["dnnl_backend_t<br/>Priority: 1.0"]
        FAKE["fake_backend_t<br/>Priority: 0.0"]
    end
    
    REG -- "manages" --> DNNL
    REG -- "manages" --> FAKE
    
    DNNL -- "registers" --> P["Transformation Passes"]
    P -- "contains" --> F["fusions.hpp"]
```

**Sources:** [src/graph/backend/dnnl/dnnl_backend.cpp:33-63](), [src/graph/backend/dnnl/dnnl_backend.hpp:57-60]()

---

## Child Pages
- [Graph Backend Architecture](#5.1) — Detailed look at `fusion_info_t`, `op_executable_t`, and the lowering process.
- [Graph Transformation Passes](#5.2) — Deep dive into specific patterns like MHA, MLP, and quantization fusions.

---

