<!-- source: DeepWiki mcp.deepwiki.com · repo NervanaSystems/ngraph · page 6 Build and Infrastructure · fetched 2026-11-17 -->

# Build and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/ngraph/CMakeLists.txt](src/ngraph/CMakeLists.txt)
- [src/ngraph/ngraph.hpp](src/ngraph/ngraph.hpp)
- [src/ngraph/ops.hpp](src/ngraph/ops.hpp)
- [src/ngraph/runtime/interpreter/int_executable.cpp](src/ngraph/runtime/interpreter/int_executable.cpp)
- [src/ngraph/runtime/interpreter/int_executable.hpp](src/ngraph/runtime/interpreter/int_executable.hpp)
- [src/ngraph/serializer.cpp](src/ngraph/serializer.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/op_is.cpp](test/op_is.cpp)

</details>



This document covers the build system, external dependency management, and infrastructure components that support the nGraph library compilation and distribution. It explains the CMake-based build system, resource generation mechanisms, and how different components are integrated during the build process.

For information about the core library architecture and runtime systems, see [Core Architecture](#2). For details about testing frameworks and development tools, see [Testing and Development Tools](#7).

## Build System Overview

The nGraph build system is organized as a hierarchical CMake structure with the root configuration managing global settings, external dependencies, and build options, while subsystem-specific CMake files handle component-specific compilation.

```mermaid
graph TD
    subgraph "Root Build Configuration"
        ROOT_CMAKE["CMakeLists.txt<br/>Root Configuration"]
        VERSION_IN["VERSION.in"]
        GIT_TAGS["cmake/git_tags.cmake"]
    end
    
    subgraph "Core Library Build"
        NGRAPH_CMAKE["src/ngraph/CMakeLists.txt<br/>Core Library"]
        VERSION_HPP["version.hpp<br/>Generated"]
        OP_VERSION_TBL["op_version_tbl.hpp<br/>Generated"]
    end
    
    subgraph "Resource Generation"
        RESOURCE_CMAKE["src/resource/CMakeLists.txt"]
        HEADER_RESOURCE["header_resource.hpp<br/>Embedded Headers"]
        GEN_OP_VERSION["gen_op_version.cmake"]
    end
    
    subgraph "External Dependencies"
        EXT_LLVM["cmake/external/llvm.cmake"]
        EXT_ONEDNN["cmake/external/onednn.cmake"]
        EXT_EIGEN["cmake/external/eigen.cmake"]
        EXT_TBB["cmake/external/onetbb.cmake"]
        EXT_ONNX["cmake/external/onnx.cmake"]
        EXT_JSON["cmake/external/json.cmake"]
    end
    
    subgraph "Backend Builds"
        CODEGEN_CMAKE["src/ngraph/codegen/CMakeLists.txt"]
        RUNTIME_CMAKE["src/ngraph/runtime/CMakeLists.txt"]
        FRONTEND_CMAKE["src/ngraph/frontend/CMakeLists.txt"]
    end
    
    subgraph "Test Infrastructure"
        TEST_CMAKE["test/CMakeLists.txt"]
        UTIL_CMAKE["test/util/CMakeLists.txt"]
    end
    
    ROOT_CMAKE --> NGRAPH_CMAKE
    ROOT_CMAKE --> RESOURCE_CMAKE
    ROOT_CMAKE --> EXT_LLVM
    ROOT_CMAKE --> EXT_ONEDNN
    ROOT_CMAKE --> EXT_EIGEN
    ROOT_CMAKE --> EXT_TBB
    ROOT_CMAKE --> EXT_ONNX
    ROOT_CMAKE --> EXT_JSON
    ROOT_CMAKE --> TEST_CMAKE
    
    NGRAPH_CMAKE --> CODEGEN_CMAKE
    NGRAPH_CMAKE --> RUNTIME_CMAKE
    NGRAPH_CMAKE --> FRONTEND_CMAKE
    
    VERSION_IN --> VERSION_HPP
    GIT_TAGS --> VERSION_HPP
    GEN_OP_VERSION --> OP_VERSION_TBL
    RESOURCE_CMAKE --> HEADER_RESOURCE
    
    TEST_CMAKE --> UTIL_CMAKE
```

The root `CMakeLists.txt` handles platform detection, compiler configuration, and build option management through a comprehensive option system that controls which components are built.

Sources: [CMakeLists.txt:1-700](), [src/ngraph/CMakeLists.txt:1-865](), [test/CMakeLists.txt:1-636]()

## Build Configuration and Options

The build system provides extensive configuration through CMake options that control component compilation, backend selection, and feature enablement.

| Option | Default | Purpose |
|--------|---------|---------|
| `NGRAPH_CPU_ENABLE` | TRUE | Enable CPU backend compilation |
| `NGRAPH_GPU_ENABLE` | FALSE | Enable GPU backend compilation |
| `NGRAPH_INTERPRETER_ENABLE` | TRUE | Enable interpreter backend |
| `NGRAPH_ONNX_IMPORT_ENABLE` | FALSE | Enable ONNX model import functionality |
| `NGRAPH_JSON_ENABLE` | TRUE | Enable JSON serialization features |
| `NGRAPH_PYTHON_BUILD_ENABLE` | FALSE | Enable Python bindings compilation |
| `NGRAPH_STATIC_LIB_ENABLE` | FALSE | Build as static library |
| `NGRAPH_UNIT_TEST_ENABLE` | TRUE | Enable unit test compilation |

The configuration system uses conditional compilation through `NORMALIZE_BOOL` macros and preprocessor definitions to ensure consistent option handling across the build system.

Sources: [CMakeLists.txt:128-164](), [CMakeLists.txt:205-251](), [CMakeLists.txt:253-291]()

## External Dependencies Management

The build system manages external dependencies through dedicated CMake modules that handle downloading, building, and integration of third-party libraries.

```mermaid
graph LR
    subgraph "Core Dependencies"
        EIGEN["Eigen<br/>Linear Algebra"]
        JSON["nlohmann/json<br/>JSON Processing"]
    end
    
    subgraph "Backend Dependencies"
        ONEDNN["OneDNN/MKLDNN<br/>Optimized Kernels"]
        TBB["Intel TBB<br/>Threading"]
        LLVM["LLVM/Clang<br/>JIT Compilation"]
    end
    
    subgraph "Import Dependencies"
        ONNX["ONNX<br/>Model Format"]
        PROTOBUF["Protocol Buffers<br/>Serialization"]
    end
    
    subgraph "Python Dependencies"
        PYBIND11["pybind11<br/>Python Bindings"]
    end
    
    subgraph "Test Dependencies"
        GTEST["Google Test<br/>Unit Testing"]
    end
    
    subgraph "Build Integration"
        EXTERNAL_PROJECTS["ExternalProject_Add"]
        FIND_PACKAGE["find_package"]
        TARGET_LINK["target_link_libraries"]
    end
    
    EIGEN --> EXTERNAL_PROJECTS
    JSON --> EXTERNAL_PROJECTS
    ONEDNN --> EXTERNAL_PROJECTS
    TBB --> EXTERNAL_PROJECTS
    LLVM --> EXTERNAL_PROJECTS
    ONNX --> EXTERNAL_PROJECTS
    PROTOBUF --> FIND_PACKAGE
    PYBIND11 --> EXTERNAL_PROJECTS
    GTEST --> EXTERNAL_PROJECTS
    
    EXTERNAL_PROJECTS --> TARGET_LINK
    FIND_PACKAGE --> TARGET_LINK
```

Each external dependency is managed through dedicated CMake files in the `cmake/external/` directory that handle version selection, build configuration, and integration with the main build system.

Sources: [CMakeLists.txt:438-485](), [cmake/external/eigen.cmake](), [cmake/external/onednn.cmake](), [cmake/external/llvm.cmake]()

## Resource Generation System

The build system includes a resource generation mechanism that embeds headers and creates operation dispatch tables during compilation.

### Operation Version Table Generation

The `op_version_tbl.hpp` file is generated from opset table definitions to create operation type dispatch mechanisms:

```mermaid
graph TD
    subgraph "Source Files"
        OPSET0_TBL["opset/opset0_tbl.hpp"]
        OPSET1_TBL["opset/opset1_tbl.hpp"]
        OPSET3_TBL["opset/opset3_tbl.hpp"]
        ORPHANS_TBL["opset/opset_orphans_tbl.hpp"]
    end
    
    subgraph "Generation Process"
        GEN_SCRIPT["cmake/Modules/gen_op_version.cmake"]
        CUSTOM_CMD["add_custom_command"]
        CUSTOM_TARGET["gen_op_version_table"]
    end
    
    subgraph "Generated Output"
        OP_VERSION_TBL_HPP["op_version_tbl.hpp<br/>Operation Dispatch Table"]
    end
    
    subgraph "Usage"
        SERIALIZER["serializer.cpp<br/>OP_TYPEID enum"]
        INTERPRETER["int_executable.hpp<br/>OP_TYPEID enum"]
        FACTORY["factory.cpp<br/>Node creation"]
    end
    
    OPSET0_TBL --> GEN_SCRIPT
    OPSET1_TBL --> GEN_SCRIPT
    OPSET3_TBL --> GEN_SCRIPT
    ORPHANS_TBL --> GEN_SCRIPT
    
    GEN_SCRIPT --> CUSTOM_CMD
    CUSTOM_CMD --> CUSTOM_TARGET
    CUSTOM_TARGET --> OP_VERSION_TBL_HPP
    
    OP_VERSION_TBL_HPP --> SERIALIZER
    OP_VERSION_TBL_HPP --> INTERPRETER
    OP_VERSION_TBL_HPP --> FACTORY
```

The generation process creates enumeration values for each operation version, enabling type-safe operation dispatch in serialization and execution systems.

Sources: [src/ngraph/CMakeLists.txt:700-721](), [src/ngraph/serializer.cpp:67-103](), [src/ngraph/runtime/interpreter/int_executable.hpp:146-152]()

### Header Resource Embedding

The resource system embeds header files as binary data for runtime access through the `header_resource.hpp` generation mechanism:

Sources: [src/resource/CMakeLists.txt](), [src/ngraph/CMakeLists.txt:700-730]()

## Version Management

The build system generates version information from Git tags and version templates:

```mermaid
graph LR
    subgraph "Version Sources"
        GIT_REPO["Git Repository<br/>Tags & Commits"]
        VERSION_IN["VERSION.in<br/>Template"]
    end
    
    subgraph "Version Processing"
        GIT_TAGS_CMAKE["cmake/git_tags.cmake<br/>NGRAPH_GET_VERSION_LABEL"]
        VAR_FUNCTIONS["cmake/var_functions.cmake"]
    end
    
    subgraph "Generated Files"
        VERSION_FILE["VERSION<br/>Build Version"]
        VERSION_HPP["version.hpp<br/>C++ Constants"]
    end
    
    subgraph "Version Variables"
        NGRAPH_VERSION["NGRAPH_VERSION"]
        NGRAPH_VERSION_MAJOR["NGRAPH_VERSION_MAJOR"]
        NGRAPH_VERSION_MINOR["NGRAPH_VERSION_MINOR"]
        NGRAPH_VERSION_PATCH["NGRAPH_VERSION_PATCH"]
    end
    
    GIT_REPO --> GIT_TAGS_CMAKE
    VERSION_IN --> VAR_FUNCTIONS
    GIT_TAGS_CMAKE --> VAR_FUNCTIONS
    
    VAR_FUNCTIONS --> VERSION_FILE
    VAR_FUNCTIONS --> VERSION_HPP
    VAR_FUNCTIONS --> NGRAPH_VERSION
    VAR_FUNCTIONS --> NGRAPH_VERSION_MAJOR
    VAR_FUNCTIONS --> NGRAPH_VERSION_MINOR
    VAR_FUNCTIONS --> NGRAPH_VERSION_PATCH
```

The version management system extracts version information from Git tags using semantic versioning patterns and generates both CMake variables and C++ header definitions.

Sources: [CMakeLists.txt:32-51](), [src/ngraph/CMakeLists.txt:729](), [src/ngraph/ngraph.hpp:35-46]()

## Multi-Backend Build Configuration

The build system supports multiple computation backends through conditional compilation and backend-specific build configurations:

### Backend Selection Logic

```mermaid
graph TD
    subgraph "Backend Options"
        CPU_ENABLE["NGRAPH_CPU_ENABLE"]
        GPU_ENABLE["NGRAPH_GPU_ENABLE"]
        INTERPRETER_ENABLE["NGRAPH_INTERPRETER_ENABLE"]
        MLIR_ENABLE["NGRAPH_MLIR_ENABLE"]
    end
    
    subgraph "Dependency Resolution"
        LLVM_ENABLE["NGRAPH_LLVM_ENABLE"]
        TBB_ENABLE["NGRAPH_TBB_ENABLE"]
        CODEGEN_ENABLE["NGRAPH_CODEGEN_ENABLE"]
    end
    
    subgraph "Backend Libraries"
        CPU_BACKEND["cpu_backend"]
        GPU_BACKEND["gpu_backend"]
        INTERPRETER_BACKEND["interpreter_backend"]
        MLIR_BACKEND["mlir_backend"]
    end
    
    subgraph "External Libraries"
        ONEDNN_LIB["DNNL::dnnl"]
        TBB_LIB["TBB::tbb"]
        LLVM_LIBS["LLVM Libraries"]
    end
    
    CPU_ENABLE --> CODEGEN_ENABLE
    CPU_ENABLE --> TBB_ENABLE
    MLIR_ENABLE --> LLVM_ENABLE
    CODEGEN_ENABLE --> LLVM_ENABLE
    
    CPU_ENABLE --> CPU_BACKEND
    GPU_ENABLE --> GPU_BACKEND
    INTERPRETER_ENABLE --> INTERPRETER_BACKEND
    MLIR_ENABLE --> MLIR_BACKEND
    
    CPU_BACKEND --> ONEDNN_LIB
    CPU_BACKEND --> TBB_LIB
    MLIR_BACKEND --> LLVM_LIBS
    CPU_BACKEND --> LLVM_LIBS
```

Backend selection drives dependency resolution and library linking through conditional CMake logic that ensures only required external dependencies are built and linked.

Sources: [CMakeLists.txt:166-184](), [test/CMakeLists.txt:261-299](), [test/CMakeLists.txt:571-615]()

## Library Target Configuration

The core nGraph library is built as either a static or shared library with specific visibility and linking configurations:

### Core Library Build

The `ngraph` target is configured in [src/ngraph/CMakeLists.txt:731-790]() with:
- Source file collection from operation implementations
- Visibility settings for symbol export control
- Preprocessor definitions for feature control
- Platform-specific linking flags

### Platform-Specific Configuration

The build system handles platform differences through conditional compilation:

| Platform | Specific Handling |
|----------|-------------------|
| Linux | Symbol export control with `--exclude-libs,ALL`, RPATH configuration |
| Windows | Multi-configuration build directories, DLL export handling |
| macOS | RPATH configuration for `@loader_path`, SDK detection |

Sources: [src/ngraph/CMakeLists.txt:731-830](), [CMakeLists.txt:53-104](), [CMakeLists.txt:823-830]()

## Installation and Packaging

The build system includes comprehensive installation and packaging logic for distributing nGraph components:

```mermaid
graph LR
    subgraph "Installation Targets"
        NGRAPH_LIB["libngraph Library"]
        HEADERS["Public Headers"]
        CMAKE_CONFIG["CMake Config Files"]
    end
    
    subgraph "Installation Paths"
        NGRAPH_INSTALL_LIB["NGRAPH_INSTALL_LIB"]
        NGRAPH_INSTALL_INCLUDE["NGRAPH_INSTALL_INCLUDE"]
        NGRAPH_INSTALL_DOC["NGRAPH_INSTALL_DOC"]
    end
    
    subgraph "Export System"
        NGRAPH_TARGETS["ngraphTargets.cmake"]
        NGRAPH_CONFIG["ngraphConfig.cmake"]
    end
    
    subgraph "Packaging"
        CPACK_DEB["Debian Package"]
        CPACK_CONFIG["CPack Configuration"]
    end
    
    NGRAPH_LIB --> NGRAPH_INSTALL_LIB
    HEADERS --> NGRAPH_INSTALL_INCLUDE
    CMAKE_CONFIG --> NGRAPH_INSTALL_LIB
    
    NGRAPH_TARGETS --> NGRAPH_CONFIG
    NGRAPH_CONFIG --> CPACK_CONFIG
    CPACK_CONFIG --> CPACK_DEB
```

The installation system supports both embedded usage and standalone distribution through configurable installation prefixes and export target generation.

Sources: [src/ngraph/CMakeLists.txt:836-864](), [CMakeLists.txt:685-700](), [CMakeLists.txt:342-373]()

---

