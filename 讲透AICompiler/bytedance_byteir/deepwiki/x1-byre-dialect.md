<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Byre Dialect · fetched 2026-11-17 -->

# Byre Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/cmake/CMakeLists.txt](compiler/cmake/CMakeLists.txt)
- [compiler/cmake/mhlo.cmake](compiler/cmake/mhlo.cmake)
- [compiler/include/byteir-c/Dialects.h](compiler/include/byteir-c/Dialects.h)
- [compiler/include/byteir/Dialect/Byre/Passes.h](compiler/include/byteir/Dialect/Byre/Passes.h)
- [compiler/include/byteir/Dialect/Byre/Passes.td](compiler/include/byteir/Dialect/Byre/Passes.td)
- [compiler/include/byteir/Utils/OpInterfaceUtils.h](compiler/include/byteir/Utils/OpInterfaceUtils.h)
- [compiler/lib/CAPI/Dialects.cpp](compiler/lib/CAPI/Dialects.cpp)
- [compiler/lib/Dialect/Byre/CMakeLists.txt](compiler/lib/Dialect/Byre/CMakeLists.txt)
- [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp](compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp)
- [compiler/lib/Utils/OpInterfaceUtils.cpp](compiler/lib/Utils/OpInterfaceUtils.cpp)
- [compiler/python/CMakeLists.txt](compiler/python/CMakeLists.txt)
- [compiler/python/byteir/_mlir_libs/_site_initialize_0.py](compiler/python/byteir/_mlir_libs/_site_initialize_0.py)
- [compiler/python/gen_version.py](compiler/python/gen_version.py)
- [compiler/python/setup.py](compiler/python/setup.py)
- [compiler/python/version.txt](compiler/python/version.txt)
- [compiler/test/Dialect/Byre/canonicalize.mlir](compiler/test/Dialect/Byre/canonicalize.mlir)
- [compiler/tools/byteir-opt/CMakeLists.txt](compiler/tools/byteir-opt/CMakeLists.txt)
- [compiler/tools/byteir-opt/byteir-opt.cpp](compiler/tools/byteir-opt/byteir-opt.cpp)
- [runtime/VERSION_NUMBER](runtime/VERSION_NUMBER)
- [runtime/cmake/brt_ir.cmake](runtime/cmake/brt_ir.cmake)

</details>



The Byre (ByteIR Runtime) dialect is the final intermediate representation in the ByteIR compilation pipeline, serving as the runtime-executable IR that is consumed by the ByteIR Runtime (BRT). It provides a low-level abstraction for compute operations, memory operations, and entry point definitions that can be serialized to bytecode and loaded at runtime.

For information about the runtime execution of Byre modules, see [BRT Execution Engine](#5.1). For the compilation pipeline that produces Byre IR, see [Compilation Pipeline](#4.1).

## Purpose and Scope

The Byre dialect serves as the bridge between the compiler and runtime:

- **Runtime IR**: Represents executable operations in a device-agnostic manner
- **Serialization**: Supports bytecode serialization with versioning for deployment
- **Entry Points**: Defines function entry points with argument metadata for runtime binding
- **Memory Management**: Provides operations for memory aliasing and data movement
- **Compute Abstraction**: Abstracts kernel launches and custom calls through a unified interface

## Dialect Structure

The Byre system consists of two related dialects:

| Dialect | Namespace | Purpose |
|---------|-----------|---------|
| **Byre Dialect** | `byre` | Standard MLIR representation with full type system |
| **Byre Serial Dialect** | `byre_serial` | Simplified, serializable form for bytecode encoding |

```mermaid
graph LR
    subgraph "Compilation"
        MHLO["MHLO/Cat Dialect<br/>High-level operations"]
        BYRE["Byre Dialect<br/>func.func with byre ops"]
        SERIAL["Byre Serial Dialect<br/>Simplified IR"]
        BYTECODE["Bytecode File<br/>.mlir.bc"]
    end
    
    subgraph "Runtime Loading"
        LOAD["Load Bytecode"]
        DESERIAL["Deserialize to Byre Serial"]
        CONVERT["Convert to Byre"]
        EXEC["BRT Execution"]
    end
    
    MHLO --> BYRE
    BYRE --> SERIAL
    SERIAL --> BYTECODE
    
    BYTECODE --> LOAD
    LOAD --> DESERIAL
    DESERIAL --> CONVERT
    CONVERT --> EXEC
```

**Diagram**: Byre dialect compilation and runtime loading flow

Sources: [compiler/include/byteir/Dialect/Byre/Passes.td:66-89](), [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:1-150]()

## Core Operations

### Entry Point Operations

Entry point functions are marked with the `byre.entry_point` attribute and use argument attributes to specify runtime binding information:

```mlir
func.func @main(
  %arg0: memref<256xf32> {byre.argtype = 1: i32, byre.argname = "Input"},
  %arg1: memref<256xf32> {byre.argtype = 2: i32, byre.argname = "Output"}
) attributes {byre.entry_point}
```

**Argument Attributes**:
- `byre.argtype`: Specifies whether argument is input (1) or output (2)
- `byre.argname`: Human-readable name for runtime binding

### Compute Operations

The `byre.compute` operation represents computational kernels:

```mlir
byre.compute @PTXOp(%input, %output) {
  BlockSize.x = 256 : i32,
  GridSize.x = 1 : i32,
  kernel_name = "my_kernel",
  memory_effects = [1 : i32, 2 : i32]
} : memref<256xf32>, memref<256xf32>
```

**Attributes**:
- `@callee`: Symbol reference to the computation (e.g., PTX kernel, CPU function, custom call)
- `BlockSize.*`, `GridSize.*`: CUDA launch configuration
- `kernel_name`: Name of the kernel for backend dispatch
- `memory_effects`: Indicates read (1) or write (2) effects on each operand
- `arg_ranks`: Rank information for each tensor argument

Sources: [compiler/test/Dialect/Byre/canonicalize.mlir:15-16](), [compiler/test/Dialect/Byre/canonicalize.mlir:26-27]()

### Memory Operations

```mermaid
graph TB
    subgraph "Byre Memory Operations"
        ALIAS["byre.alias<br/>Create view with offset"]
        COPY["byre.copy<br/>Device-to-device copy"]
        GROUP["byre.group_copy<br/>Batched copy operations"]
    end
    
    subgraph "Use Cases"
        ALIAS_USE["Memory aliasing<br/>Offset calculations<br/>Type reinterpretation"]
        COPY_USE["H2D, D2H, D2D transfers<br/>Explicit synchronization"]
        GROUP_USE["Batched data movement<br/>Multi-buffer operations"]
    end
    
    ALIAS --> ALIAS_USE
    COPY --> COPY_USE
    GROUP --> GROUP_USE
```

**Diagram**: Byre memory operations and their use cases

#### byre.alias

Creates a view into an existing buffer with an offset:

```mlir
%view = "byre.alias"(%buffer) {offset = 128 : i64} 
  : (memref<512xf32>) -> memref<256xf32>
```

**Canonicalization**: The dialect includes patterns to collapse nested aliases and remove identity aliases:

```mlir
// Before
%0 = "byre.alias"(%arg0) {offset = 128 : i64} : (memref<512xf32>) -> memref<256xf32>
%1 = "byre.alias"(%0) {offset = 32 : i64} : (memref<256xf32>) -> memref<128xf32>

// After canonicalization
%1 = "byre.alias"(%arg0) {offset = 160 : i64} : (memref<512xf32>) -> memref<128xf32>
```

Sources: [compiler/test/Dialect/Byre/canonicalize.mlir:6-9]()

#### byre.copy

Explicit data movement between memory spaces:

```mlir
byre.copy(%src, %dst) {callee = "d2h"} : memref<256xf32>, memref<256xf32>
```

**Callee Options**:
- `"d2h"`: Device to host transfer
- `"h2d"`: Host to device transfer  
- `"d2d"`: Device to device transfer

#### byre.group_copy

Batched copy operations that can be optimized together:

```mlir
"byre.group_copy"(%src1, %src2, %dst1, %dst2) {callee = "d2h_array"} 
  : (memref<100xf32>, memref<200xf32>, memref<100xf32>, memref<200xf32>) -> ()
```

Sources: [compiler/test/Dialect/Byre/canonicalize.mlir:64-69]()

## Serialization and Versioning

The Byre dialect supports versioned serialization to bytecode format for deployment and distribution.

### Version Structure

```mermaid
graph TB
    subgraph "Version Components"
        MAJOR["Major Version<br/>Breaking changes"]
        MINOR["Minor Version<br/>Feature additions"]
        PATCH["Patch Version<br/>Bug fixes"]
    end
    
    subgraph "Version String Format"
        FORMAT["BYRE_major_minor_patch<br/>Example: BYRE_1_0_0"]
    end
    
    subgraph "Supported Versions"
        V100["1.0.0<br/>Initial stable version"]
        CURRENT["current<br/>Alias for latest"]
    end
    
    MAJOR --> FORMAT
    MINOR --> FORMAT
    PATCH --> FORMAT
    
    FORMAT --> V100
    FORMAT --> CURRENT
```

**Diagram**: Byre version structure and format

The version system tracks three components:

| Component | Purpose | Breaking Change |
|-----------|---------|-----------------|
| Major | Incompatible IR changes | Yes |
| Minor | New features, backward compatible | No |
| Patch | Bug fixes, fully compatible | No |

**Supported Versions**: Currently, version 1.0.0 is supported, defined in [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:45]().

Sources: [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:34-58]()

### Serialization Interfaces

Operations, types, and attributes implement serialization interfaces to support versioning:

```cpp
// SerializableOpInterface - Operations
Version getMinVersion();  // Minimum supported version
Version getMaxVersion();  // Maximum supported version

// SerializableTypeInterface - Types
// SerializableAttrInterface - Attributes
```

The system verifies compatibility by walking all operations, types, and attributes in a module:

```cpp
LogicalResult verifySerializableIRVersion(Operation *topLevelOp, const Version &version);
LogicalResult convertToVersion(Operation *topLevelOp, const Version &version);
```

Sources: [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp:80-149]()

## Dialect Passes

### Serialization Passes

The Byre dialect provides passes for converting between the standard and serializable forms:

```mermaid
graph LR
    BYRE["Byre Dialect<br/>Standard MLIR IR"]
    SERIAL["Byre Serial Dialect<br/>Simplified for encoding"]
    BYTECODE["Bytecode File<br/>.mlir.bc"]
    
    BYRE -->|"ByreToByreSerial<br/>--byre-to-byre-serial"| SERIAL
    SERIAL -->|"DumpByre<br/>--dump-byre"| BYTECODE
    
    BYTECODE -->|"LoadByre<br/>--load-byre"| SERIAL
    SERIAL -->|"ByreSerialToByre<br/>--byre-serial-to-byre"| BYRE
```

**Diagram**: Byre serialization pass pipeline

| Pass | Flag | Purpose |
|------|------|---------|
| **ByreToByreSerial** | `--byre-to-byre-serial` | Convert standard Byre to serializable form |
| **DumpByre** | `--dump-byre` | Serialize to bytecode file |
| **LoadByre** | `--load-byre` | Load bytecode from file |
| **ByreSerialToByre** | `--byre-serial-to-byre` | Convert serializable form back to standard |

**DumpByre Options**:
```bash
byteir-opt --dump-byre="file-name=output.mlir.bc version=1.0.0" input.mlir
```

Sources: [compiler/include/byteir/Dialect/Byre/Passes.td:28-89]()

### Canonicalization

The Byre dialect includes canonicalization patterns for optimization:

**Alias Collapsing**: Nested `byre.alias` operations are merged:
```mlir
// Pattern: alias(alias(x, offset1), offset2) → alias(x, offset1 + offset2)
```

**Identity Alias Removal**: Aliases with zero offset and identical types are eliminated:
```mlir
// Pattern: alias(x, offset=0) where type(x) == type(result) → x
```

**Group Copy Simplification**: Single-element group copies are converted to regular copies.

Sources: [compiler/test/Dialect/Byre/canonicalize.mlir:1-70]()

## Module Structure

A complete Byre module has the following structure:

```mlir
module attributes {byre.container_module} {
  // Entry point function
  func.func @main(
    %arg0: memref<256xf32> {byre.argtype = 1: i32, byre.argname = "input"},
    %arg1: memref<256xf32> {byre.argtype = 2: i32, byre.argname = "output"}
  ) attributes {byre.entry_point} {
    // Memory allocation
    %buffer = memref.alloc() : memref<512xf32>
    
    // Memory aliasing
    %view = "byre.alias"(%buffer) {offset = 128 : i64} 
      : (memref<512xf32>) -> memref<256xf32>
    
    // Compute operation
    byre.compute @PTXOp(%arg0, %view) {
      kernel_name = "my_kernel",
      memory_effects = [1 : i32, 2 : i32]
    } : memref<256xf32>, memref<256xf32>
    
    // Data movement
    byre.copy(%view, %arg1) {callee = "d2d"} 
      : memref<256xf32>, memref<256xf32>
    
    return
  }
}
```

**Key Module Attributes**:
- `byre.container_module`: Marks the module as a Byre container

Sources: [compiler/test/Dialect/Byre/canonicalize.mlir:3-17]()

## Dialect Registration

The Byre dialects are registered through the CAPI and Python bindings:

**C API Registration**:
```cpp
MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Byre, byre, mlir::byre::ByreDialect)
MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(ByreSerial, byre_serial, 
                                      mlir::byre::serialization::ByreSerialDialect)
```

**Python Registration**:
```python
def context_init_hook(context):
    register_byre_dialect(context)
    register_byre_serial_dialect(context)
```

Sources: [compiler/lib/CAPI/Dialects.cpp:39-41](), [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:12-13]()

## Integration with Runtime

The ByteIR Runtime (BRT) consumes Byre modules for execution:

```mermaid
graph TB
    subgraph "Byre Module"
        ENTRY["func.func with<br/>byre.entry_point"]
        COMPUTE["byre.compute ops<br/>Kernel references"]
        MEMORY["byre.copy/alias ops<br/>Memory operations"]
    end
    
    subgraph "BRT Loading"
        SESSION["brt.Session<br/>Load module"]
        BIND["Request Context<br/>Bind I/O"]
        DISPATCH["Custom Call Dispatcher<br/>Route to backends"]
    end
    
    subgraph "Execution"
        PTX["PTX Executor<br/>GPU kernels"]
        CPU["CPU Executor<br/>LLVM JIT"]
        AIT["AIT Executor<br/>Fused ops"]
    end
    
    ENTRY --> SESSION
    COMPUTE --> DISPATCH
    MEMORY --> DISPATCH
    
    SESSION --> BIND
    BIND --> DISPATCH
    
    DISPATCH --> PTX
    DISPATCH --> CPU
    DISPATCH --> AIT
```

**Diagram**: Byre module loading and execution in BRT

**Execution Flow**:
1. `brt.Session` loads the serialized Byre module
2. Entry point metadata is used to create I/O binding interface
3. `byre.compute` operations are dispatched to appropriate executors (PTX, CPU, AIT)
4. `byre.copy` operations trigger data movement between memory spaces
5. `byre.alias` operations are resolved to memory offsets during execution

For detailed runtime execution, see [BRT Execution Engine](#5.1).

Sources: Diagram 5 from architecture overview

## Build Configuration

The Byre dialect is built as part of the ByteIR compiler infrastructure:

**CMake Configuration**:
- **Dialect Library**: `MLIRByreDialect` - Core dialect operations and interfaces
- **Serialization Library**: `MLIRByreSerialization` - Bytecode encoding and versioning
- **Pass Library**: `ByteIRByrePasses` - Transformation and serialization passes

**Dependencies**:
```cmake
LINK_LIBS PUBLIC
  MLIRDLTIDialect
  MLIRIR
  MLIRMemRefDialect
  MLIRSideEffectInterfaces
  MLIRSupport
  MLIRLLVMDialect
```

Sources: [compiler/lib/Dialect/Byre/CMakeLists.txt:1-60]()

## Version Management

Version information is synchronized across the compiler and runtime:

**Compiler Version**: [compiler/python/version.txt:1]()
```
1.9.3.0
```

**Runtime Version**: [runtime/VERSION_NUMBER:1]()
```
1.9.3.0
```

The version file is used during Python package generation to ensure version consistency:

```python
version = get_byteir_version_and_generate_versoin_file(
    version_txt, version_file, root_path, dev=False
)
```

Sources: [compiler/python/setup.py:13-15](), [compiler/python/gen_version.py:10-26]()

---

