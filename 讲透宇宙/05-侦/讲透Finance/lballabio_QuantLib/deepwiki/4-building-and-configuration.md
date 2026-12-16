<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 4 Building and Configuration · fetched 2026-11-12 -->

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [QuantLib.sln](QuantLib.sln)
- [configure.ac](configure.ac)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



This document covers QuantLib's comprehensive build system architecture, which supports multiple build environments, platforms, and configuration options. The build infrastructure includes Autotools, CMake, and Visual Studio project systems, along with extensive CI/CD automation and configuration management.

For information about the testing framework integration, see [Testing Framework](#5). For documentation generation, see [Documentation System](#4).

## Build System Architecture

QuantLib supports three primary build systems to accommodate different development environments and platforms:

```mermaid
graph TD
    subgraph "Build Systems"
        AUTOTOOLS["Autotools Build System<br/>configure.ac, Makefile.am"]
        CMAKE["CMake Build System<br/>CMakeLists.txt"]
        MSVC["Visual Studio Projects<br/>.vcxproj, .vcxproj.filters"]
    end
    
    subgraph "Configuration Sources"
        CONFIGURE_AC["configure.ac<br/>Main Autotools config"]
        USERCONFIG["ql/userconfig.hpp<br/>Windows manual config"]
        CMAKELIST["CMakeLists.txt<br/>CMake options"]
        PRESETS["CMakePresets.json<br/>Platform presets"]
    end
    
    subgraph "Generated Configuration"
        CONFIG_HPP["ql/config.hpp<br/>Generated config header"]
        QLDEFINES["ql/qldefines.hpp<br/>Feature definitions"]
        VERSION["ql/version.hpp<br/>Version information"]
    end
    
    subgraph "Platform Support"
        LINUX["Linux/Unix<br/>Autotools + CMake"]
        WINDOWS["Windows<br/>CMake + MSVC"]
        MACOS["macOS<br/>Autotools + CMake"]
    end
    
    CONFIGURE_AC --> AUTOTOOLS
    USERCONFIG --> MSVC
    CMAKELIST --> CMAKE
    PRESETS --> CMAKE
    
    AUTOTOOLS --> CONFIG_HPP
    CMAKE --> CONFIG_HPP
    MSVC --> USERCONFIG
    
    CONFIG_HPP --> QLDEFINES
    CONFIG_HPP --> VERSION
    
    AUTOTOOLS --> LINUX
    CMAKE --> LINUX
    CMAKE --> WINDOWS
    MSVC --> WINDOWS
    AUTOTOOLS --> MACOS
    CMAKE --> MACOS
```

Sources: [configure.ac:1-576](), [CMakeLists.txt:1-287](), [ql/userconfig.hpp:1-165](), [CMakePresets.json:1-360]()

### Autotools Build System

The Autotools system is the primary build mechanism for Unix-like systems, configured through `configure.ac`. It provides extensive configuration options and automatic dependency detection:

```mermaid
graph LR
    subgraph "Autotools Flow"
        AUTOGEN["autogen.sh<br/>Generate build files"]
        CONFIGURE["configure<br/>Platform detection"]
        MAKE["make<br/>Compilation"]
        INSTALL["make install<br/>Installation"]
    end
    
    subgraph "Configuration Detection"
        BOOST_CHECK["QL_CHECK_BOOST<br/>Boost library detection"]
        CPP17_CHECK["QL_CHECK_CPP17<br/>C++17 support check"]
        OPENMP_CHECK["AC_OPENMP<br/>OpenMP detection"]
        THREAD_CHECK["Threading support<br/>Sessions/Observer pattern"]
    end
    
    subgraph "Generated Files"
        MAKEFILES["Makefile hierarchy<br/>Per-directory builds"]
        CONFIG_H["ql/config.hpp<br/>Feature definitions"]
        QUANTLIB_CONFIG["quantlib-config<br/>pkg-config script"]
    end
    
    AUTOGEN --> CONFIGURE
    CONFIGURE --> MAKE
    MAKE --> INSTALL
    
    CONFIGURE --> BOOST_CHECK
    CONFIGURE --> CPP17_CHECK
    CONFIGURE --> OPENMP_CHECK
    CONFIGURE --> THREAD_CHECK
    
    CONFIGURE --> MAKEFILES
    CONFIGURE --> CONFIG_H
    CONFIGURE --> QUANTLIB_CONFIG
```

Sources: [configure.ac:30-79](), [configure.ac:451-576]()

### CMake Build System

CMake provides cross-platform build support with modern tooling integration:

The CMake system supports extensive configuration through options and presets, as defined in the main `CMakeLists.txt`. Key configuration variables include build type selection, compiler options, and feature toggles:

| Option | Default | Description |
|--------|---------|-------------|
| `QL_BUILD_EXAMPLES` | ON | Build example programs |
| `QL_BUILD_TEST_SUITE` | ON | Build test suite |
| `QL_ENABLE_OPENMP` | OFF | Enable OpenMP support |
| `QL_USE_STD_CLASSES` | OFF | Use std library classes |
| `QL_TAGGED_LAYOUT` | MSVC only | Use layout tags in library names |

Sources: [CMakeLists.txt:42-72](), [CMakeLists.txt:227-245]()

## Configuration Options

QuantLib provides extensive configuration options to customize library behavior and feature sets. These options are managed differently across build systems:

### Feature Configuration Matrix

```mermaid
graph TD
    subgraph "Error Handling Options"
        ERROR_FUNC["QL_ERROR_FUNCTIONS<br/>Add function info to errors"]
        ERROR_LINES["QL_ERROR_LINES<br/>Add file/line info to errors"]
        TRACING["QL_ENABLE_TRACING<br/>Runtime tracing support"]
        SAFETY["QL_EXTRA_SAFETY_CHECKS<br/>Additional runtime checks"]
    end
    
    subgraph "Threading Options"
        SESSIONS["QL_ENABLE_SESSIONS<br/>Per-thread singletons"]
        THREAD_SAFE["QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN<br/>Thread-safe observers"]
        PARALLEL_TESTS["QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER<br/>Parallel test execution"]
    end
    
    subgraph "Library Integration"
        STD_ANY["QL_USE_STD_ANY<br/>std::any vs boost::any"]
        STD_OPTIONAL["QL_USE_STD_OPTIONAL<br/>std::optional vs boost::optional"]
        STD_PTR["QL_USE_STD_SHARED_PTR<br/>std::shared_ptr vs boost::shared_ptr"]
        INDEXED_COUPON["QL_USE_INDEXED_COUPON<br/>Indexed vs par coupons"]
    end
    
    subgraph "Advanced Features"
        HIGH_RES_DATE["QL_HIGH_RESOLUTION_DATE<br/>Microsecond date precision"]
        THROW_CYCLES["QL_THROW_IN_CYCLES<br/>Exception on notification cycles"]
        FASTER_LAZY["QL_FASTER_LAZY_OBJECTS<br/>Optimized lazy evaluation"]
        NULL_FUNCTIONS["QL_NULL_AS_FUNCTIONS<br/>Null as template functions"]
    end
```

Sources: [configure.ac:91-380](), [ql/userconfig.hpp:36-163](), [CMakeLists.txt:46-69]()

### Configuration Methods by Platform

The configuration approach varies by platform and build system:

**Linux/Unix (Autotools)**: Configuration options are passed as flags to the `configure` script, which generates `ql/config.hpp` with appropriate preprocessor definitions.

**Windows (Manual)**: Options are manually defined in `ql/userconfig.hpp` by uncommenting relevant `#define` statements.

**CMake (Cross-platform)**: Options are set as CMake variables, either via command line (`-DQL_OPTION=ON`) or through CMake presets.

Sources: [Docs/pages/config.docs:27-37](), [ql/userconfig.hpp:28-31]()

## Platform Support

### Multi-Platform Build Matrix

QuantLib's CI system validates builds across multiple platforms and configurations:

```mermaid
graph TB
    subgraph "Linux Builds"
        GCC_BUILDS["GCC 8-14<br/>Various Boost versions"]
        CLANG_BUILDS["Clang 7-20<br/>LLVM toolchain"]
        CPP_STANDARDS["C++17/20/23/26<br/>Language standard tests"]
    end
    
    subgraph "Windows Builds"
        MSVC2019["Visual Studio 2019<br/>Boost 1.77"]
        MSVC2022["Visual Studio 2022<br/>Boost 1.88"]
        PLATFORMS_WIN["x64 + Win32<br/>Multiple architectures"]
    end
    
    subgraph "macOS Builds"
        INTEL_MAC["macOS 13 (Intel)<br/>Autotools + CMake"]
        ARM_MAC["macOS 14 (Apple Silicon)<br/>Native ARM64 build"]
    end
    
    subgraph "Special Builds"
        UNITY["Unity Build<br/>Single compilation unit"]
        SANITIZERS["Address/Thread Sanitizers<br/>Memory safety validation"]
        STATIC_ANALYSIS["Clang-tidy + MSVC Analysis<br/>Code quality checks"]
    end
```

Sources: [.github/workflows/linux.yml:12-146](), [.github/workflows/msvc.yml:9-17](), [.github/workflows/macos.yml:9]()

### CMake Platform Presets

The `CMakePresets.json` file defines platform-specific build configurations:

**Linux Presets**: Support for both GCC and Clang compilers with Make and Ninja generators.
**Windows Presets**: MSVC and Clang-cl compiler support with architecture-specific configurations.
**macOS Presets**: Apple Silicon (ARM64) native build support.

Sources: [CMakePresets.json:45-94](), [CMakePresets.json:18-43]()

## CI/CD Integration

### GitHub Actions Workflow Architecture

```mermaid
graph TD
    subgraph "Primary Workflows"
        LINUX_CI["linux.yml<br/>Main Linux builds"]
        CMAKE_CI["cmake.yml<br/>CMake cross-platform"]
        MSVC_CI["msvc.yml<br/>Windows MSVC builds"]
        MACOS_CI["macos.yml<br/>macOS builds"]
    end
    
    subgraph "Extended Testing"
        FULL_MATRIX["linux-full-tests.yml<br/>Comprehensive compiler matrix"]
        NONDEFAULT["*-nondefault.yml<br/>Non-standard configurations"]
        SANITIZER["sanitizer.yml<br/>Memory safety testing"]
    end
    
    subgraph "Code Quality"
        TIDY["tidy.yml<br/>Clang-tidy fixes"]
        HEADERS["headers.yml<br/>Single header compilation"]
        FILELISTS["filelists.yml<br/>Build file validation"]
        COVERAGE["coveralls.yml<br/>Code coverage reporting"]
    end
    
    subgraph "Maintenance"
        COPYRIGHTS["copyrights.yml<br/>License updates"]
        GENERATED["generated-headers.yml<br/>Auto-generated file updates"]
        MISSPELL["misspell.yml<br/>Typo detection"]
    end
```

Sources: [.github/workflows/linux.yml:1-2](), [.github/workflows/cmake.yml:1-2](), [.github/workflows/tidy.yml:1-6]()

### Build Caching Strategy

The CI system implements sophisticated caching to optimize build times:

**ccache Integration**: Compiler cache used across Linux and macOS builds to reuse compiled objects.
**sccache Integration**: Windows equivalent providing similar compilation acceleration.
**Dependency Caching**: Boost libraries and other dependencies cached between workflow runs.

Sources: [.github/workflows/linux.yml:150-157](), [.github/workflows/cmake.yml:67-76]()

## Version Management

### Version Information Flow

```mermaid
graph LR
    subgraph "Version Sources"
        CONFIGURE_VERSION["configure.ac:2<br/>AC_INIT version"]
        CMAKE_VERSION["CMakeLists.txt:7-10<br/>QUANTLIB_VERSION_*"]
        VERSION_HPP["ql/version.hpp:34-37<br/>QL_VERSION macros"]
    end
    
    subgraph "Generated Artifacts"
        QUANTLIB_CONFIG["quantlib-config<br/>pkg-config script"]
        PC_FILE["quantlib.pc<br/>pkg-config metadata"]
        CONFIG_HPP["ql/config.hpp<br/>Runtime configuration"]
    end
    
    subgraph "Runtime Components"
        COMPILED_VERSION["compiledBoostVersion()<br/>Boost compatibility check"]
        VERSION_CHECK["Version consistency<br/>Library vs headers"]
    end
    
    CONFIGURE_VERSION --> QUANTLIB_CONFIG
    CMAKE_VERSION --> PC_FILE
    VERSION_HPP --> CONFIG_HPP
    
    CONFIG_HPP --> COMPILED_VERSION
    COMPILED_VERSION --> VERSION_CHECK
```

Sources: [configure.ac:2-4](), [CMakeLists.txt:7-16](), [ql/version.hpp:34-37](), [ql/version.cpp:38-41]()

The version management system ensures consistency across build systems and provides runtime validation. The `compiledBoostVersion()` function enables verification that client code uses compatible Boost versions with the compiled library.

Sources: [ql/version.cpp:38-41](), [test-suite/compiledboostversion.cpp:34-40](), [configure.ac:212-221](), [CMakeLists.txt:203-223]()

---

