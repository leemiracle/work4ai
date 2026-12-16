<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tflite-support · page 7 Build System and Tools · fetched 2026-11-17 -->

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [WORKSPACE](WORKSPACE)
- [tensorflow_lite_support/codegen/BUILD](tensorflow_lite_support/codegen/BUILD)
- [tensorflow_lite_support/codegen/python/BUILD](tensorflow_lite_support/codegen/python/BUILD)
- [tensorflow_lite_support/custom_ops/kernel/BUILD](tensorflow_lite_support/custom_ops/kernel/BUILD)
- [tensorflow_lite_support/custom_ops/kernel/ragged/py/BUILD](tensorflow_lite_support/custom_ops/kernel/ragged/py/BUILD)
- [tensorflow_lite_support/custom_ops/python/BUILD](tensorflow_lite_support/custom_ops/python/BUILD)
- [tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc](tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc)
- [tensorflow_lite_support/metadata/python/BUILD](tensorflow_lite_support/metadata/python/BUILD)
- [tensorflow_lite_support/metadata/python/metadata_writers/BUILD](tensorflow_lite_support/metadata/python/metadata_writers/BUILD)
- [tensorflow_lite_support/metadata/python/tests/BUILD](tensorflow_lite_support/metadata/python/tests/BUILD)
- [tensorflow_lite_support/metadata/python/tests/metadata_writers/BUILD](tensorflow_lite_support/metadata/python/tests/metadata_writers/BUILD)
- [tensorflow_lite_support/opensource/opensource_only.files](tensorflow_lite_support/opensource/opensource_only.files)
- [tensorflow_lite_support/python/test/BUILD](tensorflow_lite_support/python/test/BUILD)
- [tensorflow_lite_support/tools/BUILD](tensorflow_lite_support/tools/BUILD)
- [tensorflow_lite_support/tools/ci_build/update_version.py](tensorflow_lite_support/tools/ci_build/update_version.py)
- [tensorflow_lite_support/tools/docs/BUILD](tensorflow_lite_support/tools/docs/BUILD)
- [tensorflow_lite_support/tools/docs/build_py_api_docs.py](tensorflow_lite_support/tools/docs/build_py_api_docs.py)
- [tensorflow_lite_support/tools/pip_package/setup.py](tensorflow_lite_support/tools/pip_package/setup.py)
- [third_party/flatbuffers/BUILD.bazel](third_party/flatbuffers/BUILD.bazel)
- [third_party/flatbuffers/build_defs.bzl](third_party/flatbuffers/build_defs.bzl)
- [third_party/flatbuffers/workspace.bzl](third_party/flatbuffers/workspace.bzl)
- [third_party/tensorflow_lite_ios_build.patch](third_party/tensorflow_lite_ios_build.patch)

</details>



This document provides an overview of the build system, metadata schema tools, and code generation utilities used in the TensorFlow Lite Support repository. These components provide the foundation for building cross-platform ML components, managing model metadata, and generating platform-specific wrapper code.

## Overview

The TensorFlow Lite Support repository uses Bazel as its primary build system, with specialized tools for generating metadata-enabled TFLite models and platform-specific code wrappers. This document covers:

- Bazel build configuration and workspace management
- Cross-platform build support
- Python package build pipeline
- Metadata schema tools
- Code generation utilities

For information about the metadata schema itself, see [Metadata System](#7.2).

```mermaid
graph TD
    subgraph "Build System Components"
        Bazel["Bazel Build System"]
        WorkspaceFiles["WORKSPACE Files"]
        BazelRC[".bazelrc Configuration"]
        BuildTargets["BUILD Target Files"]
    end
    
    subgraph "Package Generation"
        PipPackage["Python Pip Package"]
        JavaPackage["Java/Android Package"]
        iOSPackage["iOS Package"]
    end
    
    subgraph "Supporting Tools"
        FlatBuffers["FlatBuffers Rules"]
        MetadataTools["Metadata Tools"]
        CodegenTools["Codegen Tools"]
    end
    
    Bazel --> WorkspaceFiles
    Bazel --> BazelRC
    Bazel --> BuildTargets
    
    BuildTargets --> PipPackage
    BuildTargets --> JavaPackage
    BuildTargets --> iOSPackage
    
    FlatBuffers --> BuildTargets
    MetadataTools --> BuildTargets
    CodegenTools --> BuildTargets
```

Sources: [WORKSPACE:1-36](), [.bazelrc:1-162]()

## Bazel Build System

The TensorFlow Lite Support repository uses Bazel as its primary build tool. Bazel provides a unified build system that works across multiple platforms and languages, which is essential for a cross-platform library.

### Workspace Structure

The workspace organization uses a split approach to manage dependencies:

```mermaid
graph LR
    subgraph "Workspace Organization"
        MainWorkspace["WORKSPACE"]
        Workspace0["workspace0.bzl"]
        Workspace1["workspace1.bzl"]
        Workspace2["workspace2.bzl"]
        Workspace9["workspace9.bzl"]
    end
    
    MainWorkspace --> Workspace9
    Workspace9 --> Workspace8
    Workspace8 --> Workspace7
    Workspace7 --> Workspace6
    Workspace6 --> Workspace5
    Workspace5 --> Workspace4
    Workspace4 --> Workspace3
    Workspace3 --> Workspace2
    Workspace2 --> Workspace1
    Workspace1 --> Workspace0
```

The main `WORKSPACE` file is organized to split dependencies across multiple `.bzl` files. This works around Bazel's limitation that only `load()` statements can appear at the top of a `.bzl` file.

Sources: [WORKSPACE:1-36]()

### Cross-Platform Build Configuration

The `.bazelrc` file contains platform-specific build configurations for:

- Android (armeabi-v7a, arm64-v8a, x86, x86_64)
- iOS (armv7, arm64, x86_64, fat binary)
- Linux
- macOS
- Windows
- Embedded Linux

Each platform has specific compiler flags, such as C++ version standards (C++17 is the default) and optimization levels.

```mermaid
graph TD
    subgraph "Platform Config"
        BazelRC[".bazelrc Configuration"]
    end
    
    subgraph "Platforms"
        AndroidConfig["Android Configuration\n--config=android_arm64"]
        iOSConfig["iOS Configuration\n--config=ios_arm64"]
        LinuxConfig["Linux Configuration"]
        MacOSConfig["macOS Configuration"]
        WindowsConfig["Windows Configuration"]
    end
    
    BazelRC --> AndroidConfig
    BazelRC --> iOSConfig
    BazelRC --> LinuxConfig
    BazelRC --> MacOSConfig
    BazelRC --> WindowsConfig
```

Sources: [.bazelrc:1-162]()

### FlatBuffers Build Rules

FlatBuffers is a key technology used throughout the TFLite Support repository, particularly for the metadata system. The repository includes specialized build rules for working with FlatBuffers:

```mermaid
graph TD
    subgraph "FlatBuffers Build Rules"
        FBLibrary["flatbuffer_library_public"]
        CCLibrary["flatbuffer_cc_library"]
        PyLibrary["flatbuffer_py_library"]
        JavaLibrary["flatbuffer_java_library"]
        AndroidLibrary["flatbuffer_android_library"]
    end
    
    subgraph "Input"
        Schema[".fbs Schema Files"]
    end
    
    subgraph "Output"
        CC["C++ Headers/Sources"]
        Python["Python Classes"]
        Java["Java Classes"]
        Android["Android Classes"]
    end
    
    Schema --> FBLibrary
    FBLibrary --> CCLibrary
    FBLibrary --> PyLibrary
    FBLibrary --> JavaLibrary
    FBLibrary --> AndroidLibrary
    
    CCLibrary --> CC
    PyLibrary --> Python
    JavaLibrary --> Java
    AndroidLibrary --> Android
```

The `flatbuffers_library_public` rule generates code files for various programming languages from FlatBuffer schema (`.fbs`) files. Language-specific wrappers (`flatbuffer_cc_library`, `flatbuffer_py_library`, etc.) build upon this to create idiomatic libraries in each language.

Sources: [third_party/flatbuffers/build_defs.bzl:1-643](), [third_party/flatbuffers/BUILD.bazel:1-195]()

## Python Package

The TFLite Support Python package is built using a standard Python `setuptools` configuration, enhanced with custom build steps to handle C++ extensions and platform-specific requirements.

### Package Structure

The Python package includes:

- Task Library APIs for Vision, Text, and Audio tasks
- Metadata schemas and tools
- Android Codegen utilities

```mermaid
graph TD
    subgraph "Python Package Structure"
        PackageRoot["tflite-support Package"]
        TaskLib["Task Libraries"]
        MetadataLib["Metadata Libraries"]
        CodegenLib["Codegen Utilities"]
    end
    
    subgraph "Task Libraries"
        VisionTask["Vision Tasks"]
        TextTask["Text Tasks"]
        AudioTask["Audio Tasks"]
    end
    
    subgraph "Metadata Components"
        MetadataSchema["Metadata Schema"]
        MetadataWriter["Metadata Writer"]
        MetadataDisplayer["Metadata Displayer"]
    end
    
    PackageRoot --> TaskLib
    PackageRoot --> MetadataLib
    PackageRoot --> CodegenLib
    
    TaskLib --> VisionTask
    TaskLib --> TextTask
    TaskLib --> AudioTask
    
    MetadataLib --> MetadataSchema
    MetadataLib --> MetadataWriter
    MetadataLib --> MetadataDisplayer
```

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:1-166]()

### Build Process

The Python package build process:

1. Compiles C++ extensions using pybind11
2. Packages pre-built binaries along with Python sources
3. Handles version management and dependencies

The package uses a custom version management system, defined in [tensorflow_lite_support/tools/ci_build/update_version.py:1-120]().

Required dependencies include:
- absl-py
- numpy
- flatbuffers
- protobuf
- sounddevice

The package includes console scripts for the codegen tool: `tflite_codegen`.

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:15-166](), [tensorflow_lite_support/tools/ci_build/update_version.py:1-120]()

## Metadata Tools

The metadata system is a core component of TFLite Support, providing a standardized way to describe TensorFlow Lite models.

### Metadata Architecture

```mermaid
graph TD
    subgraph "Metadata Components"
        MetadataSchema["Metadata Schema (FlatBuffers)"]
        MetadataParser["Metadata Parser"]
        MetadataWriter["Metadata Writer"]
        MetadataInfo["Metadata Info Classes"]
        WriterUtils["Writer Utilities"]
    end
    
    subgraph "Task-Specific Writers"
        ImageClassifier["Image Classifier Writer"]
        ObjectDetector["Object Detector Writer"]
        ImageSegmenter["Image Segmenter Writer"]
        NLClassifier["NL Classifier Writer"]
        AudioClassifier["Audio Classifier Writer"]
        BERTClassifier["BERT NL Classifier Writer"]
    end
    
    subgraph "Tools"
        MetadataDisplayer["Metadata Displayer"]
        PythonAPI["Python API"]
    end
    
    MetadataSchema --> MetadataParser
    MetadataSchema --> MetadataWriter
    
    MetadataWriter --> WriterUtils
    MetadataWriter --> MetadataInfo
    
    WriterUtils --> ImageClassifier
    WriterUtils --> ObjectDetector
    WriterUtils --> ImageSegmenter
    WriterUtils --> NLClassifier
    WriterUtils --> AudioClassifier
    WriterUtils --> BERTClassifier
    
    MetadataInfo --> ImageClassifier
    MetadataInfo --> ObjectDetector
    MetadataInfo --> ImageSegmenter
    MetadataInfo --> NLClassifier
    MetadataInfo --> AudioClassifier
    MetadataInfo --> BERTClassifier
    
    MetadataParser --> MetadataDisplayer
    MetadataParser --> PythonAPI
```

The metadata tools provide classes and utilities for:
- Creating model metadata
- Reading and validating model metadata
- Displaying model metadata in human-readable format

Sources: [tensorflow_lite_support/metadata/python/BUILD:1-60](), [tensorflow_lite_support/metadata/python/metadata_writers/BUILD:1-134](), [tensorflow_lite_support/metadata/python/tests/BUILD:1-50]()

### FlatBuffers Integration

The metadata system relies heavily on FlatBuffers for schema definition and serialization. Custom C++ bindings are provided to expose FlatBuffers functionality to Python:

```mermaid
graph LR
    subgraph "FlatBuffers Integration"
        FlatBuffersLib["FlatBuffers Library"]
        PyWrapFlatbuffers["_pywrap_flatbuffers Module"]
        PythonAPI["Python API"]
    end
    
    FlatBuffersLib --> PyWrapFlatbuffers
    PyWrapFlatbuffers --> PythonAPI
```

The `_pywrap_flatbuffers` module exposes key FlatBuffers classes like `Parser`, `IDLOptions`, and `FlatBufferBuilder` to Python, enabling direct manipulation of FlatBuffer data.

Sources: [tensorflow_lite_support/metadata/flatbuffers_lib/flatbuffers_lib.cc:1-60]()

## Code Generation Tools

The code generation tools convert TFLite models with metadata into language-specific wrappers that provide type-safe access to model inputs and outputs.

### Android Java Code Generator

```mermaid
graph TD
    subgraph "Codegen Tools"
        CodegenLib["Codegen Library"]
        MetadataHelper["Metadata Helper"]
        CodeGenerator["Code Generator"]
        AndroidJavaGenerator["Android Java Generator"]
    end
    
    subgraph "Python Bindings"
        PyWrapCodegen["_pywrap_codegen Module"]
        CodegenScript["codegen.py CLI Tool"]
    end
    
    subgraph "Input/Output"
        TFLiteModel["TFLite Model (.tflite)"]
        JavaClasses["Generated Java Classes"]
    end
    
    MetadataHelper --> CodeGenerator
    CodeGenerator --> AndroidJavaGenerator
    
    TFLiteModel --> MetadataHelper
    AndroidJavaGenerator --> JavaClasses
    
    CodegenLib --> PyWrapCodegen
    PyWrapCodegen --> CodegenScript
```

The codegen system consists of:

1. A C++ library that parses TFLite models and their metadata
2. Code generators that output language-specific code
3. Python bindings that make these tools available via a Python API
4. A command-line interface (`tflite_codegen`) for integration into build processes

Currently, the primary focus is on generating Android Java wrappers for TFLite models, but the architecture is extensible to other languages and platforms.

Sources: [tensorflow_lite_support/codegen/BUILD:1-87](), [tensorflow_lite_support/codegen/python/BUILD:1-42]()

### Command-line Interface

The code generation tools are exposed through a Python command-line interface:

```
tflite_codegen --model=model.tflite --package_name=org.example.model --destination=output_dir
```

This CLI tool uses the Python bindings (`_pywrap_codegen`) to access the underlying C++ code generation libraries.

Sources: [tensorflow_lite_support/tools/pip_package/setup.py:79-81](), [tensorflow_lite_support/codegen/python/BUILD:30-41]()

## Documentation Tools

The TFLite Support repository includes tools for generating Python API documentation:

```mermaid
graph TD
    subgraph "Documentation Tools"
        DocScript["build_py_api_docs.py"]
        TensorflowDocs["TensorFlow Docs Library"]
    end
    
    subgraph "Input"
        PythonPackage["tflite_support Package"]
    end
    
    subgraph "Output"
        APIReference["API Reference Documentation"]
        TOC["Table of Contents"]
    end
    
    PythonPackage --> DocScript
    DocScript --> APIReference
    DocScript --> TOC
    TensorflowDocs --> DocScript
```

The documentation generator uses the TensorFlow docs library to create API references for the Python package. It handles both the `tflite_support` and `tensorflow_lite_support` packages, which have different but related APIs.

Sources: [tensorflow_lite_support/tools/docs/build_py_api_docs.py:1-105](), [tensorflow_lite_support/tools/docs/BUILD:1-16]()

## Custom Operations Support

The TFLite Support repository includes infrastructure for building and registering custom TensorFlow Lite operations:

- Whitespace tokenizer for text processing
- N-grams operation for text processing
- Ragged tensor operations

These custom operations are built using the core TensorFlow Lite registration mechanisms and exposed to Python via pybind11 wrappers.

Sources: [tensorflow_lite_support/custom_ops/kernel/BUILD:1-151](), [tensorflow_lite_support/custom_ops/python/BUILD:1-32](), [tensorflow_lite_support/custom_ops/kernel/ragged/py/BUILD:1-31]()

---

