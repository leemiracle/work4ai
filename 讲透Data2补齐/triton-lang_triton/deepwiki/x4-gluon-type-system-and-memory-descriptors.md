<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page Gluon Type System and Memory Descriptors · fetched 2026-11-22 -->

# Gluon Type System and Memory Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/Gluon/IR/CMakeLists.txt](include/triton/Dialect/Gluon/IR/CMakeLists.txt)
- [include/triton/Dialect/Gluon/IR/Dialect.h](include/triton/Dialect/Gluon/IR/Dialect.h)
- [include/triton/Dialect/Gluon/IR/GluonOps.td](include/triton/Dialect/Gluon/IR/GluonOps.td)
- [include/triton/Dialect/Triton/IR/Traits.h](include/triton/Dialect/Triton/IR/Traits.h)
- [include/triton/Dialect/Triton/IR/TritonInterfaces.td](include/triton/Dialect/Triton/IR/TritonInterfaces.td)
- [lib/Dialect/Gluon/IR/CMakeLists.txt](lib/Dialect/Gluon/IR/CMakeLists.txt)
- [lib/Dialect/Gluon/Transforms/InferLayoutUtils.cpp](lib/Dialect/Gluon/Transforms/InferLayoutUtils.cpp)
- [lib/Dialect/Gluon/Transforms/ResolveAutoEncodings.cpp](lib/Dialect/Gluon/Transforms/ResolveAutoEncodings.cpp)
- [lib/Dialect/Triton/IR/Traits.cpp](lib/Dialect/Triton/IR/Traits.cpp)
- [python/src/gluon_ir.cc](python/src/gluon_ir.cc)
- [python/test/gluon/test_core.py](python/test/gluon/test_core.py)
- [python/test/gluon/test_frontend.py](python/test/gluon/test_frontend.py)
- [python/test/gluon/test_lowerings.py](python/test/gluon/test_lowerings.py)
- [python/triton/experimental/gluon/language/__init__.py](python/triton/experimental/gluon/language/__init__.py)
- [python/triton/experimental/gluon/language/_core.py](python/triton/experimental/gluon/language/_core.py)
- [python/triton/experimental/gluon/language/_layouts.py](python/triton/experimental/gluon/language/_layouts.py)
- [python/triton/experimental/gluon/language/_semantic.py](python/triton/experimental/gluon/language/_semantic.py)
- [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py](python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py)
- [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py](python/triton/experimental/gluon/language/nvidia/hopper/__init__.py)
- [test/Gluon/auto_encoding.mlir](test/Gluon/auto_encoding.mlir)
- [test/Gluon/invalid_auto_encoding.mlir](test/Gluon/invalid_auto_encoding.mlir)

</details>



## Purpose and Scope

This page documents the Gluon type system and memory descriptor abstractions used in the experimental Gluon frontend. Gluon extends Triton's type system with hardware-aware types that explicitly model distributed tensors and GPU memory hierarchies (shared memory, tensor memory). These types enable fine-grained control over data layout and memory placement.

For information about Gluon's layout system (`BlockedLayout`, `NVMMASharedLayout`, etc.), see [Layout Encoding Attributes](). For hardware-specific operations using these descriptors, see [Hardware-Specific Operations (Hopper, Blackwell)]().

---

## Type System Overview

Gluon introduces three primary memory-aware types that extend Triton's base type system:

Diagram: Gluon Type Hierarchy
```mermaid
graph TB
    subgraph "Base Types"
        dtype["dtype"]
        base_type["base_type"]
    end
    
    subgraph "Gluon Types"
        distributed["distributed_type"]
        shared_desc["shared_memory_descriptor_type"]
        tmem_desc["tensor_memory_descriptor_type"]
    end
    
    subgraph "Layout System"
        dist_layout["DistributedLayout"]
        shared_layout["SharedLayout"]
        tmem_layout["TensorMemoryLayout"]
    end
    
    dtype --> distributed
    base_type --> shared_desc
    base_type --> tmem_desc
    
    distributed --> dist_layout
    shared_desc --> shared_layout
    tmem_desc --> tmem_layout
    
    style distributed fill:none
    style shared_desc fill:none
    style tmem_desc fill:none
```

Sources: [python/triton/experimental/gluon/language/_core.py:151-221](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:126-182]()

---

## Distributed Type

### Definition and Purpose

The `distributed_type` represents a tensor that is distributed across GPU threads, warps, and CTAs according to a specific layout. It is the primary type for computational tensors in Gluon kernels.

Diagram: Distributed Type and Layout Class Hierarchy
```mermaid
classDiagram
    class distributed_type {
        +dtype element_ty
        +List~int~ shape
        +DistributedLayout layout
        +to_ir(builder) Type
        +mangle() str
        +with_element_ty(scalar_ty) block_type
    }
    
    class DistributedLayout {
        <<interface>>
        +rank property
        +_to_ir(builder)
        +mangle()
    }
    
    class BlockedLayout {
        +List~int~ size_per_thread
        +List~int~ threads_per_warp
        +List~int~ warps_per_cta
        +List~int~ order
        +List~List~int~~ cga_layout
    }
    
    class NVMMADistributedLayout {
        +List~int~ version
        +List~int~ warps_per_cta
        +List~int~ instr_shape
    }
    
    distributed_type --> DistributedLayout
    DistributedLayout <|-- BlockedLayout
    DistributedLayout <|-- NVMMADistributedLayout
```

Sources: [python/triton/experimental/gluon/language/_core.py:151-183](), [python/triton/experimental/gluon/language/_layouts.py:11-120]()

### Construction and Usage

Distributed types are constructed by specifying element type, shape, and layout. Gluon validates that the layout rank matches the tensor rank (unless using `AutoLayout` or `CoalescedLayout`).

```python
# Example from test_frontend.py
layout = ttgl.BlockedLayout(
    size_per_thread=[1],
    threads_per_warp=[32],
    warps_per_cta=[4],
    order=[0]
)
tensor_type = ttgl.distributed_type(ttgl.int32, [128], layout)
```

**Key Properties:**
- `element_ty`: Scalar data type (e.g., `float16`, `int32`).
- `shape`: Tensor dimensions as a list of integers.
- `layout`: A `DistributedLayout` instance describing thread-to-data mapping.
- `cga_layout`: Describes how CTAs tile dimensions in a Cluster Grid Array (CGA).

Sources: [python/triton/experimental/gluon/language/_core.py:151-183](), [python/test/gluon/test_frontend.py:38-46]()

### MLIR Lowering

The `distributed_type` lowers to MLIR's `RankedTensorType` with encoding attributes via `GluonOpBuilder::get_distributed_ty`.

Diagram: Distributed Type Lowering Flow
```mermaid
graph LR
    py["Python: distributed_type"]
    ir["GluonOpBuilder: get_distributed_ty"]
    mlir["MLIR: tensor<128x128xf16, #ttg.blocked>"]
    
    py --> ir
    ir --> mlir
```

Sources: [python/src/gluon_ir.cc:88-140](), [python/triton/experimental/gluon/language/_core.py:151-183]()

---

## Shared Memory Descriptors

### Overview

Shared memory descriptors (`shared_memory_descriptor`) are handles to shared memory allocations with associated layout information. They enable explicit management of shared memory with operations like loading, storing, slicing, and indexing.

Diagram: Shared Memory Descriptor Architecture
```mermaid
graph TB
    subgraph "Python Type System"
        smd_type["shared_memory_descriptor_type"]
        smd_value["shared_memory_descriptor"]
    end
    
    subgraph "MLIR Type System"
        memdesc["!ttg.memdesc"]
    end
    
    subgraph "Operations"
        load["load"]
        store["store"]
        slice["slice"]
        index["index"]
        permute["permute"]
        reshape["reshape"]
    end
    
    smd_type --> smd_value
    smd_value --> memdesc
    smd_value --> load
    smd_value --> store
    smd_value --> slice
    smd_value --> index
    smd_value --> permute
    smd_value --> reshape
```

Sources: [python/triton/experimental/gluon/language/_core.py:185-406]()

### Type Structure

The `shared_memory_descriptor_type` contains:

| Field | Description |
|-------|-------------|
| `element_ty` | Scalar element type (e.g., `float16`, `int32`) |
| `shape` | Logical shape of the memory region |
| `layout` | `SharedLayout` instance (e.g., `NVMMASharedLayout`, `SwizzledSharedLayout`, `SharedLinearLayout`) |
| `alloc_shape` | Actual allocated shape (may differ from logical shape for subviews) |

Sources: [python/triton/experimental/gluon/language/_core.py:185-221]()

### Allocation and Initialization

Shared memory is allocated using `allocate_shared_memory`. This generates a `ttg.local_alloc` operation in MLIR.

```python
# From test_core.py
smem = ttgl.allocate_shared_memory(ttgl.float32, [BLOCK_N, BLOCK_M], smem_layout)
```

Sources: [python/triton/experimental/gluon/language/_semantic.py:99-162](), [python/test/gluon/test_core.py:111-112]()

### Memory Operations

#### Load and Store

Loading from shared memory converts it to a distributed tensor, while storing writes a distributed tensor to shared memory.

```python
# Load into registers with a specific layout
result = smem.load(dst_layout)

# Store distributed tensor into shared memory
smem.store(transposed)
```

Sources: [python/triton/experimental/gluon/language/_core.py:259-280](), [python/test/gluon/test_core.py:104-112]()

### Subview Operations

Shared memory descriptors support creating subviews without copying data. These generate MLIR ops like `ttg.memdesc_subslice`, `ttg.memdesc_index`, and `ttg.memdesc_trans`.

| Operation | Description |
|-----------|-------------|
| `slice(start, length, dim)` | Create a slice along dimension `dim`. |
| `index(idx)` | Index the first dimension. |
| `permute(order)` | Permute dimensions (transposition). |
| `reshape(shape)` | Reshape to new logical shape. |

Sources: [python/triton/experimental/gluon/language/_core.py:321-399]()

---

## Tensor Memory Descriptors (Blackwell)

### Architecture-Specific Type

Tensor memory descriptors (`tensor_memory_descriptor`) are Blackwell-specific types for accessing on-chip tensor memory (TMEM). They follow a similar pattern to shared memory descriptors but with different layout constraints.

Diagram: Tensor Memory Descriptor Architecture
```mermaid
graph TB
    subgraph "Tensor Memory System"
        tmd_type["tensor_memory_descriptor_type"]
        tmd_value["tensor_memory_descriptor"]
        
        tmem_layout["TensorMemoryLayout"]
        scales_layout["TensorMemoryScalesLayout"]
    end
    
    subgraph "Operations"
        alloc["allocate_tensor_memory"]
        load["load"]
        load_min["load_min"]
        load_max["load_max"]
        store["store"]
    end
    
    tmem_layout --> tmd_type
    scales_layout --> tmd_type
    tmd_type --> tmd_value
    
    alloc --> tmd_value
    tmd_value --> load
    tmd_value --> load_min
    tmd_value --> load_max
    tmd_value --> store
```

Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:126-372]()

### TensorMemoryLayout

The `TensorMemoryLayout` class defines how data is organized in TMEM:

| Field | Description |
|-------|-------------|
| `block` | `(M, N)` tuple defining tile size per CTA. |
| `col_stride` | Stride between adjacent columns. |
| `cga_layout` | CGA layout bases for multi-CTA access. |
| `fp4_padded` | Whether operand A uses padded MMAv5 FP4 layout. |

Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:126-159]()

### Allocation and Operations

Tensor memory is allocated with `allocate_tensor_memory`:

```python
# From test_lowerings.py
tmem = allocate_tensor_memory(
    element_ty=ttgl.float32,
    shape=[128, 128],
    layout=tmem_layout
)
```

**Reduction Loads:** TMEM supports load operations with built-in reduction (MIN/MAX) along the N-dimension, returning both the result tensor and the reduced values.

Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:222-304](), [python/test/gluon/test_lowerings.py:11-12]()

---

## Type Construction in IR

### GluonOpBuilder Interface

The `GluonOpBuilder` class in the C++ bindings provides methods to construct Gluon types and lower them to MLIR. It extends the standard `TritonOpBuilder`.

Diagram: GluonOpBuilder Class Inheritance
```mermaid
classDiagram
    class GluonOpBuilder {
        +get_distributed_ty(element_ty, shape, layout) Type
        +get_shared_mem_desc_ty(element_ty, shape, layout, alloc_shape) Type
        +get_tensor_mem_desc_ty(element_ty, shape, layout, alloc_shape) Type
        +get_blocked_layout(...) Attribute
        +get_nvmma_shared_layout(...) Attribute
        +get_tensor_memory_layout(...) Attribute
    }
    
    class TritonOpBuilder {
        <<parent>>
    }
    
    TritonOpBuilder <|-- GluonOpBuilder
```

Sources: [python/src/gluon_ir.cc:88-140]()

### Type Verification

The builder uses MLIR's `getChecked` pattern to validate types during construction. Error messages from the MLIR verifiers are intercepted and thrown as C++ exceptions, which propagate back to the Python frontend.

Sources: [python/src/gluon_ir.cc:97-130]()

---

## Integration with Semantic Analysis

### Type Checking Flow

The `GluonSemantic` class performs semantic analysis and type checking during code generation, ensuring that operations maintain layout consistency.

Diagram: GluonSemantic Verification Flow
```mermaid
graph TB
    codegen["CodeGenerator"]
    semantic["GluonSemantic"]
    builder["GluonOpBuilder"]
    
    check_alloc["allocate_shared"]
    check_load["shared_load"]
    check_store["shared_store"]
    
    codegen --> semantic
    semantic --> builder
    
    semantic --> check_alloc
    semantic --> check_load
    semantic --> check_store
```

Sources: [python/triton/experimental/gluon/language/_semantic.py:99-162]()

### Validation Examples

The semantic analyzer enforces shape and type matching:

```python
# Shared store validation
def shared_store(self, mem_desc, value):
    _check(value.shape == mem_desc.shape,
           lambda: f"source shape {value.shape} and destination shape {mem_desc.shape} must match")
    _check(value.dtype == mem_desc.dtype,
           lambda: f"source dtype {value.dtype} and destination dtype {mem_desc.dtype} must match")
```

Sources: [python/triton/experimental/gluon/language/_semantic.py:269-275]()

---

## Bidirectional Layout Mapping

Gluon provides a bidirectional mapping between Python layout objects and MLIR encoding attributes.

| MLIR Encoding | Python Layout Class |
|---------------|---------------------|
| `ttg::BlockedEncodingAttr` | `BlockedLayout` |
| `ttg::SliceEncodingAttr` | `SliceLayout` |
| `ttg::LinearEncodingAttr` | `DistributedLinearLayout` |
| `ttg::NVMMASharedEncodingAttr` | `NVMMASharedLayout` |
| `ttng::TensorMemoryEncodingAttr` | `TensorMemoryLayout` |
| `ttag::AMDMFMAEncodingAttr` | `AMDMFMALayout` |

Sources: [python/src/gluon_ir.cc:142-160](), [python/src/gluon_ir.cc:195-295]()

---

## Type Mangling

Each Gluon type implements a `mangle()` method to generate unique string representations for function name mangling, allowing the compiler to specialize kernels based on specific layouts and memory types.

```python
# Example: shared_memory_descriptor_mangling
def mangle(self) -> str:
    shape_str = "_".join([str(s) for s in self.shape])
    alloc_shape_str = "_".join([str(s) for s in self.alloc_shape])
    return f"MD{self.element_ty.mangle()}S{shape_str}SL{self.layout.mangle()}LAS{alloc_shape_str}ASMD"
```

Sources: [python/triton/experimental/gluon/language/_core.py:170-174](), [python/triton/experimental/gluon/language/_core.py:217-221]()

---

