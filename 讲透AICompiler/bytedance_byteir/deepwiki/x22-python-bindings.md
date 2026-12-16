<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Python Bindings · fetched 2026-11-17 -->

# Python Bindings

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
- [runtime/cmake/brt_ir.cmake](runtime/cmake/brt_ir.cmake)

</details>



This document describes the structure and implementation of ByteIR's Python bindings, including the CAPI (C API) aggregation layer, dialect registration mechanisms, and the CMake-based build system that produces the `byteir` Python package. For information about using the high-level Python API (`byteir.compile`), see [Python API and Tools](#4.5). For runtime execution bindings, see [BRT Execution Engine](#5.1).

## Architecture Overview

ByteIR's Python bindings follow MLIR's standard Python binding architecture, consisting of three layers: C++ dialect implementations, a CAPI layer providing C-compatible interfaces, and Python modules that wrap these APIs. The bindings enable Python code to construct, transform, and inspect MLIR modules using ByteIR's custom dialects.

```mermaid
graph TB
    subgraph "C++ Layer"
        CPP_DIALECTS["C++ Dialect Implementations<br/>CatDialect<br/>AceDialect<br/>CclDialect<br/>ByreDialect<br/>ByreSerialDialect"]
        CPP_PASSES["Pass Implementations<br/>Transform Ops<br/>Interface Extensions"]
    end
    
    subgraph "CAPI Layer"
        CAPI_DIALECTS["byteir-c/Dialects.h<br/>MLIR_DECLARE_CAPI_DIALECT_REGISTRATION"]
        CAPI_IMPL["ByteIRCAPI.so<br/>Dialects.cpp<br/>byteirRegisterDialectExtensions()"]
        CAPI_AGG["ByteIRCAPIAggregation.so<br/>Aggregates all CAPIs"]
    end
    
    subgraph "Python Extensions"
        PY_EXT["_byteir.*.so<br/>ByteIRModules.cpp<br/>MODULE_NAME: _byteir"]
        PY_DIALECTS["_byteirDialects.*.so<br/>Generated dialect bindings"]
    end
    
    subgraph "Python Package"
        SITE_INIT["_mlir_libs/_site_initialize_0.py<br/>context_init_hook()"]
        PY_API["Python API<br/>compile.py<br/>utils.py<br/>dialects/"]
    end
    
    CPP_DIALECTS --> CAPI_DIALECTS
    CPP_PASSES --> CAPI_DIALECTS
    CAPI_DIALECTS --> CAPI_IMPL
    CAPI_IMPL --> CAPI_AGG
    CAPI_AGG --> PY_EXT
    CAPI_AGG --> PY_DIALECTS
    PY_EXT --> SITE_INIT
    PY_DIALECTS --> SITE_INIT
    SITE_INIT --> PY_API
```

Sources: [compiler/python/CMakeLists.txt:1-122](), [compiler/include/byteir-c/Dialects.h:1-40](), [compiler/lib/CAPI/Dialects.cpp:1-54]()

## CAPI Layer

The CAPI (C API) layer provides C-compatible interfaces for dialect registration and extension management. This layer bridges C++ implementations with Python bindings.

### Dialect Registration

The CAPI defines registration macros for each ByteIR dialect:

```mermaid
graph LR
    subgraph "C API Declarations"
        HEADER["byteir-c/Dialects.h"]
        CAT_DECL["MLIR_DECLARE_CAPI_DIALECT_REGISTRATION(Cat, cat)"]
        ACE_DECL["MLIR_DECLARE_CAPI_DIALECT_REGISTRATION(Ace, ace)"]
        CCL_DECL["MLIR_DECLARE_CAPI_DIALECT_REGISTRATION(Ccl, ccl)"]
        BYRE_DECL["MLIR_DECLARE_CAPI_DIALECT_REGISTRATION(Byre, byre)"]
        SERIAL_DECL["MLIR_DECLARE_CAPI_DIALECT_REGISTRATION(ByreSerial, byre_serial)"]
    end
    
    subgraph "C API Implementation"
        IMPL["lib/CAPI/Dialects.cpp"]
        CAT_REG["MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Cat, cat, CatDialect)"]
        ACE_REG["MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Ace, ace, AceDialect)"]
        CCL_REG["MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Ccl, ccl, CclDialect)"]
        BYRE_REG["MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(Byre, byre, ByreDialect)"]
        SERIAL_REG["MLIR_DEFINE_CAPI_DIALECT_REGISTRATION(ByreSerial, byre_serial, ByreSerialDialect)"]
    end
    
    HEADER --> CAT_DECL
    HEADER --> ACE_DECL
    HEADER --> CCL_DECL
    HEADER --> BYRE_DECL
    HEADER --> SERIAL_DECL
    
    IMPL --> CAT_REG
    IMPL --> ACE_REG
    IMPL --> CCL_REG
    IMPL --> BYRE_REG
    IMPL --> SERIAL_REG
```

Sources: [compiler/include/byteir-c/Dialects.h:27-31](), [compiler/lib/CAPI/Dialects.cpp:36-41]()

| Dialect | C API Name | C++ Dialect Class |
|---------|------------|-------------------|
| Cat | `cat` | `mlir::cat::CatDialect` |
| Ace | `ace` | `mlir::ace::AceDialect` |
| Ccl | `ccl` | `mlir::ccl::CclDialect` |
| Byre | `byre` | `mlir::byre::ByreDialect` |
| ByreSerial | `byre_serial` | `mlir::byre::serialization::ByreSerialDialect` |

### Extension Registration

The `byteirRegisterDialectExtensions` function registers op interface extensions and transform dialect extensions:

```mermaid
graph TB
    FUNC["byteirRegisterDialectExtensions(MlirContext)"]
    REGISTRY["DialectRegistry registry"]
    
    OP_IFACE["registerOpInterfaceExtensions(registry)"]
    PDL_HOOKS["registerPDLPatternHooksInterface(registry)"]
    
    CCL_EXT["ccl::registerTransformDialectExtension(registry)"]
    LINALG_EXT["linalg_ext::registerTransformDialectExtension(registry)"]
    TRANSFORM_EXT["transform_ext::registerTransformDialectExtension(registry)"]
    TENSOR_EXT["tensor_ext::registerTilingInterfaceExternalModels(registry)"]
    GPU_EXT["gpu_ext::registerTransformDialectExtension(registry)"]
    
    APPEND["context->appendDialectRegistry(registry)"]
    
    FUNC --> REGISTRY
    REGISTRY --> OP_IFACE
    REGISTRY --> PDL_HOOKS
    REGISTRY --> CCL_EXT
    REGISTRY --> LINALG_EXT
    REGISTRY --> TRANSFORM_EXT
    REGISTRY --> TENSOR_EXT
    REGISTRY --> GPU_EXT
    REGISTRY --> APPEND
```

Sources: [compiler/lib/CAPI/Dialects.cpp:43-53]()

## Build System Configuration

The CMake build system defines Python sources, extensions, and packaging using MLIR's Python binding infrastructure.

### Python Source Declaration

The build system declares Python sources in a hierarchical structure:

```mermaid
graph TB
    ROOT["ByteIRPythonSources"]
    
    COMMON["ByteIRPythonSources.Common<br/>__init__.py<br/>_backend_registry.py<br/>utils.py<br/>compile.py<br/>pattern_matches.py<br/>tools/compiler.py<br/>tools/cat_executor.py<br/>_mlir_libs/_site_initialize_0.py"]
    
    DIALECTS_ROOT["ByteIRPythonSources.Dialects"]
    CAT_DIALECT["Cat Dialect Bindings<br/>dialects/CatOps.td<br/>dialects/cat/*.py"]
    
    ROOT --> COMMON
    ROOT --> DIALECTS_ROOT
    DIALECTS_ROOT --> CAT_DIALECT
```

Sources: [compiler/python/CMakeLists.txt:14-44]()

The Python sources are declared using `declare_mlir_python_sources`:

| Source Group | Root Directory | Key Files |
|--------------|----------------|-----------|
| `ByteIRPythonSources.Common` | `byteir/` | `__init__.py`, `compile.py`, `utils.py`, `_mlir_libs/_site_initialize_0.py` |
| `ByteIRPythonSources.Dialects` | N/A | Parent group for dialect bindings |
| Cat Dialect | `byteir/dialects/` | `CatOps.td`, `cat/*.py` |

### Python Extension Building

Python extensions are built using `declare_mlir_python_extension`:

```mermaid
graph TB
    EXT_DECL["declare_mlir_python_extension<br/>ByteIRPythonExtensions.Main"]
    
    MODULE["MODULE_NAME: _byteir"]
    SOURCES["SOURCES: ByteIRModules.cpp"]
    CAPI["EMBED_CAPI_LINK_LIBS: ByteIRCAPI"]
    PRIVATE["PRIVATE_LINK_LIBS: LLVMSupport"]
    
    OUTPUT["_byteir.*.so<br/>Python extension module"]
    
    EXT_DECL --> MODULE
    EXT_DECL --> SOURCES
    EXT_DECL --> CAPI
    EXT_DECL --> PRIVATE
    EXT_DECL --> OUTPUT
```

Sources: [compiler/python/CMakeLists.txt:50-59]()

### CAPI Aggregation Library

The build system creates a single aggregation library that links all required MLIR and ByteIR CAPIs:

```mermaid
graph TB
    AGG["add_mlir_python_common_capi_library<br/>ByteIRCAPIAggregation"]
    
    subgraph "Declared Sources"
        MLIR_SRCS["MLIRPythonSources<br/>MLIRPythonExtension.RegisterEverything"]
        MHLO_SRCS["MLIRHLOPythonSources<br/>MLIRHLOPythonExtensions"]
        STABLEHLO_SRCS["StablehloPythonSources<br/>StablehloPythonExtensions"]
        BYTEIR_SRCS["ByteIRPythonSources<br/>ByteIRPythonExtensions"]
    end
    
    INSTALL["INSTALL_DESTINATION:<br/>python_packages/byteir/byteir/_mlir_libs"]
    OUTPUT["OUTPUT_DIRECTORY:<br/>build/python_packages/byteir/byteir/_mlir_libs"]
    
    SOVERSION["SOVERSION: ${LLVM_VERSION}"]
    
    RESULT["ByteIRCAPIAggregation.so"]
    
    AGG --> MLIR_SRCS
    AGG --> MHLO_SRCS
    AGG --> STABLEHLO_SRCS
    AGG --> BYTEIR_SRCS
    AGG --> INSTALL
    AGG --> OUTPUT
    AGG --> SOVERSION
    AGG --> RESULT
```

Sources: [compiler/python/CMakeLists.txt:65-89]()

The aggregation library links additional dependencies:

- `MhloQuantToIntConversion` (line 81)
- Uses `LINKER:--exclude-libs,ALL` on Linux to hide symbols (line 84)

### Python Module Generation

The final Python modules are generated using `add_mlir_python_modules`:

```mermaid
graph TB
    MODULE_GEN["add_mlir_python_modules<br/>ByteIRPythonModules"]
    
    ROOT_PREFIX["ROOT_PREFIX:<br/>build/python_packages/byteir/byteir"]
    INSTALL_PREFIX["INSTALL_PREFIX:<br/>python_packages/byteir/byteir"]
    
    SOURCES["Same declared sources as CAPI aggregation"]
    
    CAPI_LINK["COMMON_CAPI_LINK_LIBS:<br/>ByteIRCAPIAggregation"]
    
    OUTPUT_STRUCTURE["Output Structure<br/>byteir/<br/>├── _mlir_libs/<br/>│   ├── ByteIRCAPIAggregation.so<br/>│   └── _site_initialize_0.py<br/>├── dialects/<br/>│   └── cat/<br/>├── __init__.py<br/>├── compile.py<br/>├── utils.py<br/>└── tools/"]
    
    MODULE_GEN --> ROOT_PREFIX
    MODULE_GEN --> INSTALL_PREFIX
    MODULE_GEN --> SOURCES
    MODULE_GEN --> CAPI_LINK
    MODULE_GEN --> OUTPUT_STRUCTURE
```

Sources: [compiler/python/CMakeLists.txt:95-109]()

### Wheel Packaging

The build system defines a custom target for packaging:

```mermaid
graph LR
    TARGET["add_custom_target<br/>byteir-python-pack"]
    SETUP["python3 setup.py bdist_wheel"]
    DEPENDS["DEPENDS ByteIRPythonModules"]
    WHEEL["byteir-X.Y.Z.whl"]
    
    TARGET --> SETUP
    TARGET --> DEPENDS
    SETUP --> WHEEL
```

Sources: [compiler/python/CMakeLists.txt:117-121]()

## Python Package Structure

The generated Python package has the following structure:

| Directory/File | Purpose |
|----------------|---------|
| `byteir/__init__.py` | Package initialization |
| `byteir/compile.py` | High-level compilation API |
| `byteir/utils.py` | Utility functions |
| `byteir/pattern_matches.py` | Pattern matching utilities |
| `byteir/_backend_registry.py` | Backend registration system |
| `byteir/_mlir_libs/` | Native extension libraries |
| `byteir/_mlir_libs/_site_initialize_0.py` | Context initialization hook |
| `byteir/dialects/` | Python dialect bindings |
| `byteir/dialects/cat/` | Cat dialect Python API |
| `byteir/tools/` | Tool implementations |
| `byteir/tools/compiler.py` | Compiler utilities |
| `byteir/tools/cat_executor.py` | Cat dialect executor |

Sources: [compiler/python/CMakeLists.txt:17-28]()

## Initialization and Registration

When a Python program imports the `byteir` package, the initialization system automatically registers all dialects and extensions.

### Context Initialization Hook

The `_site_initialize_0.py` file defines a `context_init_hook` function that is automatically invoked by MLIR's Python infrastructure:

```mermaid
graph TB
    IMPORT["import byteir"]
    MLIR_CTX["MLIR Context Created"]
    
    HOOK["context_init_hook(context)"]
    
    REG_STABLEHLO["register_stablehlo_dialect(context)"]
    REG_MHLO["register_mhlo_dialect(context)"]
    REG_CAT["register_cat_dialect(context)"]
    REG_ACE["register_ace_dialect(context)"]
    REG_CCL["register_ccl_dialect(context)"]
    REG_BYRE["register_byre_dialect(context)"]
    REG_SERIAL["register_byre_serial_dialect(context)"]
    
    REG_EXT["register_dialect_extensions(context)"]
    REG_TRANS["register_translation_dialects(context)"]
    
    ALLOW_UNREG["context.allow_unregistered_dialects = True"]
    
    IMPORT --> MLIR_CTX
    MLIR_CTX --> HOOK
    
    HOOK --> REG_STABLEHLO
    HOOK --> REG_MHLO
    HOOK --> REG_CAT
    HOOK --> REG_ACE
    HOOK --> REG_CCL
    HOOK --> REG_BYRE
    HOOK --> REG_SERIAL
    HOOK --> REG_EXT
    HOOK --> REG_TRANS
    HOOK --> ALLOW_UNREG
```

Sources: [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-17]()

The initialization sequence:

1. **Upstream Dialects**: Registers StableHLO and MHLO dialects from external dependencies
2. **ByteIR Dialects**: Registers Cat, Ace, Ccl, Byre, and ByreSerial dialects
3. **Extensions**: Calls `register_dialect_extensions` to register op interface extensions and transform dialect extensions
4. **Translation**: Calls `register_translation_dialects` to enable translation APIs
5. **Unregistered Dialects**: Sets `allow_unregistered_dialects = True` to permit working with dialects not explicitly registered

### Extension Registration Mechanism

The op interface extension system allows ByteIR to override or extend interfaces on operations from other dialects:

```mermaid
graph TB
    REGISTRY["ExtensionRegistry::inst()"]
    
    INSERT["insert(extensionFn, dialectName)"]
    CTOR_PARAMS["ctorParams: SmallVector<Extension::CtorParam>"]
    
    APPLY["apply(DialectRegistry)"]
    
    EXTENSION["Extension: DialectExtensionBase<br/>apply(MLIRContext, dialects)"]
    
    CHECK_ENABLED["if (enableOpInterfaceExtensions)"]
    EXEC_IMPL["impl(context)"]
    
    REGISTRY --> INSERT
    INSERT --> CTOR_PARAMS
    REGISTRY --> APPLY
    APPLY --> EXTENSION
    EXTENSION --> CHECK_ENABLED
    CHECK_ENABLED --> EXEC_IMPL
```

Sources: [compiler/lib/Utils/OpInterfaceUtils.cpp:28-90](), [compiler/include/byteir/Utils/OpInterfaceUtils.h:1-108]()

The extension mechanism supports:

- **Deferred Registration**: Extensions are stored and applied when dialects are loaded
- **Toggle Control**: The `--enable-op-interface-extensions` flag controls whether extensions are applied (default: true)
- **External Models**: Attaches interfaces to operations that don't natively implement them
- **Method Override**: Replaces specific interface method implementations

## Setup and Distribution

The `setup.py` file defines a custom build process that integrates with CMake:

### Custom Build Class

```mermaid
graph TB
    SETUP_PY["setup.py"]
    
    CUSTOM_BUILD["class CustomBuild(build_ext)"]
    BUILD_EXT["build_extension(ext)"]
    
    IS_BYTEIR["isinstance(ext, ByteIRExtension)?"]
    BUILD_BYTEIR["build_byteir()"]
    
    COPY_FROM["Source:<br/>build/python_packages/byteir/byteir/"]
    COPY_TO["Target:<br/>build/lib/byteir/"]
    
    IGNORE_PATTERN["Ignore:<br/>*ByteIRCAPIAggregation.so"]
    
    SETUP_PY --> CUSTOM_BUILD
    CUSTOM_BUILD --> BUILD_EXT
    BUILD_EXT --> IS_BYTEIR
    IS_BYTEIR -->|Yes| BUILD_BYTEIR
    BUILD_BYTEIR --> COPY_FROM
    BUILD_BYTEIR --> COPY_TO
    BUILD_BYTEIR --> IGNORE_PATTERN
```

Sources: [compiler/python/setup.py:40-63]()

The setup process:

1. **Version Generation**: Calls `get_byteir_version_and_generate_versoin_file` to create `version.py`
2. **CMake Build**: Assumes ByteIR has been built via CMake
3. **File Copy**: Copies compiled artifacts from `build/python_packages/byteir/byteir/` to the setuptools build directory
4. **Symbol Exclusion**: Ignores `*ByteIRCAPIAggregation.so` files during copy
5. **Wheel Creation**: Packages everything into a distributable wheel file

| Setup Metadata | Value |
|----------------|-------|
| Package Name | `byteir` |
| Maintainer | ByteIR Team |
| Email | byteir@bytedance.com |
| Platforms | linux_x86_64 |
| Python Version | 3.6+ |

Sources: [compiler/python/setup.py:17-34]()

## Integration with byteir-opt

The `byteir-opt` tool serves as a reference for how dialects and extensions are registered in C++:

```mermaid
graph TB
    MAIN["main(int argc, char **argv)"]
    
    subgraph "Upstream Registration"
        REG_PASSES["mlir::registerAllPasses()"]
        REG_MHLO["mlir::mhlo::registerAllMhloPasses()"]
        REG_DIALECTS["registerAllDialects(registry)"]
        REG_EXTENSIONS["registerAllExtensions(registry)"]
    end
    
    subgraph "ByteIR Registration"
        REG_BYTEIR_PASSES["registerByteIR*Passes()"]
        REG_PIPELINES["registerAllByteIR*Pipelines()"]
        
        INSERT_DIALECTS["registry.insert<<br/>AceDialect,<br/>ByreDialect,<br/>ByreSerialDialect,<br/>CclDialect,<br/>CatDialect,<br/>MhloDialect,<br/>...>()"]
        
        REG_OP_IFACE["registerOpInterfaceExtensions(registry)"]
        REG_TRANSFORM["ccl::registerTransformDialectExtension(registry)"]
    end
    
    MLIR_OPT["mlir::MlirOptMain(argc, argv, registry)"]
    
    MAIN --> REG_PASSES
    MAIN --> REG_MHLO
    MAIN --> REG_DIALECTS
    MAIN --> REG_EXTENSIONS
    MAIN --> REG_BYTEIR_PASSES
    MAIN --> REG_PIPELINES
    MAIN --> INSERT_DIALECTS
    MAIN --> REG_OP_IFACE
    MAIN --> REG_TRANSFORM
    MAIN --> MLIR_OPT
```

Sources: [compiler/tools/byteir-opt/byteir-opt.cpp:109-164]()

The same registration pattern used in `byteir-opt` is mirrored in the Python bindings through the CAPI layer, ensuring consistency between the command-line tool and Python API.

---

