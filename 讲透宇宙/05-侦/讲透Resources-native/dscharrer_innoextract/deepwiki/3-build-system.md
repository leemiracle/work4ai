<!-- source: DeepWiki mcp.deepwiki.com · repo dscharrer/innoextract · page 3 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BuildType.cmake](cmake/BuildType.cmake)
- [cmake/CompileCheck.cmake](cmake/CompileCheck.cmake)
- [src/configure.hpp.in](src/configure.hpp.in)
- [src/stream/lzma.cpp](src/stream/lzma.cpp)
- [src/util/endian.hpp](src/util/endian.hpp)

</details>



This document covers the CMake-based build system used by innoextract, including configuration options, dependency management, build targets, and development tools integration. The build system provides cross-platform support and flexible configuration for different use cases from development to production builds.

For information about the core processing components that the build system compiles, see [Core Processing Engine](#4). For details about the command-line interface executable that is produced, see [Command Line Interface](#2).

## Build System Architecture

The innoextract build system is implemented using CMake with a modular architecture that separates concerns into specialized helper modules. The system supports multiple platforms, build configurations, and optional features through a comprehensive configuration system.

```mermaid
graph TB
    subgraph "Main Configuration"
        CMAKE_MAIN[CMakeLists.txt]
        VERSION_FILE[VERSION]
        CONFIGURE_IN[src/configure.hpp.in]
    end
    
    subgraph "CMake Modules"
        BUILD_TYPE[cmake/BuildType.cmake]
        COMPILE_CHECK[cmake/CompileCheck.cmake]
        CXX_VERSION[cmake/CXXVersionCheck.cmake]
        USE_STATIC[cmake/UseStaticLibs.cmake]
        STYLE_CHECK[cmake/StyleCheck.cmake]
        DOXYGEN_MOD[cmake/Doxygen.cmake]
        PRINT_CONFIG[cmake/PrintConfiguration.cmake]
        VERSION_STRING[cmake/VersionString.cmake]
    end
    
    subgraph "Build Outputs"
        INNO_EXE[innoextract executable]
        UNITTEST_EXE[unittest executable]
        MANPAGE[innoextract.1 manpage]
        DOCS[Doxygen documentation]
    end
    
    subgraph "Generated Files"
        CONFIGURE_HPP[configure.hpp]
        RELEASE_CPP[release.cpp]
        VERSION_MAN[innoextract.1]
    end
    
    CMAKE_MAIN --> BUILD_TYPE
    CMAKE_MAIN --> COMPILE_CHECK
    CMAKE_MAIN --> CXX_VERSION
    CMAKE_MAIN --> USE_STATIC
    CMAKE_MAIN --> STYLE_CHECK
    CMAKE_MAIN --> DOXYGEN_MOD
    CMAKE_MAIN --> PRINT_CONFIG
    CMAKE_MAIN --> VERSION_STRING
    
    VERSION_FILE --> CMAKE_MAIN
    CONFIGURE_IN --> CONFIGURE_HPP
    
    CMAKE_MAIN --> INNO_EXE
    CMAKE_MAIN --> UNITTEST_EXE
    CMAKE_MAIN --> MANPAGE
    DOXYGEN_MOD --> DOCS
    
    CMAKE_MAIN --> CONFIGURE_HPP
    VERSION_STRING --> RELEASE_CPP
    VERSION_STRING --> VERSION_MAN
```

Sources: [CMakeLists.txt:1-640](), [cmake/BuildType.cmake:1-443](), [cmake/CompileCheck.cmake:1-194]()

## Configuration Options and Feature Control

The build system provides extensive configuration through CMake options that control features, dependencies, and build behavior. These options are defined using a custom `suboption` macro that provides intelligent defaults based on build context.

### Core Feature Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TESTS` | `OFF` (ON for CI/dev) | Build unit test executable |
| `BUILD_DECRYPTION` | `ON` | Include decryption support |
| `USE_LZMA` | `ON` | Enable LZMA decompression |
| `DEVELOPER` | `OFF` | Enable developer-friendly settings |
| `CONTINUOUS_INTEGRATION` | `OFF` | Enable CI-specific configurations |

### Static Linking Control

The system provides granular control over static vs dynamic linking:

```mermaid
graph LR
    subgraph "Static Linking Options"
        USE_STATIC[USE_STATIC_LIBS]
        LZMA_STATIC[LZMA_USE_STATIC_LIBS]
        ZLIB_STATIC[ZLIB_USE_STATIC_LIBS]
        BZIP2_STATIC[BZip2_USE_STATIC_LIBS]
        BOOST_STATIC[Boost_USE_STATIC_LIBS]
        ICONV_STATIC[iconv_USE_STATIC_LIBS]
    end
    
    USE_STATIC --> LZMA_STATIC
    USE_STATIC --> ZLIB_STATIC
    USE_STATIC --> BZIP2_STATIC
    USE_STATIC --> BOOST_STATIC
    USE_STATIC --> ICONV_STATIC
```

Sources: [CMakeLists.txt:80-89]()

### Build Configuration Detection

The system automatically detects platform capabilities and configures features accordingly:

```mermaid
graph TD
    subgraph "Platform Detection"
        WIN32_CHECK[WIN32 platform check]
        GLIBC_CHECK[GLIBC feature detection]
        MACOS_CHECK[macOS platform check]
    end
    
    subgraph "Feature Detection"
        SYMBOL_CHECK[CheckSymbolExists]
        BUILTIN_CHECK[check_builtin functions]
        CXX11_CHECK[C++11 feature detection]
    end
    
    subgraph "Generated Config"
        CONFIGURE_HPP_OUT[configure.hpp]
        FEATURE_DEFINES[Feature #defines]
    end
    
    WIN32_CHECK --> SYMBOL_CHECK
    GLIBC_CHECK --> SYMBOL_CHECK
    MACOS_CHECK --> SYMBOL_CHECK
    
    SYMBOL_CHECK --> BUILTIN_CHECK
    BUILTIN_CHECK --> CXX11_CHECK
    
    CXX11_CHECK --> CONFIGURE_HPP_OUT
    CONFIGURE_HPP_OUT --> FEATURE_DEFINES
```

Sources: [CMakeLists.txt:282-344](), [src/configure.hpp.in:1-50]()

## Compiler and Linker Configuration

The build system includes sophisticated compiler and linker configuration through the `BuildType.cmake` module, with support for multiple toolchains and optimization strategies.

### Compiler Flag Management

The system uses helper functions `add_cxxflag` and `add_ldflag` to safely test and apply compiler flags:

```mermaid
graph TB
    subgraph "Flag Testing Pipeline"
        CHECK_COMPILE[check_compile function]
        CHECK_FLAG[check_flag wrapper]
        ADD_CXXFLAG[add_cxxflag macro]
        ADD_LDFLAG[add_ldflag macro]
    end
    
    subgraph "Flag Categories"
        WARNING_FLAGS[Warning flags -Wall -Wextra etc]
        OPTIMIZATION_FLAGS[Optimization flags -O2 -flto etc]
        DEBUG_FLAGS[Debug flags -g3 -fsanitize etc]
        PLATFORM_FLAGS[Platform-specific flags]
    end
    
    CHECK_COMPILE --> CHECK_FLAG
    CHECK_FLAG --> ADD_CXXFLAG
    CHECK_FLAG --> ADD_LDFLAG
    
    ADD_CXXFLAG --> WARNING_FLAGS
    ADD_CXXFLAG --> OPTIMIZATION_FLAGS
    ADD_CXXFLAG --> DEBUG_FLAGS
    ADD_CXXFLAG --> PLATFORM_FLAGS
```

### Linker Selection

The build system includes intelligent linker selection with fallback logic:

| Linker | Conditions | Priority |
|--------|------------|----------|
| `mold` | Available, not ancient version | 1 |
| `lld` | Available, LLVM-compatible for LTO | 2 |
| `gold` | Available | 3 |
| `bfd` | Explicitly requested | 4 |

Sources: [cmake/BuildType.cmake:142-196](), [cmake/CompileCheck.cmake:24-194]()

## Dependency Management System

The build system manages both required and optional dependencies with sophisticated fallback mechanisms and static linking support.

### Required Dependencies

```mermaid
graph LR
    subgraph "Core Dependencies"
        BOOST[Boost Libraries]
        BOOST_COMPONENTS[iostreams filesystem date_time system program_options]
    end
    
    subgraph "Optional Dependencies"
        LZMA_LIB[LZMA Library]
        ZLIB_LIB[ZLIB Library]
        BZIP2_LIB[BZip2 Library]
        ICONV_LIB[iconv Library]
    end
    
    BOOST --> BOOST_COMPONENTS
    BOOST_COMPONENTS --> ZLIB_LIB
    BOOST_COMPONENTS --> BZIP2_LIB
    
    LZMA_LIB -.-> |optional| BOOST
    ICONV_LIB -.-> |optional| BOOST
```

### Dependency Resolution Logic

The system includes complex logic for resolving dependencies, particularly for compression libraries that may be provided by Boost or system packages:

```mermaid
flowchart TD
    START[Dependency Resolution Start]
    
    subgraph "Boost Integration Check"
        HAS_STATIC[Boost_HAS_STATIC_LIBS?]
        TRY_BOOST[Try Boost::zlib Boost::bzip2]
        BOOST_FOUND{Boost lib found?}
    end
    
    subgraph "System Package Check"
        FIND_PKG[find_package ZLIB BZip2]
        PKG_FOUND{System package found?}
    end
    
    subgraph "Static Linking"
        USE_STATIC_CHECK[use_static_libs]
        RESTORE_STATIC[use_static_libs_restore]
    end
    
    START --> HAS_STATIC
    HAS_STATIC --> |yes| USE_STATIC_CHECK
    USE_STATIC_CHECK --> TRY_BOOST
    TRY_BOOST --> BOOST_FOUND
    BOOST_FOUND --> |yes| RESTORE_STATIC
    BOOST_FOUND --> |no| FIND_PKG
    FIND_PKG --> PKG_FOUND
    PKG_FOUND --> |yes| RESTORE_STATIC
    RESTORE_STATIC --> START
```

Sources: [CMakeLists.txt:176-223](), [CMakeLists.txt:164-174]()

## Build Targets and Source Management

The build system defines multiple targets with conditional source inclusion based on feature availability.

### Primary Build Targets

| Target | Description | Conditional Build |
|--------|-------------|-------------------|
| `innoextract` | Main executable | Always built |
| `unittest` | Unit test executable | `BUILD_TESTS=ON` |
| `manpage` | Manual page generation | Always built |
| `style` | Code style checking | Always available |
| `doc` | Doxygen documentation | Always available |

### Conditional Source Compilation

The system uses a sophisticated source filtering mechanism through the `filter_list` function:

```mermaid
graph TB
    subgraph "Source Definitions"
        INNOEXTRACT_SOURCES[INNOEXTRACT_SOURCES list]
        UNITTEST_SOURCES[UNITTEST_SOURCES list]
        CONDITIONS[Conditional flags if DEBUG if INNOEXTRACT_HAVE_LZMA etc]
    end
    
    subgraph "Filtering Process"
        FILTER_LIST[filter_list function]
        ALL_INNO_SOURCES[ALL_INNOEXTRACT_SOURCES]
        ALL_UNIT_SOURCES[ALL_UNITTEST_SOURCES]
    end
    
    subgraph "Build Targets"
        INNO_TARGET[innoextract target]
        UNIT_TARGET[unittest target]
    end
    
    INNOEXTRACT_SOURCES --> FILTER_LIST
    UNITTEST_SOURCES --> FILTER_LIST
    CONDITIONS --> FILTER_LIST
    
    FILTER_LIST --> ALL_INNO_SOURCES
    FILTER_LIST --> ALL_UNIT_SOURCES
    
    ALL_INNO_SOURCES --> INNO_TARGET
    ALL_UNIT_SOURCES --> UNIT_TARGET
```

Sources: [CMakeLists.txt:355-502](), [CMakeLists.txt:525-532](), [CMakeLists.txt:536-574]()

## Development Tools Integration

The build system integrates multiple development tools for code quality, documentation, and testing.

### Code Quality Tools

```mermaid
graph LR
    subgraph "Style Checking"
        STYLE_CHECK_TARGET[style target]
        STYLE_CHECK_CMAKE[StyleCheck.cmake]
        SOURCE_GROUPS[CreateSourceGroups.cmake]
    end
    
    subgraph "Documentation"
        DOXYGEN_TARGET[doc target]
        DOXYGEN_CMAKE[Doxygen.cmake]
        DOXYFILE_IN[doc/Doxyfile.in]
    end
    
    subgraph "Testing"
        TEST_TARGET[check target]
        CTEST_INTEGRATION[enable_testing]
        RUN_TARGET[RUN_TARGET wrapper]
    end
    
    STYLE_CHECK_CMAKE --> STYLE_CHECK_TARGET
    SOURCE_GROUPS --> STYLE_CHECK_TARGET
    
    DOXYGEN_CMAKE --> DOXYGEN_TARGET
    DOXYFILE_IN --> DOXYGEN_TARGET
    
    CTEST_INTEGRATION --> TEST_TARGET
    RUN_TARGET --> TEST_TARGET
```

### Configuration Summary

The build system provides comprehensive configuration reporting through the `PrintConfiguration.cmake` module:

```mermaid
graph TD
    subgraph "Configuration Reporting"
        BUILD_TYPE_MSG[Build type message]
        FEATURE_STATUS[Feature status reporting]
        TIME_PRECISION[File time precision]
        CHARSET_CONV[Charset conversion method]
    end
    
    subgraph "Reported Features"
        DECRYPTION_STATUS[Decryption support status]
        LZMA_STATUS[LZMA decompression status]
        CONV_METHOD[iconv/Win32/builtin conversion]
        TIME_METHOD[nanoseconds/microseconds/seconds]
    end
    
    BUILD_TYPE_MSG --> FEATURE_STATUS
    FEATURE_STATUS --> DECRYPTION_STATUS
    FEATURE_STATUS --> LZMA_STATUS
    DECRYPTION_STATUS --> TIME_PRECISION
    LZMA_STATUS --> CHARSET_CONV
    TIME_PRECISION --> TIME_METHOD
    CHARSET_CONV --> CONV_METHOD
```

Sources: [CMakeLists.txt:579-582](), [CMakeLists.txt:586-618]()

---

