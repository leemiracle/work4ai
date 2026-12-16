<!-- source: DeepWiki mcp.deepwiki.com · repo google/sentencepiece · page 5 Build and Distribution · fetched 2026-11-19 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [python/build_bundled.sh](python/build_bundled.sh)
- [python/exports.txt](python/exports.txt)
- [python/setup.py](python/setup.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This page explains how SentencePiece is built from source and distributed across platforms. SentencePiece provides a flexible build infrastructure supporting **CMake** for core C++ components [CMakeLists.txt:15-36](), **Bazel** for modular workspace integration, **setuptools** for Python packaging [python/setup.py:24-30](), and automated **CI/CD workflows** for multi-platform binary distribution.

As a parent page, this section provides a high-level overview. For deep technical details, configuration parameters, and step-by-step instructions, refer to the child pages:
- [CMake Build System](#5.1)
- [Python Package Build](#5.2)
- [CI/CD Workflows](#5.3)
- [Bazel Build and Docker](#5.4)

---

## Build System Architecture and Code Entities

The following diagrams bridge the high-level build and distribution infrastructure to the underlying code entities and configuration scripts (`CMakeLists.txt`, `python/setup.py`, `python/build_bundled.sh`, and `python/exports.txt`).

### Title: Build Configuration to Target Entities Mapping
```mermaid
flowchart TD
    subgraph "Build Config Space"
        CMakeRoot["CMakeLists.txt"]
        CMakeSrc["src/CMakeLists.txt"]
        SetupPy["python/setup.py"]
    end

    subgraph "Target Entities"
        LibSP["sentencepiece / sentencepiece_processor"]
        LibTrain["sentencepiece_train / sentencepiece_trainer"]
        Protos["sentencepiece_proto / sentencepiece_model_proto"]
        PyExt["_sentencepiece Python Extension"]
    end

    CMakeRoot --> CMakeSrc
    CMakeSrc --> LibSP
    CMakeSrc --> LibTrain
    CMakeSrc --> Protos

    SetupPy --> PyExt
    LibSP --> PyExt
    LibTrain --> PyExt
```
Sources: [CMakeLists.txt:15-196](), [src/CMakeLists.txt:18-192](), [python/setup.py:24-160]()

### Title: Distribution Channels to Packaging Scripts Mapping
```mermaid
flowchart TD
    subgraph "Distribution Channel"
        PyPI["Python PyPI Wheel"]
        NativePkg["Native C++ Package"]
    end

    subgraph "Code Entity Space"
        Setup["python/setup.py"]
        Bundled["python/build_bundled.sh"]
        CMake["CMakeLists.txt"]
        Exports["python/exports.txt"]
    end

    PyPI --> Setup
    PyPI --> Bundled
    PyPI --> Exports
    NativePkg --> CMake
```
Sources: [python/setup.py:24-160](), [python/build_bundled.sh:1-26](), [CMakeLists.txt:15-196](), [python/exports.txt:1-6]()

---

## 5.1 CMake Build System

SentencePiece uses **CMake** as its primary native build system for compiling the core C++ libraries (`libsentencepiece` and `libsentencepiece_train`) and command-line utilities (`spm_train`, `spm_encode`, etc.) [CMakeLists.txt:26-36](). It supports dependency providers for Abseil and Protocol Buffers (`SPM_ABSL_PROVIDER`, `SPM_PROTOBUF_PROVIDER`) [CMakeLists.txt:55-60](), protocol buffer compilation, pkg-config exports, cross-compilation toolchains, and CPack packaging.

For detailed configuration options, target exports, and platform-specific compilation rules, see [CMake Build System](#5.1).

Sources: [CMakeLists.txt:15-196](), [src/CMakeLists.txt:18-119]()

---

## 5.2 Python Package Build

Python bindings are distributed via `setuptools` and `pybind11` [python/setup.py:24-30](). The build script (`python/setup.py`) coordinates compilation of the C++ extension module by locating pre-built static libraries or triggering bundled builds (`python/build_bundled.sh`) [python/setup.py:101-113](), linking platform-specific symbols, applying symbol export lists (`python/exports.txt`) [python/setup.py:126-144](), and generating wheel distributions.

For details on `setup.py` hooks, MANIFEST configuration, and symbol visibility management, see [Python Package Build](#5.2).

Sources: [python/setup.py:1-215](), [python/build_bundled.sh:1-26](), [python/exports.txt:1-6]()

---

## 5.3 CI/CD Workflows

Continuous integration and automated distribution are handled through GitHub Actions. Workflows validate commits, execute unit tests across diverse operating systems, compile cross-architecture binaries using QEMU, run fuzzing suites, and automatically publish verified Python wheels and binary distributions to PyPI and GitHub Releases upon tagging.

For details on matrix configurations, wheel building scripts, and pinned dependencies, see [CI/CD Workflows](#5.3).

Sources: [CMakeLists.txt:15-36]()

---

## 5.4 Bazel Build and Docker

In addition to CMake, SentencePiece provides full Bazel workspace support for seamless integration into larger projects with external dependencies such as `abseil-cpp`, `protobuf`, `darts-clone`, and `libsais`. Pre-configured Docker environments are also provided for containerized compilation and deployment.

For workspace rules, `.bazelrc` options, and container image descriptions, see [Bazel Build and Docker](#5.4).

Sources: [CMakeLists.txt:15-36]()

---

