<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/stablehlo · page 7 Build System and Tools · fetched 2026-11-17 -->

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/buildAndTestBazel.yml](.github/workflows/buildAndTestBazel.yml)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [build_tools/build_mlir.sh](build_tools/build_mlir.sh)
- [build_tools/github_actions/ci_build_bazel.sh](build_tools/github_actions/ci_build_bazel.sh)
- [build_tools/github_actions/ci_build_docs.sh](build_tools/github_actions/ci_build_docs.sh)
- [cmake/SetupSanitizers.cmake](cmake/SetupSanitizers.cmake)
- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/awesome.md](docs/awesome.md)
- [docs/generated/stablehlo_passes.md](docs/generated/stablehlo_passes.md)
- [docs/images/assets/stablehlo_ecosystem.svg](docs/images/assets/stablehlo_ecosystem.svg)
- [docs/images/assets/stablehlo_ecosystem_dark.svg](docs/images/assets/stablehlo_ecosystem_dark.svg)
- [stablehlo/integrations/python/setup.py](stablehlo/integrations/python/setup.py)
- [stablehlo/tools/StablehloOptMain.cpp](stablehlo/tools/StablehloOptMain.cpp)
- [stablehlo/transforms/CMakeLists.txt](stablehlo/transforms/CMakeLists.txt)
- [stablehlo/transforms/Passes.h](stablehlo/transforms/Passes.h)
- [stablehlo/transforms/Passes.td](stablehlo/transforms/Passes.td)

</details>



This document covers the build systems and tools available in the StableHLO project. It explains how to build StableHLO using CMake and Bazel, describes the command-line tools provided by the project, and outlines the testing infrastructure. For information about the StableHLO dialect implementation itself, see [Core Dialect](#2).

## Build System Overview

StableHLO supports two primary build systems: CMake and Bazel. Each system has different advantages and can be used depending on your project requirements and environment.

### Build Modes

StableHLO can be built in three distinct modes:

```mermaid
graph TD
    A["StableHLO"] --> B["Standalone"]
    A --> C["External"]
    A --> D["Embedded"]
    B --> E["StableHLO + MLIR (self-contained)"]
    C --> F["StableHLO (using external LLVM/MLIR)"]
    D --> G["StableHLO (part of another project)"]
```

- **Standalone**: Build MLIR as part of StableHLO (default for a fresh checkout)
- **External**: Build StableHLO as an external LLVM project (used by XLA/MHLO)
- **Embedded**: Build StableHLO as part of another MLIR project (used by torch-mlir)

The build mode is determined by a combination of options and environment variables, as defined in the main `CMakeLists.txt`.

Sources: [CMakeLists.txt:57-74](), [README.md:35-48]()

### CMake Build System

The CMake build system is the primary way to build StableHLO. It provides a comprehensive set of configuration options:

```mermaid
graph TD
    A["CMakeLists.txt"] --> B["Configure (cmake)"]
    B --> C["Build (ninja)"]
    C --> D["Libraries"]
    C --> E["Tools"]
    C --> F["Tests"]
    D --> G["libStablehloOps"]
    D --> H["libStablehloPasses"]
    E --> I["stablehlo-opt"]
    E --> J["stablehlo-translate"]
    F --> K["check-stablehlo-quick"]
    F --> L["check-stablehlo-slow"]
```

Key CMake options include:

| Option | Description | Default |
|--------|-------------|---------|
| `STABLEHLO_BUILD_EMBEDDED` | Build StableHLO as part of another project | OFF |
| `STABLEHLO_ENABLE_BINDINGS_PYTHON` | Enable Python bindings | OFF |
| `STABLEHLO_ENABLE_SANITIZER` | Enable a sanitizer (`address` for ASan) | OFF |
| `STABLEHLO_ENABLE_SPLIT_DWARF` | Enable split DWARF for faster builds | OFF |
| `STABLEHLO_ENABLE_LLD` | Use LLD as the linker for faster linking | OFF |

Sources: [CMakeLists.txt:45-51](), [CMakeLists.txt:79-83](), [CMakeLists.txt:154-168](), [cmake/SetupSanitizers.cmake:33-54]()

### Bazel Build System

The Bazel build system provides an alternative way to build StableHLO, particularly useful for projects that already use Bazel as their primary build system.

```mermaid
graph TD
    A["BUILD.bazel"] --> B["Configure (bazel)"]
    B --> C["Build (bazel build)"]
    C --> D["Libraries"]
    C --> E["Tools"]
    C --> F["Tests"]
    D --> G[":stablehlo_ops"]
    D --> H[":stablehlo_passes"]
    E --> I[":stablehlo-opt"]
    E --> J[":stablehlo-translate"]
    F --> K["//stablehlo/tests/..."]
```

The Bazel build system is defined in `BUILD.bazel` in the root directory and various BUILD files in subdirectories. It uses rules to generate code from TableGen files and build libraries and tools.

Sources: [BUILD.bazel:14-985](), [build_tools/github_actions/ci_build_bazel.sh:31-48]()

## Building StableHLO

### Using CMake

To build StableHLO with CMake:

1. First, build MLIR (if not already available):

```bash
MLIR_ENABLE_BINDINGS_PYTHON=OFF build_tools/build_mlir.sh <path/to/llvm-project> <path/to/llvm-build>
```

2. Then build StableHLO:

```bash
mkdir -p build && cd build
cmake .. -GNinja \
  -DCMAKE_BUILD_TYPE=Release \
  -DLLVM_ENABLE_ASSERTIONS=ON \
  -DMLIR_DIR=<path/to/llvm-build>/lib/cmake/mlir
ninja
```

For development, you might want to use additional options:

```bash
cmake .. -GNinja \
  -DSTABLEHLO_ENABLE_LLD=ON \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DLLVM_ENABLE_ASSERTIONS=ON \
  -DSTABLEHLO_ENABLE_SPLIT_DWARF=ON \
  -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DMLIR_DIR=<path/to/llvm-build>/lib/cmake/mlir
```

Sources: [README.md:92-134](), [build_tools/build_mlir.sh:16-69]()

### Using Bazel

To build StableHLO with Bazel:

```bash
bazel build //...
```

To build and test specific targets:

```bash
bazel build //stablehlo/...
bazel test //stablehlo/tests/...
```

Bazel also supports incremental rebuilds based on changes since a specific commit:

```bash
bazel-diff generate-hashes -w <workspace> -b <bazel-path> <hashes.json>
bazel-diff get-impacted-targets -sh <start-hashes.json> -fh <final-hashes.json> -o <targets.txt>
bazel build --target_pattern_file=<targets.txt>
```

Sources: [build_tools/github_actions/ci_build_bazel.sh:31-99](), [.github/workflows/buildAndTestBazel.yml:66-83]()

## Command-line Tools

StableHLO provides several command-line tools for working with StableHLO programs.

### stablehlo-opt

The `stablehlo-opt` tool applies optimizations and transformations to StableHLO programs. It is built on MLIR's `mlir-opt` tool but includes StableHLO-specific passes and dialects.

```mermaid
graph TD
    A["Input MLIR"] --> B["stablehlo-opt"]
    B --> C["Transformation Passes"]
    C --> D["Output MLIR"]
    B --> E["Registered Components"]
    E --> F["StableHLO Dialect"]
    E --> G["CHLO Dialect"]
    E --> H["VHLO Dialect"]
    E --> I["Interpreter Dialect"]
    E --> J["Transformation Passes"]
```

The implementation registers all StableHLO passes and dialects, then uses MLIR's `MlirOptMain` to handle command line options and apply the requested transformations.

Example usage:

```bash
stablehlo-opt input.mlir -stablehlo-legalize-to-vhlo -o output.mlir
```

Sources: [stablehlo/tools/StablehloOptMain.cpp:16-50](), [stablehlo/transforms/Passes.h:17-194]()

### stablehlo-translate

The `stablehlo-translate` tool converts between different representations of StableHLO programs, particularly between MLIR textual format and bytecode serialization.

```mermaid
graph TD
    A["Input File"] --> B["stablehlo-translate"]
    B --> C["Conversion"]
    C --> D["Output File"]
    C --> E["Supported Formats"]
    E --> F["MLIR Text"]
    E --> G["MLIR Bytecode"]
```

Example usage:

```bash
stablehlo-translate input.mlir --mlir-to-bytecode -o output.bc
stablehlo-translate input.bc --bytecode-to-mlir -o output.mlir
```

This tool is crucial for StableHLO's serialization functionality, enabling portable artifacts for model exchange.

Sources: [BUILD.bazel:970-978]()

## StableHLO Passes

StableHLO includes a comprehensive set of transformation passes, defined in `stablehlo/transforms/Passes.td` and implemented in corresponding C++ files.

```mermaid
graph TD
    A["StableHLO Program"] --> B["Pass Categories"]
    B --> C["Legalization"]
    B --> D["Optimization"]
    B --> E["Shape Handling"]
    B --> F["Serialization"]
    C --> G["stablehlo-legalize-to-vhlo"]
    C --> H["vhlo-legalize-to-stablehlo"]
    C --> I["chlo-legalize-to-stablehlo"]
    D --> J["stablehlo-aggressive-simplification"]
    E --> K["stablehlo-refine-shapes"]
    E --> L["stablehlo-canonicalize-dynamism"]
    F --> M["vhlo-to-version"]
```

Key passes include:

| Pass | Description |
|------|-------------|
| `stablehlo-legalize-to-vhlo` | Converts StableHLO to VHLO for serialization |
| `vhlo-legalize-to-stablehlo` | Converts VHLO back to StableHLO after deserialization |
| `chlo-legalize-to-stablehlo` | Converts CHLO operations to StableHLO |
| `stablehlo-canonicalize-dynamism` | Converts dynamic ops to static ones when possible |
| `stablehlo-refine-shapes` | Refines shape information across a program |
| `stablehlo-aggressive-simplification` | Performs aggressive optimizations |

Pipeline passes are also available for common sequences:

| Pipeline | Description |
|----------|-------------|
| `stablehlo-deserialize` | Converts portable artifacts to StableHLO programs |
| `stablehlo-remove-dynamism` | Removes dynamism from programs using shape refinement |
| `stablehlo-lower-quant` | Decomposes quantized operations into primitive math |

Sources: [stablehlo/transforms/Passes.td:18-566](), [stablehlo/transforms/Passes.h:43-190](), [docs/generated/stablehlo_passes.md:3-504]()

## Testing Infrastructure

StableHLO includes a comprehensive testing infrastructure, organized into two main categories:

```mermaid
graph TD
    A["Test Targets"] --> B["check-stablehlo-quick"]
    A --> C["check-stablehlo-slow"]
    A --> D["check-stablehlo-ci"]
    B --> E["Unit Tests"]
    B --> F["Integration Tests"]
    C --> G["Long-running Tests"]
    D --> B
    D --> C
```

| Target | Description |
|--------|-------------|
| `check-stablehlo-quick` | Fast-running tests suitable for development |
| `check-stablehlo-slow` | Longer-running tests for thorough verification |
| `check-stablehlo-ci` | Comprehensive test suite for CI (includes both quick and slow) |

These targets can be run with CMake or Bazel:

```bash
# Using CMake
ninja check-stablehlo-quick

# Using Bazel
bazel test //stablehlo/tests/...
```

Sources: [CMakeLists.txt:203-218](), [build_tools/github_actions/ci_build_bazel.sh:31-48](), [.github/workflows/buildAndTestBazel.yml:66-83]()

## Python Bindings

StableHLO provides Python bindings for working with StableHLO programs in Python. These bindings are built on MLIR's Python binding infrastructure.

```mermaid
graph TD
    A["StableHLO C++ Implementation"] --> B["MLIR Python Binding Infrastructure"]
    B --> C["StableHLO Python Bindings"]
    C --> D["Python API"]
    D --> E["Python Applications"]
```

To enable Python bindings, configure CMake with:

```bash
cmake .. -GNinja -DSTABLEHLO_ENABLE_BINDINGS_PYTHON=ON
```

After building, you can use the bindings:

```python
from mlir.dialects import stablehlo
from mlir.ir import Context, Location
```

The Python bindings can also be installed as a wheel, which is available through GitHub releases:

```bash
pip install stablehlo -f https://github.com/openxla/stablehlo/releases/expanded_assets/dev-wheels
```

Sources: [CMakeLists.txt:190-193](), [README.md:150-182](), [stablehlo/integrations/python/setup.py:15-58]()

## Documentation Tools

The StableHLO project includes tools for generating documentation, particularly for passes and dialects:

```mermaid
graph TD
    A["TableGen Source"] --> B["Bazel Build"]
    B --> C["Generated Markdown"]
    C --> D["Generated Documentation"]
    A --> E["CMake Build"]
    E --> C
```

The documentation building process can be executed using the `ci_build_docs.sh` script:

```bash
./build_tools/github_actions/ci_build_docs.sh
```

This script builds documentation for:
- StableHLO passes
- StableHLO optimization passes
- Interpreter passes
- Linalg passes
- TOSA passes
- CHLO dialect

Sources: [build_tools/github_actions/ci_build_docs.sh:18-62](), [docs/_toc.yaml:13-71]()

## CI/CD Integration

StableHLO uses GitHub Actions for continuous integration, with separate workflows for CMake and Bazel builds. The CI system ensures that all changes pass tests before being merged.

```mermaid
graph TD
    A["GitHub Actions"] --> B["Build and Test (Bazel)"]
    A --> C["Build and Test (CMake)"]
    B --> D["Build All Targets"]
    B --> E["Build Changed Targets"]
    B --> F["Check Documentation"]
    C --> G["Build MLIR"]
    C --> H["Build StableHLO"]
    C --> I["Run Tests"]
```

The Bazel workflow supports differential builds, which only build and test targets affected by changes in a pull request, improving CI efficiency.

Sources: [.github/workflows/buildAndTestBazel.yml:15-89](), [build_tools/github_actions/ci_build_bazel.sh:15-99]()

---

