<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Other Dialects · fetched 2026-11-17 -->

# Other Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/cmake/CMakeLists.txt](compiler/cmake/CMakeLists.txt)
- [compiler/cmake/mhlo.cmake](compiler/cmake/mhlo.cmake)
- [compiler/include/byteir-c/Dialects.h](compiler/include/byteir-c/Dialects.h)
- [compiler/include/byteir/Utils/OpInterfaceUtils.h](compiler/include/byteir/Utils/OpInterfaceUtils.h)
- [compiler/lib/CAPI/Dialects.cpp](compiler/lib/CAPI/Dialects.cpp)
- [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp](compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp)
- [compiler/lib/Utils/OpInterfaceUtils.cpp](compiler/lib/Utils/OpInterfaceUtils.cpp)
- [compiler/python/CMakeLists.txt](compiler/python/CMakeLists.txt)
- [compiler/python/byteir/_mlir_libs/_site_initialize_0.py](compiler/python/byteir/_mlir_libs/_site_initialize_0.py)
- [compiler/python/setup.py](compiler/python/setup.py)
- [compiler/tools/byteir-opt/CMakeLists.txt](compiler/tools/byteir-opt/CMakeLists.txt)
- [compiler/tools/byteir-opt/byteir-opt.cpp](compiler/tools/byteir-opt/byteir-opt.cpp)
- [frontends/torch-frontend/scripts/build_and_test.sh](frontends/torch-frontend/scripts/build_and_test.sh)
- [frontends/torch-frontend/scripts/envsetup.sh](frontends/torch-frontend/scripts/envsetup.sh)
- [frontends/torch-frontend/third_party/patches/fx_importer.patch](frontends/torch-frontend/third_party/patches/fx_importer.patch)
- [frontends/torch-frontend/torch-cpu-requirements.txt](frontends/torch-frontend/torch-cpu-requirements.txt)
- [frontends/torch-frontend/torch-cuda-requirements.txt](frontends/torch-frontend/torch-cuda-requirements.txt)
- [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py](frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py](frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py)
- [runtime/cmake/brt_ir.cmake](runtime/cmake/brt_ir.cmake)
- [runtime/python/examples/distribute_mlp.py](runtime/python/examples/distribute_mlp.py)

</details>



This page documents ByteIR's supporting dialects that complement the core MHLO, Byre, and Cat dialects. These dialects provide specialized functionality for collective communication (Ccl), acceleration (Ace), shape operations (ShapeExt), extended linalg operations (LinalgExt), and Byre serialization (ByreSerial). For information about the primary runtime dialect, see [Byre Dialect](#4.2.2). For specialized fused operations, see [Cat Dialect](#4.2.3).

## Overview

ByteIR includes several specialized dialects beyond the core compilation pipeline:

| Dialect | Namespace | Purpose |
|---------|-----------|---------|
| **Ccl** | `ccl` | Collective communication operations for distributed execution |
| **Lccl** | `lccl` | Lower-level collective communication operations |
| **Ace** | `ace` | Acceleration dialect for specialized operations |
| **Lace** | `lace` | Lower-level acceleration operations |
| **ShapeExt** | `shape_ext` | Extended shape inference and manipulation |
| **LinalgExt** | `linalg_ext` | Extended linalg operations with tiling interfaces |
| **ByreSerial** | `byre_serial` | Byre dialect serialization support |

These dialects are registered alongside the core dialects and provide extension points for specialized transformations.

**Sources:** [compiler/lib/CAPI/Dialects.cpp:1-54](), [compiler/tools/byteir-opt/byteir-opt.cpp:1-165]()

## Dialect Registration Architecture

```mermaid
graph TB
    subgraph "C API Layer"
        CAPI["byteirRegisterDialectExtensions()"]
        CAPI_ACE["mlirRegisterAceDialect()"]
        CAPI_CCL["mlirRegisterCclDialect()"]
        CAPI_BYRE_SERIAL["mlirRegisterByreSerialDialect()"]
    end
    
    subgraph "Dialect Registry"
        REG["DialectRegistry"]
        EXT_REG["Extension Registration"]
    end
    
    subgraph "Core Dialects"
        ACE["mlir::ace::AceDialect"]
        CCL["mlir::ccl::CclDialect"]
        LACE["mlir::lace::LaceDialect"]
        LCCL["mlir::lccl::LcclDialect"]
        SHAPE_EXT["mlir::shape_ext::ShapeExtDialect"]
        LINALG_EXT["mlir::linalg_ext::LinalgExtDialect"]
        BYRE_SERIAL["mlir::byre::serialization::ByreSerialDialect"]
    end
    
    subgraph "Transform Extensions"
        CCL_TRANSFORM["ccl::registerTransformDialectExtension()"]
        LINALG_TRANSFORM["linalg_ext::registerTransformDialectExtension()"]
        TENSOR_TILING["tensor_ext::registerTilingInterfaceExternalModels()"]
        GPU_TRANSFORM["gpu_ext::registerTransformDialectExtension()"]
        TRANSFORM_EXT["transform_ext::registerTransformDialectExtension()"]
    end
    
    subgraph "Python Initialization"
        PY_INIT["_site_initialize_0.py::context_init_hook()"]
        PY_REG_ACE["register_ace_dialect()"]
        PY_REG_CCL["register_ccl_dialect()"]
        PY_REG_BYRE_SERIAL["register_byre_serial_dialect()"]
        PY_REG_EXT["register_dialect_extensions()"]
    end
    
    CAPI --> REG
    CAPI_ACE --> ACE
    CAPI_CCL --> CCL
    CAPI_BYRE_SERIAL --> BYRE_SERIAL
    
    ACE --> REG
    CCL --> REG
    LACE --> REG
    LCCL --> REG
    SHAPE_EXT --> REG
    LINALG_EXT --> REG
    BYRE_SERIAL --> REG
    
    CCL_TRANSFORM --> EXT_REG
    LINALG_TRANSFORM --> EXT_REG
    TENSOR_TILING --> EXT_REG
    GPU_TRANSFORM --> EXT_REG
    TRANSFORM_EXT --> EXT_REG
    
    EXT_REG --> REG
    CAPI --> EXT_REG
    
    PY_INIT --> PY_REG_ACE
    PY_INIT --> PY_REG_CCL
    PY_INIT --> PY_REG_BYRE_SERIAL
    PY_INIT --> PY_REG_EXT
    
    PY_REG_ACE --> CAPI_ACE
    PY_REG_CCL --> CAPI_CCL
    PY_REG_BYRE_SERIAL --> CAPI_BYRE_SERIAL
    PY_REG_EXT --> CAPI
```

**Sources:** [compiler/lib/CAPI/Dialects.cpp:36-53](), [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-18](), [compiler/tools/byteir-opt/byteir-opt.cpp:137-161]()

## Ccl Dialect

The **Ccl (Collective Communication Library) dialect** provides operations for distributed multi-GPU execution. It represents collective operations used in distributed training and inference, targeting NCCL or similar backends.

### Core Operations

The Ccl dialect implements standard collective operations for distributed computing:

| Operation | Syntax | Description |
|-----------|--------|-------------|
| `ccl.all_reduce` | `ccl.all_reduce(%tensor, "sum", [[ranks]])` | Reduce tensors across all ranks |
| `ccl.all_gather` | `ccl.all_gather(%tensor, axis, [[ranks]])` | Gather tensors from all ranks |
| `ccl.reduce_scatter` | `ccl.reduce_scatter(%tensor, "sum", axis, [[ranks]])` | Reduce and scatter across ranks |
| `ccl.broadcast` | `ccl.broadcast(%tensor, root, [[ranks]])` | Broadcast from a root rank |

### PyTorch Integration

The Ccl dialect integrates with PyTorch's `torch.distributed._functional_collectives` module. The torch-frontend applies a patch to `fx_importer.py` to handle c10d functional collectives during graph import.

```mermaid
graph LR
    subgraph "PyTorch Frontend"
        FUNCOL["funcol.all_reduce()"]
        FX_GRAPH["FX Graph"]
        FX_PATCH["fx_importer.patch:<br/>_import_torch_c10d_functional_op_overload()"]
    end
    
    subgraph "StableHLO IR"
        OP["torch.operator<br/>c10d_functional.all_reduce"]
    end
    
    subgraph "Ccl Dialect"
        CCL_OP["ccl.all_reduce<br/>reduction='sum'<br/>replica_groups=[[ranks]]"]
    end
    
    subgraph "Runtime"
        NCCL["NCCL Backend"]
        CCL_EXEC["CCL Operation<br/>Execution"]
    end
    
    FUNCOL --> FX_GRAPH
    FX_GRAPH --> FX_PATCH
    FX_PATCH --> OP
    OP --> CCL_OP
    CCL_OP --> CCL_EXEC
    CCL_EXEC --> NCCL
```

The patch at [frontends/torch-frontend/third_party/patches/fx_importer.patch:32-86]() adds special handling for c10d_functional operations:

- Resolves process group names to global ranks
- Extracts `group_name`, `group_size`, and `tag` parameters
- Replaces internal process group references with explicit rank lists
- Converts `c10d_functional` namespace to unified `ccl` operations

### Distributed Execution Example

The following test demonstrates Ccl operation compilation and execution:

```python
# From test_ccl.py
class AllReduceModule(torch.nn.Module):
    def forward(self, x):
        return funcol.all_reduce(x, "sum", [0, 1, 2, 3])

# Compile to StableHLO with Ccl operations
prog = torch.export.export(module, tuple(inputs))
module = compile_dynamo_model(prog, "stablehlo")

# Generated IR contains:
# ccl.all_reduce %arg0, reduction = "sum", replica_groups = [[0, 1, 2, 3]]
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:14-102](), [frontends/torch-frontend/third_party/patches/fx_importer.patch:32-86](), [runtime/python/examples/distribute_mlp.py:1-139]()

## Ace Dialect

The **Ace (Acceleration) dialect** provides high-level acceleration operations. It serves as an abstraction layer for specialized compute operations.

### Dialect Definition

The Ace dialect is defined in the `mlir::ace` namespace and registered through the CAPI:

```cpp
MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Ace, ace, mlir::ace::AceDialect)
```

### Pass Registration

Ace-specific transformation passes are registered via `registerByteIRAcePasses()`:

**Sources:** [compiler/lib/CAPI/Dialects.cpp:37](), [compiler/tools/byteir-opt/byteir-opt.cpp:15-16,115](), [compiler/include/byteir-c/Dialects.h:28]()

## Lace Dialect

The **Lace (Lower Acceleration) dialect** provides lower-level acceleration primitives, serving as a target for lowering from Ace dialect operations.

### Registration

```cpp
registry.insert<mlir::lace::LaceDialect>();
```

The Lace dialect is registered in `byteir-opt` but does not currently expose Python bindings, indicating it is primarily used in internal compiler passes.

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:27,150]()

## Lccl Dialect

The **Lccl (Lower Collective Communication Library) dialect** provides lower-level collective communication primitives, serving as a target for lowering from Ccl dialect operations.

### Registration

```cpp
registry.insert<mlir::lccl::LcclDialect>();
```

Similar to Lace, Lccl is registered in the compiler tool but not exposed in Python bindings.

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:28,151]()

## ShapeExt Dialect

The **ShapeExt dialect** extends MLIR's shape dialect with additional shape inference and manipulation operations used throughout ByteIR's shape analysis passes.

### Dialect Definition

```cpp
registry.insert<mlir::shape_ext::ShapeExtDialect>();
```

### Pass Integration

Shape passes registered via `registerByteIRShapePasses()` utilize ShapeExt operations for:
- Static shape inference
- Bounded shape inference  
- Shape reification
- Dynamic shape registration

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:34,124,152]()

## LinalgExt Dialect

The **LinalgExt dialect** extends MLIR's Linalg dialect with additional structured operations and tiling interface implementations.

### Transform Dialect Extensions

LinalgExt registers transform dialect operations for advanced tiling and fusion:

```cpp
linalg_ext::registerTransformDialectExtension(registry);
```

The extension provides:
- Custom tiling strategies
- Fusion patterns for LinalgExt operations
- Transform dialect operations for code generation

### Pass Registration

```cpp
registerByteIRLinalgPasses();
```

LinalgExt passes include tensor-level and memref-level optimizations integrated into the compilation pipeline.

**Sources:** [compiler/lib/CAPI/Dialects.cpp:48](), [compiler/tools/byteir-opt/byteir-opt.cpp:29-31,120,153,157]()

## ByreSerial Dialect

The **ByreSerial (Byre Serialization) dialect** provides serialization support for the Byre runtime dialect, enabling versioned bytecode emission.

### Serialization Infrastructure

```mermaid
graph TB
    subgraph "Byre Operations"
        BYRE_OPS["Byre Dialect Ops"]
    end
    
    subgraph "Serialization Interfaces"
        SERIAL_OP["SerializableOpInterface"]
        SERIAL_ATTR["SerializableAttrInterface"]
        SERIAL_TYPE["SerializableTypeInterface"]
    end
    
    subgraph "ByreSerial Dialect"
        VERSION["Version Management<br/>major.minor.patch"]
        VERIFY["verifySerializableIRVersion()"]
        CONVERT["convertToVersion()"]
    end
    
    subgraph "Bytecode Output"
        PRODUCER["BytecodeProducerString<br/>BYRE_1_0_0"]
        BYTECODE["MLIR Bytecode<br/>with Native Properties"]
    end
    
    BYRE_OPS --> SERIAL_OP
    BYRE_OPS --> SERIAL_ATTR
    BYRE_OPS --> SERIAL_TYPE
    
    SERIAL_OP --> VERSION
    SERIAL_ATTR --> VERSION
    SERIAL_TYPE --> VERSION
    
    VERSION --> VERIFY
    VERSION --> CONVERT
    
    VERIFY --> PRODUCER
    CONVERT --> PRODUCER
    PRODUCER --> BYTECODE
```

### Version Management

The ByreSerial dialect implements versioning for backward and forward compatibility:

```cpp
// Version structure: major.minor.patch
struct Version {
    uint32_t major;
    uint32_t minor;
    uint32_t patch;
    
    std::string getBytecodeProducerString() const;
    static Version getCurrentVersion();
    static bool checkSupportedVersion(const Version &version);
};
```

Supported versions are tracked in [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:43-47]():
```cpp
static SmallVector<Version> gVersions = {{1, 0, 0}};
```

### Serialization Verification

Operations, attributes, and types implement `SerializableOpInterface`, `SerializableAttrInterface`, and `SerializableTypeInterface` to declare their supported version ranges. The `verifySerializableIRVersion()` function walks the IR to ensure all entities are compatible with the target version.

**Sources:** [compiler/lib/CAPI/Dialects.cpp:40-41](), [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:1-150](), [compiler/tools/byteir-opt/byteir-opt.cpp:20,146]()

## Extension Mechanisms

ByteIR uses MLIR's dialect extension system to add custom interfaces and transformations to existing dialects.

### Interface Extensions

```cpp
void byteirRegisterDialectExtensions(MlirContext context) {
  DialectRegistry registry;
  registerOpInterfaceExtensions(registry);
  registerPDLPatternHooksInterface(registry);
  // ... register transform extensions
  unwrap(context)->appendDialectRegistry(registry);
}
```

The `registerOpInterfaceExtensions()` function allows overriding operation interface implementations without modifying the original dialect definitions:

```cpp
template <typename Op, typename Interface, auto method>
struct OpInterfaceOverrider {
  static void apply(const Impl &impl);
};
```

This mechanism is controlled by the `--enable-op-interface-extensions` flag in `byteir-opt`.

**Sources:** [compiler/lib/CAPI/Dialects.cpp:43-53](), [compiler/lib/Utils/OpInterfaceUtils.cpp:29-90](), [compiler/include/byteir/Utils/OpInterfaceUtils.h:23-108]()

## Dialect Usage in byteir-opt

The `byteir-opt` tool registers all dialects and their associated passes:

```cpp
// Core dialect registration
registry.insert<mlir::ace::AceDialect>();
registry.insert<mlir::byre::ByreDialect>();
registry.insert<mlir::byre::serialization::ByreSerialDialect>();
registry.insert<mlir::ccl::CclDialect>();
registry.insert<mlir::lace::LaceDialect>();
registry.insert<mlir::lccl::LcclDialect>();
registry.insert<mlir::shape_ext::ShapeExtDialect>();
registry.insert<mlir::linalg_ext::LinalgExtDialect>();

// Pass registration
registerByteIRAcePasses();
registerByteIRCclPasses();
registerByteIRShapePasses();
registerByteIRLinalgPasses();

// Extension registration
ccl::registerTransformDialectExtension(registry);
linalg_ext::registerTransformDialectExtension(registry);
transform_ext::registerTransformDialectExtension(registry);
tensor_ext::registerTilingInterfaceExternalModels(registry);
gpu_ext::registerTransformDialectExtension(registry);
```

These dialects can be used via command-line passes in `byteir-opt` for testing and development.

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:109-164]()

## Python Bindings

Python bindings for the supporting dialects are initialized automatically when importing `byteir`:

```python
def context_init_hook(context):
    register_ace_dialect(context)
    register_ccl_dialect(context)
    register_byre_serial_dialect(context)
    register_dialect_extensions(context)
    context.allow_unregistered_dialects = True
```

This initialization occurs in the `_site_initialize_0.py` module, ensuring dialects are available for Python-based compilation workflows.

**Sources:** [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-18]()

## CMake Build Configuration

The supporting dialects are built as part of the ByteIR compiler libraries:

```cmake
# Dialect libraries collected in BYTEIR_DIALECT_LIBS
get_property(byteir_dialect_libs GLOBAL PROPERTY BYTEIR_DIALECT_LIBS)

# Included in byteir-opt linking
target_link_libraries(byteir-opt PRIVATE ${byteir_dialect_libs})
```

CAPI aggregation bundles all dialect C APIs for Python bindings:

```cmake
add_mlir_python_common_capi_library(ByteIRCAPIAggregation
  DECLARED_SOURCES
    ByteIRPythonSources
    ByteIRPythonExtensions
)
```

**Sources:** [compiler/tools/byteir-opt/CMakeLists.txt:10-11,38](), [compiler/python/CMakeLists.txt:65-79]()

---

