<!-- source: DeepWiki mcp.deepwiki.com · repo LibreDWG/libredwg · page 5 Development and Build System · fetched 2026-11-16 -->

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [HACKING](HACKING)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [examples/Makefile.am](examples/Makefile.am)
- [programs/Makefile.am](programs/Makefile.am)
- [src/Makefile.am](src/Makefile.am)
- [src/cmakeconfig.h.in](src/cmakeconfig.h.in)
- [src/config.h.in](src/config.h.in)
- [src/decode2.c](src/decode2.c)
- [src/encode2.c](src/encode2.c)
- [test/unit-testing/CMakeLists.txt](test/unit-testing/CMakeLists.txt)

</details>



This page provides a detailed overview of the LibreDWG development and build system. It covers how to configure, build, and test the library, as well as the continuous integration setup that ensures code quality. For information about the architectural components of the library itself, see [Core Architecture](#2).

## Build System Overview

LibreDWG employs dual build systems to maximize platform compatibility and developer flexibility: a primary GNU Autotools-based system and an alternative CMake-based system. This approach allows developers to choose the most suitable build system for their platform and preferences.

```mermaid
flowchart TD
    subgraph "LibreDWG_Source_Code"
        src["Source Files (.c/.h)"]
        includes["Header Files (include/)"]
        tests["Test Files (test/)"]
        programs["Programs (programs/)"]
        examples["Examples (examples/)"]
    end
    
    subgraph "Build_Systems"
        autotools["GNU Autotools (configure.ac)"]
        cmake["CMake (CMakeLists.txt)"]
    end
    
    subgraph "Build_Outputs"
        lib["libredwg.la / .so / .dll"]
        binaries["dwgread / dwgwrite / etc"]
        testexec["bits_test / decode_test / etc"]
    end
    
    src --> autotools
    src --> cmake
    includes --> autotools
    includes --> cmake
    tests --> autotools
    tests --> cmake
    programs --> autotools
    programs --> cmake
    examples --> autotools
    examples --> cmake
    
    autotools --> lib
    autotools --> binaries
    autotools --> testexec
    
    cmake --> lib
    cmake --> binaries
    cmake --> testexec
```

Sources: [configure.ac:1-15](), [Makefile.am:1-22](), [CMakeLists.txt:1-10]()

## Autotools Build System

The Autotools build system is the primary build mechanism for LibreDWG, providing robust configuration options and platform compatibility.

### Prerequisites

To build LibreDWG with Autotools, you need:

- C compiler (gcc, clang, or tinycc) [HACKING:19-22]()
- GNU Autotools (autoconf, automake, libtool) [HACKING:8-11]()
- pkg-config [configure.ac:67]()
- Optional dependencies:
  - SWIG and Python/Perl (for bindings) [Makefile.am:23-27]()
  - libpcre2 (for `dwggrep`) [configure.ac:94-111]()
  - libps (for `dwg2ps`) [configure.ac:89-91]()
  - libxml2 (for test/xmlsuite) [configure.ac:114-127]()
  - mimalloc (optional allocator) [configure.ac:142-143]()

### Basic Build Process

```mermaid
flowchart LR
    autogen["./autogen.sh"] --> configure["./configure"]
    configure --> make["make"]
    make --> makecheck["make check"]
    makecheck --> makeinstall["make install"]
```

The general build process follows these steps:

1. Run `./autogen.sh` to generate the `configure` script [HACKING:8-12]().
2. Run `./configure` with desired options [configure.ac:11-15]().
3. Run `make` to build `libredwg.la` [src/Makefile.am:20]().
4. Run `make check` to execute the test suite [Makefile.am:192]().
5. Run `make install` to install headers like `dwg.h` and `dwg_api.h` [Makefile.am:39-41]().

Sources: [Makefile.am:1-50](), [configure.ac:1-100](), [HACKING:1-30]()

### Configuration Options

For details, see [Build Configuration](#5.1).

LibreDWG provides numerous configuration options via `configure.ac`:

| Option | Description | File Reference |
|--------|-------------|----------------|
| `--enable-release` | Build in release mode | [Makefile.am:33]() |
| `--disable-write` | Disable encoding support | [src/Makefile.am:64]() |
| `--disable-json` | Disable JSON/GeoJSON | [src/Makefile.am:58-62]() |
| `--disable-bindings` | Disable SWIG bindings | [Makefile.am:24]() |
| `--with-mimalloc` | Use mimalloc allocator | [configure.ac:142]() |

Sources: [configure.ac:378-562](), [src/Makefile.am:52-80]()

## CMake Build System

The CMake build system provides an alternative way to build LibreDWG, which is particularly useful for Windows development (MSVC) and cross-compilation scenarios.

### Basic Build Process

```mermaid
flowchart LR
    cmakecfg["cmake ."] --> cmakebuild["cmake --build ."]
    cmakebuild --> test["ctest ."]
    test --> install["cmake --install ."]
```

Sources: [CMakeLists.txt:1-40]()

### CMake Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `LIBREDWG_LIBONLY` | Build only the library | OFF [CMakeLists.txt:39]() |
| `LIBREDWG_DISABLE_WRITE` | Disable write support | OFF [CMakeLists.txt:40]() |
| `LIBREDWG_DISABLE_JSON` | Disable JSON support | OFF [CMakeLists.txt:45]() |
| `ENABLE_MIMALLOC` | Use mimalloc allocator | OFF [CMakeLists.txt:6]() |
| `DXF_PRECISION` | DXF output precision | 16 [CMakeLists.txt:54]() |

Sources: [CMakeLists.txt:3-60]()

## Build System Components

The build system is organized into several key components:

```mermaid
flowchart TB
    subgraph "Top_Level"
        configure["configure.ac"]
        makefile["Makefile.am"]
        cmake["CMakeLists.txt"]
    end

    subgraph "Component_Makefiles"
        srcmake["src/Makefile.am"]
        progmake["programs/Makefile.am"]
        exmake["examples/Makefile.am"]
    end

    subgraph "Code_Generation"
        gendyn["gen-dynapi.pl"]
        gperf["dxfclasses.in / objects.in"]
    end

    configure --> makefile
    makefile --> srcmake
    makefile --> progmake
    makefile --> exmake
    
    srcmake --> gendyn
    srcmake --> gperf
```

Sources: [Makefile.am:22-32](), [src/Makefile.am:1-19]()

### Source Directory Structure

| Directory | Purpose | Makefile |
|-----------|---------|----------|
| `src/` | Core library source code | [src/Makefile.am]() |
| `programs/` | Command-line tools (dwgread, etc.) | [programs/Makefile.am]() |
| `examples/` | Example code and `dwgadd` | [examples/Makefile.am]() |
| `test/unit-testing/` | Unit tests | [test/unit-testing/CMakeLists.txt]() |

Sources: [Makefile.am:22-32]()

## Continuous Integration

LibreDWG uses GitHub Actions and other CI services to ensure code quality across multiple platforms. For details, see [Continuous Integration](#5.2).

### CI Pipelines
- **GitHub Actions**: Linux, macOS, and Windows (MinGW/MSVC) builds.
- **Fuzzing**: Integration with OSS-Fuzz via `llvmfuzz.c` [examples/Makefile.am:52-71]().
- **Static Analysis**: CodeQL and `cppcheck` [src/Makefile.am:188-191]().

Sources: [Makefile.am:193-210](), [examples/Makefile.am:49-72]()

## Testing Framework

LibreDWG includes a comprehensive testing framework. For details, see [Testing Framework](#6).

### Test Categories
- **Unit Tests**: Found in `test/unit-testing/`, covering `bits_test`, `decode_test`, `dynapi_test`, etc. [test/unit-testing/CMakeLists.txt:13-90]().
- **Integration Tests**: `alive.test` ensures programs can load files without crashing [programs/Makefile.am:89]().
- **Format Conversion**: `dxf.test`, `json.test`, and `svg.test` verify output correctness [programs/Makefile.am:91-99]().

Sources: [test/unit-testing/CMakeLists.txt:1-105](), [programs/Makefile.am:89-100]()

## Development Tools and Helpers

The build system includes targets for code generation and maintenance:

- **Dynamic API**: `make regen-dynapi` runs `gen-dynapi.pl` to update `dynapi.c` [Makefile.am:142-144]().
- **Gperf Hash Tables**: `make regen-gperf` processes `dxfclasses.in` and `objects.in` [src/Makefile.am:157-171]().
- **Code Formatting**: `build-aux/clang-format-all.sh` applies consistent styling [HACKING:30-38]().
- **Reverse Engineering**: `make unknown` and `regen-unknown` help map bitstream data [Makefile.am:113-140]().

Sources: [Makefile.am:142-175](), [src/Makefile.am:154-171](), [HACKING:30-38]()

## Library Versioning

LibreDWG follows semantic versioning [HACKING:43-60](). Shared library versioning is managed via `LIBREDWG_SO_VERSION` in `configure.ac` [configure.ac:40-43]().

- **Major**: Breaking API changes.
- **Minor**: New features and bugfixes.
- **Patch**: Backwards-compatible bug fixes.

Sources: [configure.ac:40-43](), [HACKING:43-67]()

---

