<!-- source: DeepWiki mcp.deepwiki.com · repo apache/arrow · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [ci/scripts/cpp_build.sh](ci/scripts/cpp_build.sh)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/CMakePresets.json](cpp/CMakePresets.json)
- [cpp/build-support/trim-boost.sh](cpp/build-support/trim-boost.sh)
- [cpp/cmake_modules/BuildUtils.cmake](cpp/cmake_modules/BuildUtils.cmake)
- [cpp/cmake_modules/DefineOptions.cmake](cpp/cmake_modules/DefineOptions.cmake)
- [cpp/cmake_modules/SetupCxxFlags.cmake](cpp/cmake_modules/SetupCxxFlags.cmake)
- [cpp/cmake_modules/ThirdpartyToolchain.cmake](cpp/cmake_modules/ThirdpartyToolchain.cmake)
- [cpp/examples/minimal_build/CMakeLists.txt](cpp/examples/minimal_build/CMakeLists.txt)
- [cpp/examples/minimal_build/run.sh](cpp/examples/minimal_build/run.sh)
- [cpp/examples/minimal_build/run_static.bat](cpp/examples/minimal_build/run_static.bat)
- [cpp/examples/parquet/CMakeLists.txt](cpp/examples/parquet/CMakeLists.txt)
- [cpp/examples/parquet/parquet_arrow/CMakeLists.txt](cpp/examples/parquet/parquet_arrow/CMakeLists.txt)
- [cpp/src/arrow/CMakeLists.txt](cpp/src/arrow/CMakeLists.txt)
- [cpp/src/arrow/compute/api_vector.cc](cpp/src/arrow/compute/api_vector.cc)
- [cpp/src/arrow/compute/api_vector.h](cpp/src/arrow/compute/api_vector.h)
- [cpp/src/arrow/compute/kernels/CMakeLists.txt](cpp/src/arrow/compute/kernels/CMakeLists.txt)
- [cpp/src/arrow/compute/registry.cc](cpp/src/arrow/compute/registry.cc)
- [cpp/src/arrow/compute/registry_internal.h](cpp/src/arrow/compute/registry_internal.h)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc-patch.xml](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc-patch.xml)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc.wxs](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-flight-sql-odbc.wxs)
- [cpp/src/arrow/flight/sql/odbc/install/windows/arrow-wix-banner.bmp](cpp/src/arrow/flight/sql/odbc/install/windows/arrow-wix-banner.bmp)
- [cpp/src/arrow/flight/sql/odbc/install/windows/versioninfo.rc.in](cpp/src/arrow/flight/sql/odbc/install/windows/versioninfo.rc.in)
- [cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.cc](cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.cc)
- [cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.h](cpp/src/arrow/flight/sql/odbc/odbc_impl/config/configuration.h)
- [cpp/src/arrow/util/converter.h](cpp/src/arrow/util/converter.h)
- [cpp/src/parquet/CMakeLists.txt](cpp/src/parquet/CMakeLists.txt)
- [cpp/thirdparty/versions.txt](cpp/thirdparty/versions.txt)
- [dev/release/binary-task.rb](dev/release/binary-task.rb)
- [dev/release/verify-apt.sh](dev/release/verify-apt.sh)
- [dev/release/verify-release-candidate.sh](dev/release/verify-release-candidate.sh)
- [dev/release/verify-yum.sh](dev/release/verify-yum.sh)
- [dev/tasks/linux-packages/apache-arrow-apt-source/debian/changelog](dev/tasks/linux-packages/apache-arrow-apt-source/debian/changelog)
- [dev/tasks/linux-packages/apache-arrow-release/yum/Apache-Arrow.repo](dev/tasks/linux-packages/apache-arrow-release/yum/Apache-Arrow.repo)
- [dev/tasks/linux-packages/apache-arrow-release/yum/apache-arrow-release.spec.in](dev/tasks/linux-packages/apache-arrow-release/yum/apache-arrow-release.spec.in)
- [dev/tasks/linux-packages/apache-arrow/Rakefile](dev/tasks/linux-packages/apache-arrow/Rakefile)
- [dev/tasks/linux-packages/apache-arrow/apt/debian-bookworm/Dockerfile](dev/tasks/linux-packages/apache-arrow/apt/debian-bookworm/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/apt/ubuntu-jammy/Dockerfile](dev/tasks/linux-packages/apache-arrow/apt/ubuntu-jammy/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/debian/changelog](dev/tasks/linux-packages/apache-arrow/debian/changelog)
- [dev/tasks/linux-packages/apache-arrow/debian/control.in](dev/tasks/linux-packages/apache-arrow/debian/control.in)
- [dev/tasks/linux-packages/apache-arrow/debian/libarrow-dev.install](dev/tasks/linux-packages/apache-arrow/debian/libarrow-dev.install)
- [dev/tasks/linux-packages/apache-arrow/debian/rules](dev/tasks/linux-packages/apache-arrow/debian/rules)
- [dev/tasks/linux-packages/apache-arrow/yum/almalinux-8/Dockerfile](dev/tasks/linux-packages/apache-arrow/yum/almalinux-8/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/yum/almalinux-9/Dockerfile](dev/tasks/linux-packages/apache-arrow/yum/almalinux-9/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/yum/amazon-linux-2023/Dockerfile](dev/tasks/linux-packages/apache-arrow/yum/amazon-linux-2023/Dockerfile)
- [dev/tasks/linux-packages/apache-arrow/yum/arrow.spec.in](dev/tasks/linux-packages/apache-arrow/yum/arrow.spec.in)
- [dev/tasks/linux-packages/apache-arrow/yum/centos-9-stream/Dockerfile](dev/tasks/linux-packages/apache-arrow/yum/centos-9-stream/Dockerfile)
- [dev/tasks/linux-packages/package-task.rb](dev/tasks/linux-packages/package-task.rb)
- [dev/tasks/tasks.yml](dev/tasks/tasks.yml)
- [docs/source/python/api/arrays.rst](docs/source/python/api/arrays.rst)
- [docs/source/python/api/datatypes.rst](docs/source/python/api/datatypes.rst)
- [docs/source/python/extending_types.rst](docs/source/python/extending_types.rst)
- [python/pyarrow/__init__.py](python/pyarrow/__init__.py)
- [python/pyarrow/array.pxi](python/pyarrow/array.pxi)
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
- [python/pyarrow/tests/test_convert_builtin.py](python/pyarrow/tests/test_convert_builtin.py)
- [python/pyarrow/tests/test_extension_type.py](python/pyarrow/tests/test_extension_type.py)
- [python/pyarrow/tests/test_misc.py](python/pyarrow/tests/test_misc.py)
- [python/pyarrow/tests/test_scalars.py](python/pyarrow/tests/test_scalars.py)
- [python/pyarrow/tests/test_table.py](python/pyarrow/tests/test_table.py)
- [python/pyarrow/tests/test_types.py](python/pyarrow/tests/test_types.py)
- [python/pyarrow/types.pxi](python/pyarrow/types.pxi)
- [python/pyarrow/types.py](python/pyarrow/types.py)

</details>



Apache Arrow is a cross-language development platform for in-memory analytics. It specifies a standardized columnar memory format for flat and hierarchical data, organized for efficient analytic operations on modern hardware. This repository implements the Arrow specification in C++ and provides language bindings for Python, R, Java, C#, Go, Rust, JavaScript, and Ruby.

This page provides a high-level introduction to the Apache Arrow repository structure and its major systems. For detailed information about the Arrow specification and its benefits, see [What is Apache Arrow](#1.1). For a detailed breakdown of the directory organization, see [Repository Structure](#1.2). For architectural diagrams showing system relationships, see [Architecture and Key Systems](#1.3).

## Purpose and Scope

The Apache Arrow repository at https://github.com/apache/arrow is a monorepo containing:

- **Core C++ Implementation**: The foundational library implementing the Arrow columnar format, compute engine (Acero), file I/O (Parquet, CSV, IPC), and network protocols (Flight RPC)
- **Language Bindings**: Wrappers that expose Arrow functionality to Python, R, Java, C#, GLib/Ruby, and other languages
- **Build and Release Infrastructure**: CMake-based build system, CI/CD pipelines, and packaging for multiple platforms
- **Testing and Integration**: Cross-language integration tests ensuring interoperability between implementations

**Sources**: [cpp/CMakeLists.txt:18-28](), [dev/tasks/tasks.yml:18-124](), [.env:1-110]()

## Repository Organization

### Monorepo Structure

```mermaid
graph TB
    subgraph "Top-Level Directories"
        cpp["cpp/<br/>C++ Implementation"]
        python["python/<br/>PyArrow"]
        r["r/<br/>R Package"]
        java["java/<br/>Java Implementation"]
        csharp["csharp/<br/>C# .NET"]
        c_glib["c_glib/<br/>GLib Bindings"]
        ruby["ruby/<br/>Ruby Gems"]
        go["go/<br/>Go Implementation"]
        js["js/<br/>JavaScript"]
        dev["dev/<br/>Build & Release Scripts"]
        ci["ci/<br/>CI Configuration"]
        docs["docs/<br/>Documentation"]
    end
    
    subgraph "Shared Resources"
        format["format/<br/>Flatbuffers Schemas"]
        testing["testing/<br/>Test Data"]
    end
    
    cpp --> format
    python --> cpp
    r --> cpp
    c_glib --> cpp
    ruby --> c_glib
    java --> format
    
    dev --> cpp
    dev --> python
    dev --> r
    dev --> java
    
    ci --> dev
    
    style cpp fill:#e1f5ff,stroke:#333,stroke-width:2px
    style python fill:#c8e6c9,stroke:#333,stroke-width:2px
    style r fill:#c8e6c9,stroke:#333,stroke-width:2px
```

The repository uses a monorepo structure where all language implementations and tooling coexist. The C++ library at `cpp/` forms the foundation, with language bindings depending on it either directly (Python, R, GLib) or by implementing the specification independently (Java, Go).

**Sources**: [cpp/CMakeLists.txt:1-280](), [python/pyarrow/__init__.py:1-450](), [r/ (inferred from tasks.yml)](), [dev/tasks/tasks.yml:1-886]()

## Core Components

### The C++ Foundation

```mermaid
graph TB
    subgraph "libarrow Core"
        memory["Memory Management<br/>Buffer, MemoryPool"]
        types["Type System<br/>DataType, Schema, Field"]
        arrays["Data Structures<br/>Array, ChunkedArray<br/>RecordBatch, Table"]
        compute["Compute Engine<br/>Function Registry<br/>300+ Kernels"]
    end
    
    subgraph "libarrow Components"
        dataset["Dataset API<br/>Scanner, FileFormat<br/>Partitioning"]
        io["I/O Layer<br/>Parquet, CSV, IPC<br/>FileSystem"]
        acero["Acero Engine<br/>ExecPlan, ExecNode"]
        flight["Flight RPC<br/>FlightServer, FlightClient"]
    end
    
    memory --> arrays
    types --> arrays
    arrays --> compute
    
    compute --> acero
    dataset --> acero
    io --> dataset
    
    style memory fill:#e1f5ff,stroke:#333,stroke-width:2px
    style compute fill:#ffe1e1,stroke:#333,stroke-width:2px
```

The C++ library at [cpp/src/arrow/]() implements the core Arrow functionality. Key classes include:

- `arrow::Buffer` and `arrow::MemoryPool` for memory management [cpp/src/arrow/buffer.cc]()
- `arrow::DataType`, `arrow::Schema`, `arrow::Field` for type definitions [cpp/src/arrow/type.cc]()
- `arrow::Array`, `arrow::ChunkedArray`, `arrow::Table` for data containers [cpp/src/arrow/array/](), [cpp/src/arrow/table.cc]()
- `arrow::compute::Function` for compute operations [cpp/src/arrow/compute/]()

**Sources**: [cpp/src/arrow/CMakeLists.txt:356-424](), [cpp/CMakeLists.txt:99-280]()

### Language Bindings Architecture

```mermaid
graph LR
    subgraph "PyArrow Python"
        pyx["Cython Layer<br/>.pyx files<br/>pyarrow.lib"]
        pyapi["Python API<br/>pa.array()<br/>pa.Table"]
    end
    
    subgraph "R Package"
        rcpp["cpp11 Bridge<br/>arrowExports.cpp"]
        rapi["R API<br/>arrow::read_parquet()"]
    end
    
    subgraph "GLib/Ruby"
        gobject["GObject Wrapper<br/>garrow-*.c"]
        rbapi["Ruby API<br/>Arrow::Table"]
    end
    
    subgraph "libarrow.so"
        cppcore["C++ Core"]
    end
    
    pyx --> cppcore
    pyapi --> pyx
    
    rcpp --> cppcore
    rapi --> rcpp
    
    gobject --> cppcore
    rbapi --> gobject
    
    style cppcore fill:#e1f5ff,stroke:#333,stroke-width:2px
    style pyx fill:#c8e6c9,stroke:#333,stroke-width:2px
```

Language bindings wrap the C++ library through different mechanisms:

- **PyArrow**: Uses Cython to wrap C++ classes in [python/pyarrow/*.pxi]() files
- **R**: Uses cpp11 package with bindings generated in [r/src/arrowExports.cpp]()
- **GLib/Ruby**: Uses GObject Introspection with C wrappers in [c_glib/arrow-glib/]()
- **Java**: Independent implementation following the Arrow specification

**Sources**: [python/pyarrow/array.pxi:1-600](), [python/pyarrow/table.pxi:1-700](), [python/pyarrow/types.pxi:1-400]()

## Build System

### Dependency Resolution Strategy

```mermaid
graph TD
    cmake["CMakeLists.txt<br/>ARROW_DEPENDENCY_SOURCE"]
    
    toolchain["ThirdpartyToolchain.cmake<br/>resolve_dependency()"]
    versions["versions.txt<br/>50+ Dependencies"]
    
    auto["AUTO:<br/>Find System → Fallback Bundle"]
    system["SYSTEM:<br/>Require System Package"]
    bundled["BUNDLED:<br/>Build from Source"]
    vcpkg["VCPKG:<br/>Use vcpkg Manager"]
    conda["CONDA:<br/>Use Conda Packages"]
    
    cmake --> toolchain
    toolchain --> versions
    
    toolchain --> auto
    toolchain --> system
    toolchain --> bundled
    toolchain --> vcpkg
    toolchain --> conda
    
    style toolchain fill:#e1f5ff,stroke:#333,stroke-width:2px
```

The build system uses CMake with a sophisticated dependency resolution mechanism defined in [cpp/cmake_modules/ThirdpartyToolchain.cmake:249-363](). The `resolve_dependency()` macro supports multiple sourcing strategies:

- **AUTO**: Attempts to find system packages via `find_package()`, falls back to bundled build
- **SYSTEM**: Requires system-installed packages
- **BUNDLED**: Always builds dependencies from source using `ExternalProject`
- **CONDA**: Uses packages from active Conda environment
- **VCPKG**: Uses Microsoft's vcpkg package manager

Dependency versions are centralized in [cpp/thirdparty/versions.txt:1-179](), which defines 50+ third-party libraries including Boost, gRPC, Protobuf, AWS SDK, Azure SDK, compression libraries, and more.

**Sources**: [cpp/cmake_modules/ThirdpartyToolchain.cmake:1-1300](), [cpp/thirdparty/versions.txt:1-182](), [cpp/cmake_modules/DefineOptions.cmake:1-500]()

### Build Targets and Options

The build is controlled by CMake options defined in [cpp/cmake_modules/DefineOptions.cmake](). Major feature flags include:

| Category | Key Options |
|----------|-------------|
| **Components** | `ARROW_COMPUTE`, `ARROW_DATASET`, `ARROW_FLIGHT`, `ARROW_PARQUET`, `ARROW_ORC` |
| **Cloud Storage** | `ARROW_S3`, `ARROW_GCS`, `ARROW_AZURE` |
| **Build Type** | `ARROW_BUILD_SHARED`, `ARROW_BUILD_STATIC` |
| **Optional Features** | `ARROW_GANDIVA`, `ARROW_SUBSTRAIT`, `ARROW_CUDA` |

**Sources**: [cpp/cmake_modules/DefineOptions.cmake:18-500](), [cpp/CMakeLists.txt:234-280]()

## CI/CD and Release Infrastructure

### Task Definition System

```mermaid
graph TB
    subgraph "tasks.yml"
        groups["Task Groups<br/>wheel, test, verify-rc"]
        tasks["400+ Task Definitions<br/>Platform × Language × Config"]
    end
    
    subgraph "GitHub Actions"
        wheels["Wheel Builds<br/>manylinux, macOS, Windows"]
        tests["Test Matrix<br/>conda-python-3.10-3.14"]
        verify["Verify RC<br/>verify-rc-source-*"]
    end
    
    subgraph "Artifacts"
        pypi["PyPI Wheels<br/>pyarrow-*.whl"]
        cran["CRAN Binaries<br/>r-libarrow-*.zip"]
        maven["Maven JARs<br/>arrow-*.jar"]
        linux["Linux Packages<br/>apt/yum repos"]
    end
    
    tasks --> wheels
    tasks --> tests
    tasks --> verify
    
    wheels --> pypi
    verify --> cran
    verify --> maven
    verify --> linux
    
    style tasks fill:#ffe1e1,stroke:#333,stroke-width:2px
```

The [dev/tasks/tasks.yml:1-886]() file defines the complete CI/CD pipeline with 400+ parameterized tasks:

- **Wheel Tasks**: Build Python wheels for all platforms (`wheel-manylinux-*`, `wheel-macos-*`, `wheel-windows-*`)
- **Test Tasks**: Matrix of Python versions 3.10-3.14 with various dependency configurations
- **Verify RC Tasks**: Release candidate verification on Linux, macOS, Windows
- **Package Tasks**: Build Debian/Ubuntu APT packages and RedHat/CentOS YUM packages

**Sources**: [dev/tasks/tasks.yml:18-886](), [.env:52-110]()

### Release Verification Process

```mermaid
graph LR
    prepare["01-prepare.sh<br/>Tag RC, Update Versions"]
    verify["verify-release-candidate.sh<br/>Build & Test All Languages"]
    
    subgraph "Verification Steps"
        cpp_test["test_and_install_cpp()"]
        py_test["test_python()"]
        glib_test["test_glib()"]
        ruby_test["test_ruby()"]
        integration["test_integration()"]
    end
    
    subgraph "Binary Verification"
        apt_verify["verify-apt.sh<br/>Test APT Repos"]
        yum_verify["verify-yum.sh<br/>Test YUM Repos"]
        wheel_verify["Test Wheels"]
    end
    
    prepare --> verify
    verify --> cpp_test
    verify --> py_test
    verify --> glib_test
    verify --> ruby_test
    verify --> integration
    
    verify --> apt_verify
    verify --> yum_verify
    verify --> wheel_verify
```

Release verification is orchestrated by [dev/release/verify-release-candidate.sh:1-1000]() which:

1. Downloads source tarball and verifies GPG signatures
2. Builds C++ library with comprehensive feature flags
3. Tests Python, GLib, Ruby bindings
4. Runs cross-language integration tests
5. Verifies binary packages (APT, YUM, wheels)

The script supports both source (`tarball`) and development (`git`, `local`) verification modes.

**Sources**: [dev/release/verify-release-candidate.sh:1-1000](), [dev/release/verify-apt.sh:1-200](), [dev/release/verify-yum.sh:1-200]()

## Data Structures and Type System

### Core Data Representations

```mermaid
graph TB
    subgraph "Python API"
        pa_array["pa.array()<br/>pa.Array"]
        pa_chunked["pa.chunked_array()<br/>pa.ChunkedArray"]
        pa_table["pa.Table"]
        pa_batch["pa.RecordBatch"]
    end
    
    subgraph "Cython Wrappers"
        array_pxi["Array<br/>python/pyarrow/array.pxi"]
        table_pxi["ChunkedArray, Table<br/>python/pyarrow/table.pxi"]
        types_pxi["DataType, Schema<br/>python/pyarrow/types.pxi"]
    end
    
    subgraph "C++ Core"
        cpp_array["arrow::Array"]
        cpp_chunked["arrow::ChunkedArray"]
        cpp_table["arrow::Table"]
        cpp_type["arrow::DataType"]
    end
    
    pa_array --> array_pxi
    pa_chunked --> table_pxi
    pa_table --> table_pxi
    
    array_pxi --> cpp_array
    table_pxi --> cpp_chunked
    table_pxi --> cpp_table
    types_pxi --> cpp_type
    
    style cpp_array fill:#e1f5ff,stroke:#333,stroke-width:2px
```

The type system is defined by:

- **`arrow::DataType`**: Abstract base class for all types (int64, string, list, struct, etc.) [cpp/src/arrow/type.cc:380-500]()
- **`arrow::Array`**: Immutable sequence of values with a type [cpp/src/arrow/array/]()
- **`arrow::ChunkedArray`**: Collection of arrays of the same type [cpp/src/arrow/chunked_array.cc]()
- **`arrow::Table`**: Column-oriented table with named columns [cpp/src/arrow/table.cc]()

Python exposes these through Cython wrappers in [python/pyarrow/array.pxi:129-600]() and [python/pyarrow/table.pxi:24-1000]().

**Sources**: [python/pyarrow/array.pxi:1-600](), [python/pyarrow/table.pxi:1-1000](), [python/pyarrow/types.pxi:1-500](), [cpp/src/arrow/type.cc:380-390]()

## Cross-Language Interoperability

### C Data Interface

```mermaid
graph LR
    subgraph "Language A"
        export_a["__arrow_c_array__()<br/>Export to Capsule"]
    end
    
    subgraph "C Data Interface"
        schema["ArrowSchema<br/>Type Metadata"]
        array["ArrowArray<br/>Buffer Pointers"]
    end
    
    subgraph "Language B"
        import_b["_import_from_c_capsule()<br/>Import from Capsule"]
    end
    
    export_a --> schema
    export_a --> array
    
    schema --> import_b
    array --> import_b
    
    style schema fill:#ffe1e1,stroke:#333,stroke-width:2px
    style array fill:#ffe1e1,stroke:#333,stroke-width:2px
```

The C Data Interface enables zero-copy data sharing between Arrow implementations. Python's implementation in [python/pyarrow/types.pxi:120-158]() uses the `_as_c_pointer()` function to convert Python objects to raw C pointers, supporting:

- PyCapsule objects (used by the Arrow PyCapsule Protocol)
- Integer pointer values
- Float pointer values (legacy R compatibility)

Methods like `Array._import_from_c_capsule()` and `__arrow_c_array__()` implement the standardized protocol.

**Sources**: [python/pyarrow/types.pxi:120-158](), [python/pyarrow/array.pxi:256-280]()

### Integration Testing

Integration tests verify cross-language compatibility by having each language implementation:

1. Read JSON test files with schema and data definitions
2. Convert to Arrow IPC format
3. Verify other languages can read the IPC files correctly

The test orchestration uses the Archery tool defined in [dev/archery/]() with language-specific testers.

**Sources**: [dev/release/verify-release-candidate.sh:685-707]()

## Summary

The Apache Arrow repository implements a comprehensive cross-language platform for columnar data processing. The C++ library provides the core implementation, language bindings expose functionality to multiple ecosystems, and extensive build/CI infrastructure ensures quality across platforms. The monorepo structure enables coordinated development while the C Data Interface enables zero-copy interoperability between languages.

For more details on specific subsystems, see the child pages: [What is Apache Arrow](#1.1) for specification details, [Repository Structure](#1.2) for directory organization, and [Architecture and Key Systems](#1.3) for detailed architectural diagrams.

**Sources**: [cpp/CMakeLists.txt:1-280](), [dev/tasks/tasks.yml:1-886](), [python/pyarrow/array.pxi:1-600](), [cpp/cmake_modules/ThirdpartyToolchain.cmake:1-1300]()

---

