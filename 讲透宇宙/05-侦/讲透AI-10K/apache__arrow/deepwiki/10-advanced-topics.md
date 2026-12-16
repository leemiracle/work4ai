<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 10 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/arrow/compute/api_scalar.cc](cpp/src/arrow/compute/api_scalar.cc)
- [cpp/src/arrow/compute/api_scalar.h](cpp/src/arrow/compute/api_scalar.h)
- [cpp/src/arrow/compute/function_test.cc](cpp/src/arrow/compute/function_test.cc)
- [cpp/src/arrow/compute/kernels/codegen_internal.cc](cpp/src/arrow/compute/kernels/codegen_internal.cc)
- [cpp/src/arrow/compute/kernels/codegen_internal.h](cpp/src/arrow/compute/kernels/codegen_internal.h)
- [cpp/src/arrow/compute/kernels/codegen_internal_test.cc](cpp/src/arrow/compute/kernels/codegen_internal_test.cc)
- [cpp/src/arrow/compute/kernels/copy_data_internal.h](cpp/src/arrow/compute/kernels/copy_data_internal.h)
- [cpp/src/arrow/compute/kernels/scalar_arithmetic.cc](cpp/src/arrow/compute/kernels/scalar_arithmetic.cc)
- [cpp/src/arrow/compute/kernels/scalar_arithmetic_test.cc](cpp/src/arrow/compute/kernels/scalar_arithmetic_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_compare.cc](cpp/src/arrow/compute/kernels/scalar_compare.cc)
- [cpp/src/arrow/compute/kernels/scalar_compare_test.cc](cpp/src/arrow/compute/kernels/scalar_compare_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else.cc](cpp/src/arrow/compute/kernels/scalar_if_else.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else_benchmark.cc](cpp/src/arrow/compute/kernels/scalar_if_else_benchmark.cc)
- [cpp/src/arrow/compute/kernels/scalar_if_else_test.cc](cpp/src/arrow/compute/kernels/scalar_if_else_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_ascii.cc](cpp/src/arrow/compute/kernels/scalar_string_ascii.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_internal.h](cpp/src/arrow/compute/kernels/scalar_string_internal.h)
- [cpp/src/arrow/compute/kernels/scalar_string_test.cc](cpp/src/arrow/compute/kernels/scalar_string_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_string_utf8.cc](cpp/src/arrow/compute/kernels/scalar_string_utf8.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_binary.cc](cpp/src/arrow/compute/kernels/scalar_temporal_binary.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_test.cc](cpp/src/arrow/compute/kernels/scalar_temporal_test.cc)
- [cpp/src/arrow/compute/kernels/scalar_temporal_unary.cc](cpp/src/arrow/compute/kernels/scalar_temporal_unary.cc)
- [cpp/src/arrow/compute/kernels/temporal_internal.h](cpp/src/arrow/compute/kernels/temporal_internal.h)
- [cpp/src/arrow/compute/kernels/vector_replace.cc](cpp/src/arrow/compute/kernels/vector_replace.cc)
- [cpp/src/arrow/compute/kernels/vector_replace_test.cc](cpp/src/arrow/compute/kernels/vector_replace_test.cc)
- [cpp/src/arrow/util/converter.h](cpp/src/arrow/util/converter.h)
- [cpp/src/arrow/util/date_internal.h](cpp/src/arrow/util/date_internal.h)
- [docs/source/cpp/compute.rst](docs/source/cpp/compute.rst)
- [docs/source/python/api/arrays.rst](docs/source/python/api/arrays.rst)
- [docs/source/python/api/compute.rst](docs/source/python/api/compute.rst)
- [docs/source/python/api/datatypes.rst](docs/source/python/api/datatypes.rst)
- [docs/source/python/extending_types.rst](docs/source/python/extending_types.rst)
- [python/pyarrow/__init__.py](python/pyarrow/__init__.py)
- [python/pyarrow/_compute.pyx](python/pyarrow/_compute.pyx)
- [python/pyarrow/array.pxi](python/pyarrow/array.pxi)
- [python/pyarrow/compute.py](python/pyarrow/compute.py)
- [python/pyarrow/includes/libarrow.pxd](python/pyarrow/includes/libarrow.pxd)
- [python/pyarrow/lib.pxd](python/pyarrow/lib.pxd)
- [python/pyarrow/lib.pyx](python/pyarrow/lib.pyx)
- [python/pyarrow/public-api.pxi](python/pyarrow/public-api.pxi)
- [python/pyarrow/scalar.pxi](python/pyarrow/scalar.pxi)
- [python/pyarrow/src/arrow/python/common.h](python/pyarrow/src/arrow/python/common.h)
- [python/pyarrow/src/arrow/python/helpers.cc](python/pyarrow/src/arrow/python/helpers.cc)
- [python/pyarrow/src/arrow/python/helpers.h](python/pyarrow/src/arrow/python/helpers.h)
- [python/pyarrow/src/arrow/python/inference.cc](python/pyarrow/src/arrow/python/inference.cc)
- [python/pyarrow/src/arrow/python/python_to_arrow.cc](python/pyarrow/src/arrow/python/python_to_arrow.cc)
- [python/pyarrow/table.pxi](python/pyarrow/table.pxi)
- [python/pyarrow/tests/strategies.py](python/pyarrow/tests/strategies.py)
- [python/pyarrow/tests/test_array.py](python/pyarrow/tests/test_array.py)
- [python/pyarrow/tests/test_compute.py](python/pyarrow/tests/test_compute.py)
- [python/pyarrow/tests/test_convert_builtin.py](python/pyarrow/tests/test_convert_builtin.py)
- [python/pyarrow/tests/test_extension_type.py](python/pyarrow/tests/test_extension_type.py)
- [python/pyarrow/tests/test_misc.py](python/pyarrow/tests/test_misc.py)
- [python/pyarrow/tests/test_scalars.py](python/pyarrow/tests/test_scalars.py)
- [python/pyarrow/tests/test_table.py](python/pyarrow/tests/test_table.py)
- [python/pyarrow/tests/test_types.py](python/pyarrow/tests/test_types.py)
- [python/pyarrow/types.pxi](python/pyarrow/types.pxi)
- [python/pyarrow/types.py](python/pyarrow/types.py)

</details>



This page covers advanced usage patterns and extension mechanisms for Apache Arrow that enable users to customize and optimize Arrow for specialized use cases. Topics include registering custom compute functions, creating extension types for domain-specific data, and performance optimization techniques.

For information about the standard compute functions, see [Compute Engine](#3.4). For dataset operations, see [Dataset API](#3.6).

---

## Custom Compute Functions

Arrow allows users to register custom compute functions that integrate seamlessly with the existing function registry and can be invoked like built-in functions. Custom functions are registered in C++ and automatically become available in language bindings.

### Function Registration Architecture

```mermaid
graph TB
    subgraph "User Code"
        UserFunc["User-Defined Function<br/>━━━━━━━━━━<br/>• Custom kernel implementation<br/>• Signature definition<br/>• Options class (optional)"]
    end
    
    subgraph "Registration System"
        RegScalar["register_scalar_function()"]
        RegVector["register_vector_function()"]
        RegAgg["register_aggregate_function()"]
        RegTabular["register_tabular_function()"]
    end
    
    subgraph "Function Registry"
        FuncReg["FunctionRegistry<br/>━━━━━━━━━━<br/>Global registry of all functions"]
        ScalarFunc["ScalarFunction"]
        VectorFunc["VectorFunction"]
        AggFunc["ScalarAggregateFunction"]
        TabularFunc["TabularFunction"]
    end
    
    subgraph "Execution"
        CallFunc["call_function(name, args)"]
        GetFunc["get_function(name)"]
        Kernels["Kernel Dispatch<br/>━━━━━━━━━━<br/>Type-based selection"]
    end
    
    UserFunc --> RegScalar
    UserFunc --> RegVector
    UserFunc --> RegAgg
    UserFunc --> RegTabular
    
    RegScalar --> FuncReg
    RegVector --> FuncReg
    RegAgg --> FuncReg
    RegTabular --> FuncReg
    
    FuncReg --> ScalarFunc
    FuncReg --> VectorFunc
    FuncReg --> AggFunc
    FuncReg --> TabularFunc
    
    ScalarFunc --> CallFunc
    VectorFunc --> CallFunc
    AggFunc --> CallFunc
    TabularFunc --> CallFunc
    
    GetFunc --> FuncReg
    CallFunc --> Kernels
```

Sources: [python/pyarrow/compute.py:95-100](), [python/pyarrow/_compute.pyx:91-160]()

### Scalar Function Registration (Python)

Python provides `register_scalar_function()` to register custom scalar functions that operate element-wise on arrays:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Unique function name in registry |
| `func` | callable | Python function implementing kernel logic |
| `in_types` | dict | Input type specifications |
| `out_type` | DataType/callable | Output type or type resolver function |
| `null_handling` | NullHandling | How nulls are propagated |

The registered function receives a `UdfContext` object that provides access to memory pools and execution state.

**Example Function Signature:**

```python
def custom_kernel(ctx: UdfContext, arg1, arg2, ...):
    # ctx.memory_pool for allocations
    # Return array-like result
    pass
```

Sources: [python/pyarrow/compute.py:95-98](), [python/pyarrow/_compute.pyx:253-451]()

### Kernel Implementation Pattern

Custom functions follow this pattern:

```mermaid
graph LR
    Input["Input Data<br/>━━━━━━━━━━<br/>Array/Scalar/ChunkedArray"] --> TypeCheck["Type Validation<br/>━━━━━━━━━━<br/>Match kernel signature"]
    TypeCheck --> NullCheck["Null Handling<br/>━━━━━━━━━━<br/>COMPUTED_PREALLOCATE<br/>INTERSECTION<br/>COMPUTED_NO_PREALLOCATE"]
    NullCheck --> Execute["Execute Kernel<br/>━━━━━━━━━━<br/>User-defined logic"]
    Execute --> Output["Output Data<br/>━━━━━━━━━━<br/>Array with computed values"]
```

Sources: [python/pyarrow/_compute.pyx:196-245](), [cpp/src/arrow/compute/kernels/codegen_internal.h:1-100]()

### Vector and Aggregate Functions

| Function Type | Characteristics | Registration Function |
|--------------|-----------------|----------------------|
| Scalar | Element-wise, preserves array length | `register_scalar_function()` |
| Vector | May change array length (e.g., `unique`) | `register_vector_function()` |
| Scalar Aggregate | Reduces array to single scalar | `register_aggregate_function()` |
| Tabular | Table-to-table transformations | `register_tabular_function()` |

Sources: [python/pyarrow/compute.py:95-99](), [python/pyarrow/_compute.pyx:91-160]()

### Function Options

Custom functions can define options classes to accept configuration parameters:

```mermaid
graph TB
    subgraph "Options Definition"
        BaseOpts["FunctionOptions<br/>━━━━━━━━━━<br/>Base class"]
        CustomOpts["Custom Options Class<br/>━━━━━━━━━━<br/>Subclass with parameters"]
    end
    
    subgraph "Usage"
        UserCode["User calls function<br/>━━━━━━━━━━<br/>func(data, option1=val1)"]
        OptsInstance["Options Instance<br/>━━━━━━━━━━<br/>Created from kwargs"]
    end
    
    subgraph "Execution"
        Kernel["Kernel Execution<br/>━━━━━━━━━━<br/>Access via ctx.options"]
    end
    
    BaseOpts --> CustomOpts
    UserCode --> OptsInstance
    CustomOpts --> OptsInstance
    OptsInstance --> Kernel
```

Examples of built-in options classes: `ArithmeticOptions`, `RoundOptions`, `CastOptions`, etc.

Sources: [cpp/src/arrow/compute/api_scalar.h:41-123](), [python/pyarrow/compute.py:31-88]()

### Accessing Custom Functions

Once registered, custom functions are accessible through the same API as built-in functions:

| Access Method | Python Example | Notes |
|---------------|----------------|-------|
| Direct call | `pc.custom_func(array)` | If exposed via `__getattr__` |
| Call function | `pc.call_function("custom_func", [array])` | Generic invocation |
| Get function | `func = pc.get_function("custom_func")` | Retrieve function object |

Sources: [python/pyarrow/compute.py:18-103](), [python/pyarrow/_compute.pyx:1-67]()

---

## Extension Types

Extension types allow users to define custom data types that are stored using Arrow's standard physical layouts but carry additional semantic meaning and custom behavior.

### Extension Type Architecture

```mermaid
graph TB
    subgraph "Extension Type Definition"
        ExtType["ExtensionType<br/>━━━━━━━━━━<br/>User subclass"]
        StorageType["storage_type<br/>━━━━━━━━━━<br/>Physical Arrow type"]
        ExtName["extension_name<br/>━━━━━━━━━━<br/>Unique identifier"]
        Serialize["__arrow_ext_serialize__()<br/>━━━━━━━━━━<br/>Return bytes"]
        Deserialize["__arrow_ext_deserialize__()<br/>━━━━━━━━━━<br/>Reconstruct from bytes"]
    end
    
    subgraph "Registration"
        Register["pa.register_extension_type()"]
        TypeRegistry["Global Extension Type Registry"]
        Unregister["pa.unregister_extension_type()"]
    end
    
    subgraph "Data Storage"
        ExtArray["ExtensionArray<br/>━━━━━━━━━━<br/>storage: Array"]
        StorageArray["Underlying Array<br/>━━━━━━━━━━<br/>Standard Arrow array"]
    end
    
    subgraph "Serialization"
        IPCWrite["IPC Writer<br/>━━━━━━━━━━<br/>Serialize type metadata"]
        IPCRead["IPC Reader<br/>━━━━━━━━━━<br/>Deserialize and reconstruct"]
    end
    
    ExtType --> StorageType
    ExtType --> ExtName
    ExtType --> Serialize
    ExtType --> Deserialize
    
    ExtType --> Register
    Register --> TypeRegistry
    TypeRegistry --> Unregister
    
    ExtType --> ExtArray
    ExtArray --> StorageArray
    
    Serialize --> IPCWrite
    IPCRead --> Deserialize
    IPCRead --> TypeRegistry
```

Sources: [python/pyarrow/types.pxi:209-600](), [python/pyarrow/tests/test_extension_type.py:45-58]()

### Defining Extension Types

An extension type must implement the following methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__()` | Initialize with storage type and extension name | N/A |
| `__arrow_ext_serialize__()` | Serialize type parameters to bytes | bytes |
| `__arrow_ext_deserialize__(storage_type, serialized)` | Reconstruct from serialized data | ExtensionType |

**Example: Simple Extension Type**

```mermaid
graph LR
    TinyInt["TinyIntType<br/>━━━━━━━━━━<br/>extension_name: 'pyarrow.tests.TinyIntType'<br/>storage_type: int8"] --> Serialize["serialize() -> b''"]
    Deserialize["deserialize(int8, b'')"] --> TinyInt
```

Sources: [python/pyarrow/tests/test_extension_type.py:45-58]()

### Parameterized Extension Types

Extension types can have parameters that are serialized:

```mermaid
graph TB
    subgraph "UUID Extension Type"
        UuidType["UuidType<br/>━━━━━━━━━━<br/>storage: FixedSizeBinary(16)"]
        UuidSerialize["serialize()<br/>━━━━━━━━━━<br/>Returns empty bytes"]
    end
    
    subgraph "Parameterized Extension Type"
        ParamType["ParamExtType<br/>━━━━━━━━━━<br/>storage: int64<br/>width: int"]
        ParamSerialize["serialize()<br/>━━━━━━━━━━<br/>Encode width as bytes"]
        ParamDeserialize["deserialize(storage, data)<br/>━━━━━━━━━━<br/>Decode width from bytes"]
    end
    
    UuidType --> UuidSerialize
    ParamType --> ParamSerialize
    ParamDeserialize --> ParamType
```

The serialized format should be stable across versions to ensure compatibility when reading data.

Sources: [python/pyarrow/tests/test_extension_type.py:76-96](), [python/pyarrow/tests/test_extension_type.py:218-234]()

### Extension Array Operations

Extension arrays wrap a storage array and expose the extension type:

| Property/Method | Description |
|----------------|-------------|
| `storage` | Access underlying Arrow array |
| `type` | Returns extension type |
| `from_storage(type, storage)` | Construct from storage array |

Extension types can override methods to customize behavior:

- `__arrow_ext_scalar_class__()`: Return custom scalar class
- Array operations like slicing, concatenation work on storage

Sources: [python/pyarrow/types.pxi:2100-2300](), [python/pyarrow/tests/test_extension_type.py:99-150]()

### Type Registration and Lifecycle

```mermaid
graph LR
    Define["Define ExtensionType<br/>━━━━━━━━━━<br/>Implement required methods"] --> Register["pa.register_extension_type(ext_type)"]
    Register --> Registry["Global Type Registry<br/>━━━━━━━━━━<br/>Indexed by extension_name"]
    Registry --> Use["Use in arrays/schemas<br/>━━━━━━━━━━<br/>Serialize/deserialize"]
    Use --> Unregister["pa.unregister_extension_type(name)"]
```

**Important:** Extension types must be registered before deserializing data that uses them. In IPC scenarios, both sender and receiver must have the same extension type registered.

Sources: [python/pyarrow/tests/test_extension_type.py:37-43](), [python/pyarrow/tests/test_extension_type.py:155-203]()

### Integration with Language Bindings

Extension types defined in Python are automatically available to:

1. **Pandas conversion**: Custom `__arrow_ext_class__()` can return pandas extension dtype
2. **IPC serialization**: Extension metadata encoded in schema
3. **Compute functions**: Work on storage arrays by default
4. **C Data Interface**: Exported with extension metadata

Sources: [python/pyarrow/tests/test_extension_type.py:430-505](), [python/pyarrow/tests/test_extension_type.py:508-552]()

### Nested Extension Types

Extension types can be nested within complex types:

```mermaid
graph TB
    ListType["List Type"] --> ExtType["Extension Type<br/>━━━━━━━━━━<br/>e.g., UuidType"]
    ExtType --> Storage["FixedSizeBinary(16)"]
    
    StructType["Struct Type"] --> Field1["Field: Extension Type"]
    StructType --> Field2["Field: Regular Type"]
```

When working with nested extension types, the storage is nested in the same structure.

Sources: [python/pyarrow/tests/test_extension_type.py:295-324]()

---

## Performance Optimization

Arrow provides several mechanisms to optimize performance through kernel selection, memory management, and execution strategies.

### SIMD Kernel Selection

Arrow kernels can have multiple implementations optimized for different CPU instruction sets:

```mermaid
graph TB
    subgraph "Runtime Detection"
        CPUInfo["CPU Feature Detection<br/>━━━━━━━━━━<br/>Detect SSE4.2, AVX2, AVX512"]
        RuntimeInfo["CRuntimeInfo<br/>━━━━━━━━━━<br/>simd_level<br/>detected_simd_level"]
    end
    
    subgraph "Kernel Implementations"
        Scalar["Scalar Implementation<br/>━━━━━━━━━━<br/>Portable, no SIMD"]
        SSE4["SSE4.2 Implementation<br/>━━━━━━━━━━<br/>128-bit vectors"]
        AVX2["AVX2 Implementation<br/>━━━━━━━━━━<br/>256-bit vectors"]
        AVX512["AVX512 Implementation<br/>━━━━━━━━━<br/>512-bit vectors"]
    end
    
    subgraph "Kernel Dispatch"
        Dispatcher["Function Dispatch<br/>━━━━━━━━━━<br/>Select best kernel"]
    end
    
    CPUInfo --> RuntimeInfo
    RuntimeInfo --> Dispatcher
    
    Scalar --> Dispatcher
    SSE4 --> Dispatcher
    AVX2 --> Dispatcher
    AVX512 --> Dispatcher
    
    Dispatcher --> Execute["Execute Kernel<br/>━━━━━━━━━━<br/>Optimized for CPU"]
```

**Accessing Runtime Info:**

```python
runtime_info = pa.GetRuntimeInfo()
# runtime_info.simd_level: Current SIMD level
# runtime_info.detected_simd_level: Hardware capability
```

Sources: [python/pyarrow/includes/libarrow.pxd:87-91](), [cpp/src/arrow/compute/kernels/scalar_arithmetic.cc:1-50]()

### Memory Pool Configuration

Arrow uses memory pools for allocation management:

| Pool Type | Characteristics | Use Case |
|-----------|----------------|----------|
| `default_memory_pool()` | System allocator | General purpose |
| `jemalloc_memory_pool()` | jemalloc if available | High-performance allocation |
| `mimalloc_memory_pool()` | mimalloc if available | Alternative allocator |
| `LoggingMemoryPool` | Wraps another pool | Track allocations |
| `ProxyMemoryPool` | Delegates to parent | Custom allocation logic |

```mermaid
graph TB
    subgraph "Memory Pool Hierarchy"
        Default["default_memory_pool()<br/>━━━━━━━━━━<br/>Global default"]
        System["system_memory_pool()<br/>━━━━━━━━━━<br/>Direct malloc/free"]
        Jemalloc["jemalloc_memory_pool()<br/>━━━━━━━━━━<br/>If compiled with jemalloc"]
        Mimalloc["mimalloc_memory_pool()<br/>━━━━━━━━━━<br/>If compiled with mimalloc"]
    end
    
    subgraph "Wrapper Pools"
        Logging["LoggingMemoryPool<br/>━━━━━━━━━━<br/>Track allocations"]
        Proxy["ProxyMemoryPool<br/>━━━━━━━━━━<br/>Custom behavior"]
    end
    
    subgraph "Pool Metrics"
        BytesAlloc["bytes_allocated()"]
        MaxMem["max_memory()"]
        TotalAlloc["total_bytes_allocated()"]
        NumAlloc["num_allocations()"]
    end
    
    Default --> Jemalloc
    Default --> Mimalloc
    Default --> System
    
    Logging --> Default
    Proxy --> Default
    
    Logging --> BytesAlloc
    Logging --> MaxMem
    Logging --> TotalAlloc
    Logging --> NumAlloc
```

**Configuration Example:**

```python
# Use specific pool for operations
pool = pa.jemalloc_memory_pool()
arr = pa.array([1, 2, 3], memory_pool=pool)

# Track allocations
logging_pool = pa.LoggingMemoryPool(pa.default_memory_pool())
# Use logging_pool for operations
```

Sources: [python/pyarrow/includes/libarrow.pxd:352-446](), [cpp/src/arrow/compute/api_scalar.cc:1-50]()

### Memory Pool Tuning

For jemalloc, decay time can be configured to control memory retention:

```python
# Set decay time in milliseconds
pa.jemalloc_set_decay_ms(1000)  # Release memory after 1 second
```

Metrics available from memory pools:

| Metric | Description |
|--------|-------------|
| `bytes_allocated()` | Current bytes allocated |
| `max_memory()` | Peak memory usage |
| `total_bytes_allocated()` | Cumulative allocations |
| `num_allocations()` | Number of allocation calls |

Sources: [python/pyarrow/includes/libarrow.pxd:439-448]()

### Compute Function Optimization

Performance considerations for compute functions:

```mermaid
graph TB
    subgraph "Function Selection"
        FuncName["Function Name<br/>━━━━━━━━━━<br/>e.g., 'add'"]
        InputTypes["Input Types<br/>━━━━━━━━━━<br/>Determine kernel"]
    end
    
    subgraph "Kernel Selection"
        TypeMatch["Type Matching<br/>━━━━━━━━━━<br/>Find compatible kernel"]
        SIMDLevel["SIMD Level<br/>━━━━━━━━━━<br/>Select optimized variant"]
    end
    
    subgraph "Execution Strategy"
        ArraySize["Array Size<br/>━━━━━━━━━━<br/>Small vs large"]
        Chunking["Chunked Arrays<br/>━━━━━━━━━━<br/>Process per chunk"]
        Parallelism["Thread Pool<br/>━━━━━━━━━━<br/>Parallel execution"]
    end
    
    subgraph "Optimizations"
        ImplicitCast["Implicit Casts<br/>━━━━━━━━━━<br/>Type promotion"]
        PreAlloc["Preallocate Nulls<br/>━━━━━━━━━━<br/>NullHandling strategy"]
        ZeroCopy["Zero-Copy Views<br/>━━━━━━━━━━<br/>When possible"]
    end
    
    FuncName --> TypeMatch
    InputTypes --> TypeMatch
    TypeMatch --> SIMDLevel
    SIMDLevel --> ArraySize
    ArraySize --> Chunking
    Chunking --> Parallelism
    
    Parallelism --> ImplicitCast
    ImplicitCast --> PreAlloc
    PreAlloc --> ZeroCopy
```

Sources: [cpp/src/arrow/compute/kernels/codegen_internal.h:1-200](), [cpp/src/arrow/compute/kernels/scalar_arithmetic.cc:1-100]()

### Implicit Cast Optimization

Arrow automatically promotes types to avoid loss of precision:

| Input Types | Common Type | Notes |
|-------------|-------------|-------|
| `int32, int32` | `int32` | No cast needed |
| `int16, int32` | `int32` | Promote int16 |
| `uint32, int32` | `int64` | Accommodate unsigned range |
| `float32, int64` | `float32` | Promote to float |

This follows the common numeric type rules documented in the compute functions specification.

Sources: [docs/source/cpp/compute.rst:122-173]()

### Caching Strategies

For repeated operations on the same data:

1. **Reuse Arrays**: Keep arrays in memory rather than recreating
2. **Combine Operations**: Use expression trees when available
3. **Dictionary Encoding**: For low-cardinality string data
4. **Chunked Arrays**: Balance chunk size (too small: overhead, too large: memory pressure)

```mermaid
graph LR
    subgraph "Dictionary Encoding"
        HighCard["High Cardinality<br/>━━━━━━━━━━<br/>Many unique values"] --> Regular["Regular Array<br/>━━━━━━━━━━<br/>Store directly"]
        LowCard["Low Cardinality<br/>━━━━━━━━━━<br/>Few unique values"] --> Dict["Dictionary Array<br/>━━━━━━━━━━<br/>dictionary + indices"]
        Dict --> SaveMem["Memory Savings<br/>━━━━━━━━━━<br/>Smaller storage"]
        Dict --> FastCompare["Fast Comparisons<br/>━━━━━━━━━━<br/>Index-based"]
    end
```

Sources: [python/pyarrow/array.pxi:599-661](), [python/pyarrow/tests/test_compute.py:1-100]()

### Benchmarking

To measure performance:

1. **Array Creation**: Track `bytes_allocated()` before/after
2. **Function Execution**: Time `call_function()` invocations
3. **Memory Pressure**: Monitor `max_memory()` of pool
4. **SIMD Verification**: Check `runtime_info.simd_level` matches expectations

**Example Profiling Pattern:**

```python
pool = pa.LoggingMemoryPool(pa.default_memory_pool())
initial_bytes = pool.bytes_allocated()

# Perform operations with memory_pool=pool

final_bytes = pool.bytes_allocated()
peak_bytes = pool.max_memory()
```

Sources: [python/pyarrow/includes/libarrow.pxd:352-359](), [python/pyarrow/tests/test_compute.py:278-290]()

### Kernel Implementation Guidelines

When implementing custom kernels for performance:

| Consideration | Recommendation |
|---------------|----------------|
| Null handling | Use `COMPUTED_PREALLOCATE` for predictable nulls |
| Array iteration | Process in blocks for cache locality |
| Type dispatch | Provide specialized implementations per type |
| SIMD | Consider vectorized implementations for numeric types |
| Memory allocation | Reuse buffers when possible |

Sources: [cpp/src/arrow/compute/kernels/codegen_internal.h:1-300](), [cpp/src/arrow/compute/kernels/scalar_arithmetic.cc:50-150]()

---

