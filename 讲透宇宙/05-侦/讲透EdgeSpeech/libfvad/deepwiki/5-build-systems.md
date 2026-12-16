<!-- source: DeepWiki mcp.deepwiki.com · repo dpirch/libfvad · page 5 Build Systems · fetched 2026-11-25 -->

# Build Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.am](src/Makefile.am)
- [src/signal_processing/resample_fractional.c](src/signal_processing/resample_fractional.c)
- [tests/data/wavtest.expect](tests/data/wavtest.expect)
- [tests/test_common.c](tests/test_common.c)
- [tests/wavtest.sh](tests/wavtest.sh)

</details>



This document covers the multiple build systems supported by libfvad and their configuration options. The library supports both Autotools and CMake build systems, with Autotools being the primary system used for releases and packaging.

For information about creating distribution packages, see [Packaging](#5.3). For details on running tests after building, see [Testing](#6).

## Overview

libfvad provides two complete build systems to accommodate different development environments and preferences:

| Build System | Primary Use | Key Features |
|--------------|-------------|--------------|
| **Autotools** | Release builds, packaging | Full feature set, shared/static libraries, pkg-config |
| **CMake** | Development, cross-platform | Simplified configuration, static library only |

Both build systems produce the same core library functionality but differ in their configuration options and output formats.

```mermaid
graph TD
    subgraph "Build Configuration"
        A[configure.ac] --> B["configure script"]
        C[CMakeLists.txt] --> D["CMake build files"]
        E[Makefile.am] --> F["Automake templates"]
    end
    
    subgraph "Build Targets"
        G["libfvad library"]
        H["fvadwav example"]
        I["unit tests"]
        J["integration tests"]
    end
    
    subgraph "Build Artifacts"
        K["libfvad.so/.a"]
        L["libfvad.pc"]
        M["fvadwav binary"]
        N["test executables"]
    end
    
    B --> G
    B --> H
    B --> I
    D --> G
    D --> H
    F --> G
    F --> H
    
    G --> K
    G --> L
    H --> M
    I --> N
    J --> N
```

Sources: [configure.ac:1-49](), [CMakeLists.txt:1-13](), [Makefile.am:1-17]()

## Autotools Build System

The Autotools build system is the primary build system for libfvad, providing comprehensive configuration options and generating both shared and static libraries.

### Configuration Process

The build process starts with `configure.ac` which defines the project metadata and build requirements:

```mermaid
graph TD
    A[configure.ac] --> B["AC_INIT libfvad 1.0"]
    A --> C["AC_PREREQ 2.60"]
    A --> D["AM_INIT_AUTOMAKE"]
    A --> E["AC_PROG_CC"]
    A --> F["C11 support check"]
    A --> G["LT_INIT"]
    A --> H["PKG_CHECK_MODULES sndfile"]
    
    B --> I["Project identification"]
    C --> J["Minimum autoconf version"]
    D --> K["Automake initialization"]
    E --> L["Compiler detection"]
    F --> M["Language standard validation"]
    G --> N["Libtool initialization"]
    H --> O["Optional dependency check"]
    
    I --> P["configure script generation"]
    J --> P
    K --> P
    L --> P
    M --> P
    N --> P
    O --> P
```

Sources: [configure.ac:1-20](), [configure.ac:23-31]()

### Library Structure

The Autotools build creates a dual-library structure to support both public API usage and internal testing:

| Library | Purpose | Symbol Export |
|---------|---------|---------------|
| `libfvad_int.la` | Internal library | All symbols exported |
| `libfvad.la` | Public library | Only `fvad_*` symbols |

The public library uses version info `0:0:0` and exports only symbols matching the regex `^fvad_` as defined in [src/Makefile.am:29]().

### Configuration Options

The Autotools build supports the following configuration options:

```mermaid
graph TD
    A["./configure"] --> B["--enable-examples"]
    A --> C["--prefix=PATH"]
    A --> D["CC=compiler"]
    A --> E["CFLAGS=flags"]
    
    B --> F["PKG_CHECK_MODULES sndfile"]
    B --> G["AM_CONDITIONAL BUILD_EXAMPLES"]
    C --> H["Installation prefix"]
    D --> I["Compiler selection"]
    E --> J["Compiler flags"]
    
    F --> K["libsndfile dependency"]
    G --> L["Conditional example build"]
    H --> M["Install directories"]
    I --> N["Build toolchain"]
    J --> O["Compilation options"]
```

Sources: [configure.ac:23-31](), [configure.ac:38-48]()

## CMake Build System

The CMake build system provides a simpler alternative configuration with cross-platform support:

### Project Configuration

The CMake configuration is minimal and focused on essential build requirements:

```mermaid
graph TD
    A[CMakeLists.txt] --> B["cmake_minimum_required 3.5"]
    A --> C["project libfvad VERSION 1.0.1"]
    A --> D["option ENABLE_EXAMPLES"]
    A --> E["include_directories include"]
    A --> F["add_subdirectory src"]
    A --> G["add_subdirectory examples"]
    
    B --> H["Minimum CMake version"]
    C --> I["Project metadata"]
    D --> J["Build option"]
    E --> K["Header path"]
    F --> L["Source compilation"]
    G --> M["Example compilation"]
    
    H --> N["Build system validation"]
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [CMakeLists.txt:1-13](), [src/CMakeLists.txt:1-32]()

### Library Target

The CMake build creates a single static library target with position-independent code:

| Property | Value |
|----------|-------|
| Target name | `fvad` |
| Library type | `STATIC` |
| PIC | Enabled |
| Include directories | `../include` |
| Install destination | `lib` |

Sources: [src/CMakeLists.txt:23-31]()

## Build Targets and Outputs

Both build systems produce similar outputs with some differences in library types and configuration:

### Core Library Components

The library source files are consistently defined across both build systems:

```mermaid
graph TD
    subgraph "Core Sources"
        A["fvad.c"]
        B["common.h"]
    end
    
    subgraph "VAD Components"
        C["vad/vad_core.c"]
        D["vad/vad_filterbank.c"]
        E["vad/vad_gmm.c"]
        F["vad/vad_sp.c"]
    end
    
    subgraph "Signal Processing"
        G["signal_processing/energy.c"]
        H["signal_processing/division_operations.c"]
        I["signal_processing/get_scaling_square.c"]
        J["signal_processing/resample_48khz.c"]
        K["signal_processing/resample_by_2_internal.c"]
        L["signal_processing/resample_fractional.c"]
        M["signal_processing/spl_inl.c"]
    end
    
    A --> N["libfvad library"]
    B --> N
    C --> N
    D --> N
    E --> N
    F --> N
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [src/Makefile.am:4-24](), [src/CMakeLists.txt:2-21]()

### Example Application

Both build systems support building the `fvadwav` example application when enabled:

| Build System | Configuration | Dependencies |
|--------------|---------------|--------------|
| Autotools | `--enable-examples` | `libsndfile` via pkg-config |
| CMake | `-DENABLE_EXAMPLES=ON` | `sndfile` target |

The example application links against both the libfvad library and libsndfile for audio file processing.

Sources: [configure.ac:23-31](), [CMakeLists.txt:4-10](), [examples/CMakeLists.txt:1-6]()

### Testing Integration

The build systems integrate with the testing infrastructure through make targets and test scripts:

```mermaid
graph TD
    A["make check"] --> B["unit test executables"]
    A --> C["tests/wavtest.sh"]
    
    B --> D["vad_core_unittest"]
    B --> E["signal_processing_unittest"]
    B --> F["vad_filterbank_unittest"]
    
    C --> G["../examples/fvadwav"]
    C --> H["tests/data/audio_tiny*.wav"]
    C --> I["tests/data/wavtest.expect"]
    
    D --> J["libfvad_int.la"]
    E --> J
    F --> J
    G --> K["libfvad.la"]
    
    H --> L["test audio files"]
    I --> M["expected results"]
    L --> N["integration test validation"]
    M --> N
```

Sources: [tests/wavtest.sh:1-29](), [tests/test_common.c:31-35]()

## Configuration Validation

Both build systems include validation steps to ensure proper build environment setup:

### Autotools Validation

The Autotools system performs comprehensive environment validation:

1. **C11 Support Check**: Validates compiler C11 capability using `_Static_assert`
2. **Dependency Resolution**: Checks for libsndfile when examples are enabled
3. **Tool Availability**: Verifies autoconf, automake, and libtool presence

Sources: [configure.ac:13-18](), [configure.ac:27-29]()

### CMake Validation

The CMake system performs basic validation:

1. **Minimum Version**: Requires CMake 3.5 or higher
2. **Compiler Detection**: Automatic C compiler detection
3. **Target Dependencies**: Validates target link dependencies

Sources: [CMakeLists.txt:1](), [src/CMakeLists.txt:1]()

---

