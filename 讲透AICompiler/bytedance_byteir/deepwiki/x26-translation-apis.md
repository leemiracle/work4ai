<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Translation APIs · fetched 2026-11-17 -->

# Translation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir-c/Translation.h](compiler/include/byteir-c/Translation.h)
- [compiler/include/byteir/Utils/ModuleUtils.h](compiler/include/byteir/Utils/ModuleUtils.h)
- [compiler/lib/CAPI/Translation.cpp](compiler/lib/CAPI/Translation.cpp)
- [compiler/lib/Utils/ModuleUtils.cpp](compiler/lib/Utils/ModuleUtils.cpp)
- [compiler/python/ByteIRModules.cpp](compiler/python/ByteIRModules.cpp)
- [compiler/python/test/api/test_py_api.py](compiler/python/test/api/test_py_api.py)
- [compiler/test/Utils/testMergeTwoModulesCase2.mlir](compiler/test/Utils/testMergeTwoModulesCase2.mlir)
- [compiler/test/Utils/testMergeTwoModulesCase2_1.mlir](compiler/test/Utils/testMergeTwoModulesCase2_1.mlir)

</details>



This page documents the translation APIs that convert MLIR modules into executable formats and serializable bytecode. These APIs provide both C-level interfaces and Python bindings for generating PTX files (CUDA kernels), LLVM IR/Bitcode (CPU code), and Byre serialized bytecode (runtime artifacts). For information about the overall code generation pipeline, see [Code Generation](#4.4). For details about module manipulation utilities, see [Module Utilities](#4.4.2).

## Overview

The translation APIs serve as the final stage of ByteIR's compilation pipeline, converting optimized MLIR dialects into target-specific executable formats. The system provides three primary translation paths:

- **PTX Translation**: Converts GPU-targeting MLIR modules to PTX assembly files for CUDA execution
- **LLVM Translation**: Converts CPU-targeting MLIR modules to LLVM IR or Bitcode for CPU execution
- **Byre Serialization**: Converts Byre dialect modules to versioned bytecode format for runtime loading

All translation functions are implemented in C with CAPI wrappers and exposed to Python through pybind11 bindings.

Sources: [compiler/lib/CAPI/Translation.cpp:1-183](), [compiler/include/byteir-c/Translation.h:1-57]()

## Translation Architecture

```mermaid
graph TB
    subgraph "MLIR Module Input"
        GPU_MODULE["GPU MLIR Module<br/>(NVVM/GPU dialects)"]
        CPU_MODULE["CPU MLIR Module<br/>(LLVM dialect)"]
        BYRE_MODULE["Byre MLIR Module<br/>(byre dialect)"]
    end
    
    subgraph "C API Layer"
        REG_DIALECTS["byteirRegisterTranslationDialects<br/>Registers LLVM/NVVM/GPU dialects"]
        TO_PTX["byteirTranslateToPTX<br/>Generate PTX files"]
        TO_LLVMBC["byteirTranslateToLLVMBC<br/>Generate LLVM Bitcode"]
        TO_LLVMIR["byteirTranslateToLLVMIR<br/>Generate LLVM IR"]
        SERIALIZE["byteirSerializeByre<br/>Serialize to .mlirbc"]
        DESERIALIZE["byteirDeserializeByre<br/>Deserialize from .mlirbc"]
    end
    
    subgraph "Python Bindings"
        PY_PTX["translate_to_ptx"]
        PY_LLVMBC["translate_to_llvmbc"]
        PY_LLVMIR["translate_to_llvmir"]
        PY_SERIALIZE["serialize_byre"]
        PY_DESERIALIZE["deserialize_byre"]
    end
    
    subgraph "Output Artifacts"
        PTX_FILES["PTX Files<br/>*.ptx"]
        LLVM_BC["LLVM Bitcode<br/>*.ll.bc"]
        LLVM_IR["LLVM IR<br/>*.ll"]
        MLIRBC["Byre Bytecode<br/>*.mlirbc"]
    end
    
    GPU_MODULE --> TO_PTX
    CPU_MODULE --> TO_LLVMBC
    CPU_MODULE --> TO_LLVMIR
    BYRE_MODULE --> SERIALIZE
    MLIRBC --> DESERIALIZE
    
    REG_DIALECTS -.-> TO_PTX
    REG_DIALECTS -.-> TO_LLVMBC
    REG_DIALECTS -.-> TO_LLVMIR
    
    TO_PTX --> PY_PTX
    TO_LLVMBC --> PY_LLVMBC
    TO_LLVMIR --> PY_LLVMIR
    SERIALIZE --> PY_SERIALIZE
    DESERIALIZE --> PY_DESERIALIZE
    
    PY_PTX --> PTX_FILES
    PY_LLVMBC --> LLVM_BC
    PY_LLVMIR --> LLVM_IR
    PY_SERIALIZE --> MLIRBC
    PY_DESERIALIZE --> BYRE_MODULE
```

Sources: [compiler/lib/CAPI/Translation.cpp:46-183](), [compiler/python/ByteIRModules.cpp:243-300]()

## C API Functions

### Dialect Registration

The `byteirRegisterTranslationDialects` function registers all dialects and translations required for module conversion to LLVM IR or PTX.

| Function | Purpose |
|----------|---------|
| `byteirRegisterTranslationDialects` | Registers LLVM, NVVM, and GPU dialect translations in the provided MLIR context |

**Implementation Details:**
- Registers all standard MLIR dialects via `registerAllDialects`
- Registers all dialect extensions via `registerAllExtensions`
- Registers LLVM, NVVM, and GPU dialect to LLVM IR translations
- Must be called before any translation operation

Sources: [compiler/lib/CAPI/Translation.cpp:46-54](), [compiler/include/byteir-c/Translation.h:28-28]()

### PTX Translation

```mermaid
graph LR
    INPUT["MlirModule<br/>(GPU/NVVM dialect)"]
    FUNC["byteirTranslateToPTX"]
    TRANSLATE["translateToPTX<br/>(byteir/Target/PTX/ToPTX.h)"]
    OUTPUT["PTX Files<br/>{prefix}_{kernel}.ptx"]
    
    INPUT --> FUNC
    FUNC --> TRANSLATE
    TRANSLATE --> OUTPUT
    
    PARAMS["Parameters:<br/>- ptxFilePrefixName<br/>- gpuArch (e.g., sm_70)"]
    PARAMS -.-> FUNC
```

**Function Signature:**
```c
bool byteirTranslateToPTX(MlirModule module, 
                          MlirStringRef ptxFilePrefixName,
                          MlirStringRef gpuArch);
```

**Parameters:**
- `module`: MLIR module containing GPU/NVVM operations
- `ptxFilePrefixName`: Prefix for output PTX files (one file per kernel)
- `gpuArch`: Target GPU architecture (e.g., "sm_70", "sm_80")

**Behavior:**
- Calls `translateToPTX` with optimization level O3
- Generates one PTX file per GPU kernel function
- Returns `true` on success, `false` on failure

Sources: [compiler/lib/CAPI/Translation.cpp:56-64](), [compiler/include/byteir-c/Translation.h:30-32]()

### LLVM Bitcode Translation

**Function Signature:**
```c
bool byteirTranslateToLLVMBC(MlirModule module, 
                             MlirStringRef outputFile);
```

**Parameters:**
- `module`: MLIR module containing LLVM dialect operations
- `outputFile`: Path to output LLVM bitcode file

**Implementation:**
1. Creates an LLVM context
2. Translates MLIR module to LLVM IR using `mlir::translateModuleToLLVMIR`
3. Writes the LLVM module to file in bitcode format using `llvm::WriteBitcodeToFile`

Sources: [compiler/lib/CAPI/Translation.cpp:66-81](), [compiler/include/byteir-c/Translation.h:34-35]()

### LLVM IR Translation

**Function Signature:**
```c
bool byteirTranslateToLLVMIR(MlirModule module, 
                            MlirStringRef outputFile);
```

**Parameters:**
- `module`: MLIR module containing LLVM dialect operations
- `outputFile`: Path to output LLVM IR text file

**Implementation:**
Similar to bitcode translation, but outputs human-readable LLVM IR text using `llvmModule->print` instead of bitcode.

Sources: [compiler/lib/CAPI/Translation.cpp:83-98](), [compiler/include/byteir-c/Translation.h:37-38]()

## Byre Serialization APIs

### Serialization Process

```mermaid
graph TB
    INPUT["Input Byre Module"]
    CONVERT["convertToSerializableByre<br/>Normalize to serial form"]
    PARSE["Parse Target Version<br/>Version::parse()"]
    VERSION_CONVERT["convertToVersion<br/>Upgrade/Downgrade"]
    VERIFY["verifySerializableIR<br/>Check constraints"]
    WRITE["writeBytecodeToFile<br/>MLIR bytecode writer"]
    OUTPUT["Output .mlirbc file"]
    
    INPUT --> CONVERT
    CONVERT --> PARSE
    PARSE --> VERSION_CONVERT
    VERSION_CONVERT --> VERIFY
    VERIFY --> WRITE
    WRITE --> OUTPUT
    
    CONVERT -->|"Failure"| ERR1["Return false"]
    PARSE -->|"Invalid version"| ERR2["Return false"]
    VERSION_CONVERT -->|"Incompatible"| ERR3["Return false"]
    VERIFY -->|"Invalid IR"| ERR4["Return false"]
    WRITE -->|"I/O error"| ERR5["Return false"]
```

**Function Signature:**
```c
bool byteirSerializeByre(MlirModule module, 
                        MlirStringRef targetVersion,
                        MlirStringRef outputFile);
```

**Parameters:**
- `module`: MLIR module in Byre dialect
- `targetVersion`: Target version string (e.g., "1.0.0")
- `outputFile`: Path to output bytecode file

**Serialization Steps:**

1. **Convert to Serializable Form** - Calls `byre::convertToSerializableByre` to normalize the module into a serializable representation
2. **Parse Version** - Parses the target version string using `byre::serialization::Version::parse`
3. **Version Conversion** - Converts the module to the target version using `convertToVersion`
4. **Verification** - Validates the IR is serializable via `byre::verifySerializableIR`
5. **Bytecode Writing** - Writes MLIR bytecode with version metadata using `BytecodeWriterConfig`

Sources: [compiler/lib/CAPI/Translation.cpp:100-150](), [compiler/include/byteir-c/Translation.h:40-42]()

### Deserialization Process

**Function Signature:**
```c
MlirModule byteirDeserializeByre(MlirStringRef artifactStr,
                                MlirContext context);
```

**Parameters:**
- `artifactStr`: Bytecode content as string (typically read from .mlirbc file)
- `context`: MLIR context for creating the module

**Implementation:**
1. Parses the bytecode string using `mlir::parseSourceString`
2. Converts from serializable form using `byre::convertFromSerializableByre`
3. Returns the deserialized module

Sources: [compiler/lib/CAPI/Translation.cpp:152-167](), [compiler/include/byteir-c/Translation.h:44-45]()

## Module Merging APIs

The translation layer also provides utilities for merging two MLIR modules, useful for pipeline composition and multi-stage compilation.

### Merge Function

```mermaid
graph TB
    MODULE0["Module 0<br/>func.func with inputs/outputs"]
    MODULE1["Module 1<br/>func.func with inputs/outputs"]
    
    subgraph "Merge Logic"
        MAPPING["Mapping Array<br/>map outputs → inputs"]
        CHECK["Type Checking<br/>Verify compatible types"]
        RENAME["Rename Functions<br/>__byteir__merge_model_0<br/>__byteir__merge_model_1"]
        CREATE["Create Main Function<br/>Orchestrates calls"]
    end
    
    OUTPUT["Merged Module<br/>main() + private funcs"]
    
    MODULE0 --> MAPPING
    MODULE1 --> MAPPING
    MAPPING --> CHECK
    CHECK --> RENAME
    RENAME --> CREATE
    CREATE --> OUTPUT
```

**Function Signature:**
```c
MlirModule byteirMergeTwoModules(MlirModule module0,
                                MlirModule module1,
                                const void *mappingData,
                                size_t mappingLength);
```

**Parameters:**
- `module0`: First MLIR module (producer)
- `module1`: Second MLIR module (consumer)
- `mappingData`: Array of int64_t indices mapping outputs of module0 to inputs of module1
- `mappingLength`: Number of elements in mapping array (0 for automatic mapping)

**Mapping Semantics:**
- If `mappingLength == 0`: Automatically merges by name (if `byteir.entry_point` exists) or by order
- If provided: `mapping[i] = j` means output `i` of module0 connects to input `j` of module1
- Use `mapping[i] = -1` to keep output `i` as a final output

**Merge Process:**
1. Validates both modules have exactly one `func.func`
2. Checks type compatibility for mapped tensors
3. Creates new module with renamed functions
4. Creates main function that calls both and wires up tensors
5. Preserves or creates `byteir.entry_point` attributes

Sources: [compiler/lib/CAPI/Translation.cpp:169-182](), [compiler/lib/Utils/ModuleUtils.cpp:115-194]()

## Python Bindings

The Python module `byteir` exposes all C API functions through intuitive Python interfaces.

### Translation Functions

| Python Function | C API Function | Purpose |
|----------------|----------------|---------|
| `byteir.translate_to_ptx(module, prefix, arch)` | `byteirTranslateToPTX` | Generate PTX files |
| `byteir.translate_to_llvmbc(module, output)` | `byteirTranslateToLLVMBC` | Generate LLVM bitcode |
| `byteir.translate_to_llvmir(module, output)` | `byteirTranslateToLLVMIR` | Generate LLVM IR |
| `byteir.serialize_byre(module, version, output)` | `byteirSerializeByre` | Serialize Byre module |
| `byteir.deserialize_byre(bytecode, context)` | `byteirDeserializeByre` | Deserialize Byre module |
| `byteir.merge_two_modules(m0, m1, mapping)` | `byteirMergeTwoModules` | Merge two modules |

### Python Usage Examples

**PTX Translation:**
```python
from byteir import ir
import byteir

# Load GPU module
context = ir.Context()
with open("gpu_module.mlir", "r") as f:
    module = ir.Module.parse(f.read(), context)

# Translate to PTX for sm_80 architecture
byteir.translate_to_ptx(module, "output_prefix", "sm_80")
# Generates: output_prefix_kernel1.ptx, output_prefix_kernel2.ptx, ...
```

**LLVM Bitcode Translation:**
```python
# Load CPU module  
context = ir.Context()
with open("cpu_module.mlir", "r") as f:
    module = ir.Module.parse(f.read(), context)

# Generate LLVM bitcode
byteir.translate_to_llvmbc(module, "output.ll.bc")
```

**Byre Serialization:**
```python
# Serialize Byre module
context = ir.Context()
with open("byre_module.mlir", "r") as f:
    module = ir.Module.parse(f.read(), context)

byteir.serialize_byre(module, "1.0.0", "output.mlirbc")
```

**Byre Deserialization:**
```python
# Deserialize Byre module
context = ir.Context()
with open("input.mlirbc", "rb") as f:
    bytecode = f.read()

module = byteir.deserialize_byre(bytecode, context)
print(module.operation.get_asm())
```

**Module Merging by Mapping:**
```python
context = ir.Context()
context.allow_unregistered_dialects = True

# Load two modules
module0 = ir.Module.parse(open("model0.mlir").read(), context)
module1 = ir.Module.parse(open("model1.mlir").read(), context)

# Merge: output 0 → input 1, output 1 is final output
merged = byteir.merge_two_modules(module0, module1, [1, -1])
```

**Module Merging by Name:**
```python
# Automatic merging by byteir.entry_point names
module0 = ir.Module.parse(open("model0.mlir").read(), context)
module1 = ir.Module.parse(open("model1.mlir").read(), context)

# Empty mapping triggers name-based merging
merged = byteir.merge_two_modules(module0, module1)
```

Sources: [compiler/python/ByteIRModules.cpp:243-316](), [compiler/python/test/api/test_py_api.py:1-109]()

## Error Handling

All translation functions return boolean status or null pointers to indicate failure. The Python bindings raise `ValueError` exceptions on errors.

**Error Conditions:**

| Function | Failure Cases |
|----------|--------------|
| `translate_to_ptx` | Invalid GPU dialect, unsupported architecture, I/O errors |
| `translate_to_llvmbc` / `translate_to_llvmir` | Invalid LLVM dialect, translation failure, I/O errors |
| `serialize_byre` | Non-serializable IR, invalid version string, version conversion failure, I/O errors |
| `deserialize_byre` | Invalid bytecode format, deserialization failure |
| `merge_two_modules` | Type mismatches, invalid mapping, missing entry points |

**Python Error Handling:**
```python
try:
    byteir.translate_to_ptx(module, "output", "sm_70")
except ValueError as e:
    print(f"Translation failed: {e}")
```

Sources: [compiler/python/ByteIRModules.cpp:250-314]()

## Dialect Registration for Translation

Before using any translation API, the necessary MLIR dialects must be registered. The Python bindings provide a convenience function:

```python
from byteir import ir
import byteir

context = ir.Context()
byteir.register_translation_dialects(context)

# Now ready for translation operations
```

This registers:
- All standard MLIR dialects
- LLVM dialect and LLVM IR translation
- NVVM dialect and NVVM to LLVM IR translation  
- GPU dialect and GPU to LLVM IR translation

Sources: [compiler/lib/CAPI/Translation.cpp:46-54](), [compiler/python/ByteIRModules.cpp:238-241]()

## Integration with Compilation Pipeline

The translation APIs are typically invoked as the final stage of the ByteIR compilation pipeline after all MLIR passes have been applied:

```mermaid
graph LR
    COMPILE["byteir.compile<br/>(applies passes)"]
    LOWER["Lowered MLIR<br/>(target-specific)"]
    
    subgraph "Translation Stage"
        PTX["translate_to_ptx<br/>(CUDA target)"]
        LLVM["translate_to_llvmbc<br/>(CPU target)"]
        BYRE["serialize_byre<br/>(Runtime target)"]
    end
    
    EXEC["Runtime Execution<br/>BRT/Backend"]
    
    COMPILE --> LOWER
    LOWER --> PTX
    LOWER --> LLVM
    LOWER --> BYRE
    
    PTX --> EXEC
    LLVM --> EXEC
    BYRE --> EXEC
```

The translation step converts the optimized MLIR representation into formats that can be:
- Loaded by CUDA driver (PTX)
- JIT-compiled or AOT-compiled for CPU (LLVM IR/BC)
- Deserialized and executed by ByteIR Runtime (Byre bytecode)

Sources: [compiler/lib/CAPI/Translation.cpp:1-183]()

---

