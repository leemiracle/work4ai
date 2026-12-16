<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/xgboost · page 7 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [R-package/CMakeLists.txt](R-package/CMakeLists.txt)
- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [cmake/FindOpenMPMacOS.cmake](cmake/FindOpenMPMacOS.cmake)
- [cmake/Utils.cmake](cmake/Utils.cmake)
- [doc/changes/v3.0.0.rst](doc/changes/v3.0.0.rst)
- [include/xgboost/version_config.h](include/xgboost/version_config.h)
- [jvm-packages/CMakeLists.txt](jvm-packages/CMakeLists.txt)
- [jvm-packages/pom.xml](jvm-packages/pom.xml)
- [jvm-packages/xgboost4j-example/pom.xml](jvm-packages/xgboost4j-example/pom.xml)
- [jvm-packages/xgboost4j-flink/pom.xml](jvm-packages/xgboost4j-flink/pom.xml)
- [jvm-packages/xgboost4j-spark-gpu/pom.xml](jvm-packages/xgboost4j-spark-gpu/pom.xml)
- [jvm-packages/xgboost4j-spark/pom.xml](jvm-packages/xgboost4j-spark/pom.xml)
- [jvm-packages/xgboost4j/pom.xml](jvm-packages/xgboost4j/pom.xml)
- [ops/pipeline/build-python-wheels-cpu.sh](ops/pipeline/build-python-wheels-cpu.sh)
- [ops/pipeline/build-python-wheels-macos.sh](ops/pipeline/build-python-wheels-macos.sh)
- [ops/script/change_version.py](ops/script/change_version.py)
- [ops/script/changelog.py](ops/script/changelog.py)
- [ops/script/pypi_variants.py](ops/script/pypi_variants.py)
- [ops/script/release_artifacts.py](ops/script/release_artifacts.py)
- [ops/script/run_clang_tidy.py](ops/script/run_clang_tidy.py)
- [plugin/CMakeLists.txt](plugin/CMakeLists.txt)
- [python-package/pyproject.toml](python-package/pyproject.toml)
- [python-package/pyproject.toml.in](python-package/pyproject.toml.in)
- [python-package/pyproject.toml.stub.in](python-package/pyproject.toml.stub.in)
- [python-package/xgboost/VERSION](python-package/xgboost/VERSION)
- [python-package/xgboost/config.py](python-package/xgboost/config.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [tests/cpp/CMakeLists.txt](tests/cpp/CMakeLists.txt)

</details>



This page provides an overview of the multi-system build architecture used by XGBoost. The project employs a tiered approach to support its high-performance C++ core while providing native integration for Python, R, and JVM environments.

## Overview

XGBoost's build architecture centers around a high-performance C++ core library, which is consumed by various language-specific build systems. The primary orchestration is handled by **CMake**, which generates the core shared library and manages C++ dependencies.

```mermaid
graph TD
    subgraph "Language-Specific Build Systems"
        Setuptools["setuptools / hatchling<br>(Python)"]
        Maven["Maven<br>(JVM)"]
        RBuild["R CMD build<br>(R)"]
    end

    subgraph "Core Build Orchestrator"
        CMake["CMake"]
    end

    subgraph "Source Code"
        CppCore["C++ Core<br>(src/, include/)"]
        CudaSrc["CUDA Kernels<br>(*.cu)"]
        LanguageBindings["Language Bindings<br>(python-package/, R-package/, jvm-packages/)"]
    end

    CMake -->|Compiles| CppCore
    CMake -->|Compiles| CudaSrc
    
    Setuptools -->|Invokes/Links| CMake
    Maven -->|Invokes via create_jni.py| CMake
    RBuild -->|Invokes| CMake

    subgraph "Artifacts"
        PyWheel["Python Wheels"]
        JarPkg["JAR Files"]
        RPkg["R Binary/Source"]
    end

    Setuptools --> PyWheel
    Maven --> JarPkg
    RBuild --> RPkg
```

Sources: [CMakeLists.txt:1-46](), [python-package/pyproject.toml:2-8](), [jvm-packages/pom.xml:1-10](), [R-package/DESCRIPTION:1-48]()

## Core C++ Build (CMake)

The CMake system is the foundation of XGBoost. It handles compiler verification (requiring C++17), feature detection (OpenMP, CUDA), and plugin management.

### Key Build Targets
- **`objxgboost`**: An object library containing all compiled C++ and CUDA sources [src/CMakeLists.txt:13-23](). This target is shared across language bindings to avoid redundant compilation.
- **`testxgboost`**: The main C++ testing executable using GoogleTest [tests/cpp/CMakeLists.txt:1-11]().

### Build Options
The system exposes numerous toggles to customize the binary:
- `USE_CUDA`: Enables GPU acceleration [CMakeLists.txt:75]().
- `USE_NCCL`: Enables multi-node multi-GPU support [CMakeLists.txt:76]().
- `PLUGIN_SYCL`: Enables Intel GPU support via SYCL [CMakeLists.txt:111]().
- `JVM_BINDINGS`: Configures the build for JNI compatibility [CMakeLists.txt:59]().

For a deep dive into CMake configurations, see [CMake Configuration](#7.1).

Sources: [CMakeLists.txt:23-39](), [src/CMakeLists.txt:11-23](), [tests/cpp/CMakeLists.txt:62-66]()

## Python Package Build (Setuptools/Hatchling)

The Python package uses `hatchling` as the build backend [python-package/pyproject.toml:8](). It manages metadata, dependencies like `numpy` and `scipy`, and optional dependencies for `dask` or `pyspark` [python-package/pyproject.toml:32-47]().

The build process involves:
1. Compiling the C++ core library via CMake.
2. Bundling the resulting shared library (`libxgboost.so` or `xgboost.dll`) into the wheel.
3. Managing variant-specific dependencies (e.g., `nvidia-nccl-cu12` for Linux GPU wheels) [python-package/pyproject.toml:35]().

Sources: [python-package/pyproject.toml:2-47]()

## JVM Package Build (Maven)

The JVM ecosystem (XGBoost4J) is managed by Maven. It is a multi-module project that generates JNI bindings and integrates with Spark and Flink.

```mermaid
graph TD
    subgraph "Maven Modules [jvm-packages/pom.xml]"
        Parent["xgboost-jvm (Parent POM)"]
        Core4J["xgboost4j"]
        Spark4J["xgboost4j-spark"]
        SparkGPU["xgboost4j-spark-gpu"]
        Flink4J["xgboost4j-flink"]
    end

    subgraph "Native Integration"
        JNI["create_jni.py"]
        CMakeInv["CMake"]
    end

    Parent --> Core4J
    Core4J --> Spark4J
    Core4J --> Flink4J
    Spark4J --> SparkGPU
    
    Core4J -.->|exec-maven-plugin| JNI
    JNI -.->|generates| CMakeInv
```

### Module Roles
- **`xgboost4j`**: Contains the core JNI logic and `create_jni.py` invocation [jvm-packages/xgboost4j/pom.xml:11-14]().
- **`xgboost4j-spark`**: Provides the Spark MLlib interface [jvm-packages/xgboost4j-spark/pom.xml:11-13]().
- **`xgboost4j-spark-gpu`**: Specifically for RAPIDS-accelerated Spark training [jvm-packages/xgboost4j-spark-gpu/pom.xml:11-15]().

For details on profiles and JNI generation, see [Maven Build System](#7.2).

Sources: [jvm-packages/pom.xml:96-121](), [jvm-packages/xgboost4j/pom.xml:83-115](), [jvm-packages/xgboost4j-spark/pom.xml:58-63]()

## R Package Build System

The R package build is driven by the `DESCRIPTION` file and a specialized `CMakeLists.txt` in the `R-package/` directory. It requires a C++17 compliant compiler [R-package/DESCRIPTION:75](). When `R_LIB` is enabled in the main CMake configuration, the system produces a shared library optimized for the R runtime [CMakeLists.txt:60]().

Sources: [R-package/DESCRIPTION:1-75](), [CMakeLists.txt:60]()

## CI/CD and Release

XGBoost employs a complex CI/CD pipeline primarily hosted on GitHub Actions. This system automates:
- Multi-platform testing (Linux, Windows, macOS).
- Cross-architecture builds (x86_64, aarch64).
- Python wheel auditing and distribution.
- Nightly artifact uploads to S3.

For documentation on the CI infrastructure and release scripts, see [CI/CD Pipeline and Release Process](#7.3).

Sources: [ops/script/release_artifacts.py:1-20](), [ops/script/pypi_variants.py:1-15]()

---
**Child Pages:**
- [CMake Configuration](#7.1) — Detailed C++ build options and target architecture.
- [Maven Build System](#7.2) — JVM module structure and cross-platform packaging.
- [CI/CD Pipeline and Release Process](#7.3) — Automation, S3 deployment, and release workflows.

---

