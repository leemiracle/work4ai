<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · page 2 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build.md
- CMakeLists.txt
- CMakePresets.json
- CREDITS
- LICENSE
- Readme.md
- cmake-modules/FindDirectX.cmake
- cmake-modules/FindPkgMacros.cmake
- cmake-modules/FindZLIB.cmake
- code/AssetLib/COB/COBLoader.h
- code/AssetLib/COB/COBScene.h
- code/AssetLib/DXF/DXFHelper.h
- code/CMakeLists.txt
- code/Common/assbin_chunks.h
- code/res/assimp.rc
- contrib/zlib/CMakeLists.txt
- contrib/zlib/zconf.h.included
- doc/dox.h
- samples/SimpleOpenGL/CMakeLists.txt
- samples/SimpleOpenGL/Sample_SimpleOpenGL.c
- samples/SimpleTexturedDirectx11/CMakeLists.txt
- samples/SimpleTexturedOpenGL/CMakeLists.txt
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/SimpleTexturedOpenGL.vcproj
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp
- test/CMakeLists.txt
- test/models/COB/molecule_ascii.cob
- test/models/COB/ref/README.md
- test/models/COB/ref/screenshots/molecule_ascii_cob.png
- test/models/CSM/ref/README.md
- test/models/CSM/ref/screenshots/ThomasFechten_csm.gif
- test/models/NFF/ref/README.md
- test/unit/ImportExport/utCOBImportExport.cpp
- tools/assimp_cmd/CMakeLists.txt
- tools/assimp_view/CMakeLists.txt

</details>



This page documents the build system for the Assimp (Open Asset Import Library), explaining how to configure, build, and customize the library for different platforms and use cases. For information about installing the library after building it, see [Installation and Packaging](#2.1).

## Overview

Assimp uses CMake as its build system, which enables cross-platform build support with a unified configuration interface. The build system provides extensive customization options to tailor the library for different needs, from minimal builds to full-featured configurations.

```mermaid
flowchart TB
    subgraph "Build Configuration"
        CMake["CMake (min v3.22)"]
        Options["Configuration Options"]
        Platform["Platform-Specific Settings"]
        Compiler["Compiler-Specific Settings"]
    end

    subgraph "Dependencies"
        ExternalDeps["External Dependencies"]
        Bundled["Bundled Dependencies"]
        Zlib["zlib"]
        Draco["Draco (optional)"]
        RapidJSON["RapidJSON"]
        GoogleTest["GoogleTest"]
    end

    subgraph "Outputs"
        LibAssimp["Assimp Library"]
        Tools["Tools"]
        Samples["Samples"]
        Tests["Tests"]
        Docs["Documentation"]
    end

    CMake --> LibAssimp
    Options --> CMake
    Platform --> CMake
    Compiler --> CMake
    
    ExternalDeps --> CMake
    Bundled --> CMake
    
    Zlib --> LibAssimp
    Draco -.-> LibAssimp
    
    CMake --> Tools
    CMake --> Samples
    CMake --> Tests
    CMake --> Docs
    
    RapidJSON --> Tests
    GoogleTest --> Tests
```

Sources: [CMakeLists.txt:39-111]()

## Requirements

To build Assimp, you need:

- CMake 3.22 or higher [CMakeLists.txt:47]()
- A compatible C++ compiler with C++17 support [Build.md:7]()
  - GCC 7.0 or higher (recommended 7.3+)
  - MSVC 2015 or higher
  - Clang
  - MinGW 7.3 or higher [Build.md:44-46]()
- Dependencies:
  - zlib (optional, can be built from bundled sources) [Build.md:68]()
  - Optional: Draco for mesh compression [Build.md:84]()

Sources: [CMakeLists.txt:47](), [Build.md:7](), [Build.md:44-46](), [Build.md:68](), [Build.md:84]()

## Basic Build Instructions

### Build on Linux/macOS

```bash
mkdir build
cd build
cmake ..
cmake --build .
```

Sources: [Build.md:19-22]()

### Build on Windows with Visual Studio

```bash
mkdir build
cd build
cmake -G "Visual Studio 17 2022" -A x64 ..
cmake --build . --config Release
```

Sources: [Build.md:35-38]()

### Build Options Example

```bash
cmake -DBUILD_SHARED_LIBS=ON -DASSIMP_BUILD_TESTS=off -DASSIMP_BUILD_ASSIMP_TOOLS=ON ..
```

Sources: [Readme.md:28]()

## CMake Configuration Options

The build system offers many configuration options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | ON | Build as shared libraries (.so/.dll) instead of static (.a/.lib) |
| `ASSIMP_DOUBLE_PRECISION` | OFF | Use double precision for floating-point data |
| `ASSIMP_NO_EXPORT` | OFF | Disable Assimp's export functionality |
| `ASSIMP_BUILD_ASSIMP_TOOLS` | OFF | If the supplementary tools for Assimp are built in addition to the library. |
| `ASSIMP_BUILD_SAMPLES` | OFF | If the official samples are built as well (needs Glut). |
| `ASSIMP_BUILD_TESTS` | ON | If the test suite for Assimp is built in addition to the library. |
| `ASSIMP_INSTALL` | ON | Disable this if you want to use assimp as a submodule. |
| `ASSIMP_WARNINGS_AS_ERRORS` | ON | Treat all warnings as errors. |
| `ASSIMP_BUILD_DOCS` | OFF | Build documentation using Doxygen. OBSOLETE, see https://github.com/assimp/assimp-docs |
| `ASSIMP_INJECT_DEBUG_POSTFIX` | ON | Inject debug postfix in .a/.so/.lib/.dll lib names |
| `ASSIMP_BUILD_ZLIB` | OFF | Build our own zlib. |
| `ASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT` | ON | Build Assimp with (most) importers enabled. Currently, USD importer is not included. See ASSIMP_BUILD_USD_IMPORTER. |
| `ASSIMP_BUILD_ALL_EXPORTERS_BY_DEFAULT` | ON | Build Assimp with all exporters enabled. |

You can find more format-specific importer and exporter options in the CMake configuration. For example, `ASSIMP_BUILD_M3D_IMPORTER` and `ASSIMP_BUILD_USD_IMPORTER` are off by default [CMakeLists.txt:59-66]().

Sources: [CMakeLists.txt:59-66](), [CMakeLists.txt:120-180](), [Build.md:61-87]()

## Build Configuration Flow

```mermaid
flowchart TD
    CM["CMake Configure"]
    
    subgraph "Core Settings"
        BUILD_TYPE["Build Type (Debug/Release)"]
        SHARED["BUILD_SHARED_LIBS"]
        PRECISION["ASSIMP_DOUBLE_PRECISION"]
        EXPORT["ASSIMP_NO_EXPORT"]
    end
    
    subgraph "Components"
        TOOLS["ASSIMP_BUILD_ASSIMP_TOOLS"]
        SAMPLES["ASSIMP_BUILD_SAMPLES"]
        TESTS["ASSIMP_BUILD_TESTS"]
        DOCS["ASSIMP_BUILD_DOCS"]
    end
    
    subgraph "Formats"
        IMPORTERS["Format-specific importers"]
        EXPORTERS["Format-specific exporters"]
        ALL_IMP["ASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT"]
        ALL_EXP["ASSIMP_BUILD_ALL_EXPORTERS_BY_DEFAULT"]
    end
    
    subgraph "Dependencies"
        ZLIB["ASSIMP_BUILD_ZLIB"]
        DRACO["ASSIMP_BUILD_DRACO"]
    end
    
    CM --> BUILD_TYPE
    CM --> SHARED
    CM --> PRECISION
    CM --> EXPORT
    
    CM --> TOOLS
    CM --> SAMPLES
    CM --> TESTS
    CM --> DOCS
    
    CM --> ALL_IMP
    ALL_IMP --> IMPORTERS
    CM --> ALL_EXP
    ALL_EXP --> EXPORTERS
    
    CM --> ZLIB
    CM --> DRACO
    
    BUILD_TYPE --> BUILD
    SHARED --> BUILD
    PRECISION --> BUILD
    EXPORT --> BUILD
    TOOLS --> BUILD
    SAMPLES --> BUILD
    TESTS --> BUILD
    DOCS --> BUILD
    IMPORTERS --> BUILD
    EXPORTERS --> BUILD
    ZLIB --> BUILD
    DRACO --> BUILD
    
    BUILD["Build Process"]
```

Sources: [CMakeLists.txt:59-66](), [CMakeLists.txt:120-180](), [Build.md:61-87]()

## Platform-Specific Settings

### Windows

- MSVC-specific optimizations are enabled, such as multi-core compilation and larger object file support.
- Debug symbols configuration via `ASSIMP_INSTALL_PDB` [Build.md:82]().
- Static runtime linkage option via `USE_STATIC_CRT` [Build.md:83]().

### macOS/iOS

- Framework building support via `ASSIMP_BUILD_FRAMEWORK` [CMakeLists.txt:124-127]().
- iOS-specific settings, including bitcode embedding.

### Android

- JNI IOSystem support for Android via `ASSIMP_ANDROID_JNIIOSYSTEM` [CMakeLists.txt:136-139](). A warning is issued if this is enabled in a non-Android toolchain [code/CMakeLists.txt:48-51]().

Sources: [CMakeLists.txt:124-127](), [CMakeLists.txt:136-139](), [Build.md:82-83](), [code/CMakeLists.txt:48-51]()

## Compiler-Specific Settings

The build system applies compiler-specific settings automatically based on the detected compiler:

### Clang

- Unsafe buffer usage warning is enabled for memory safety [CMakeLists.txt:39-41]().

### MSVC

- Warnings are disabled for specific codes like `4131`, `4127`, `4244` in `contrib/zlib` [contrib/zlib/CMakeLists.txt:75]().
- Definitions for `_CRT_SECURE_NO_DEPRECATE` and `_CRT_NONSTDC_NO_DEPRECATE` are added [contrib/zlib/CMakeLists.txt:77-78]().
- For `assimp_cmd` and `assimp_viewer`, `_SCL_SECURE_NO_WARNINGS` and `_CRT_SECURE_NO_WARNINGS` are defined, and `UNICODE`/`_UNICODE` are removed [tools/assimp_view/CMakeLists.txt:95-98]().

### MinGW

- Special handling for resource files (`zlib1.rc`) is included for DLL resource information [contrib/zlib/CMakeLists.txt:183-197]().

Sources: [CMakeLists.txt:39-41](), [contrib/zlib/CMakeLists.txt:75-78](), [contrib/zlib/CMakeLists.txt:183-197](), [tools/assimp_view/CMakeLists.txt:95-98]()

## Dependencies Management

Assimp can handle dependencies in different ways:

```mermaid
flowchart LR
    subgraph "Dependency Sources"
        SYSTEM["System Libraries"]
        BUNDLED["Bundled Sources"]
        HUNTER["Hunter Package Manager"]
    end
    
    subgraph "Core Dependencies"
        ZLIB["zlib"]
        UNZIP["minizip/unzip"]
    end
    
    subgraph "Optional Dependencies"
        DRACO["Draco (glTF compression)"]
        RAPIDJSON["RapidJSON (tests)"]
        PUGIXML["pugiXML (tests/X3D)"]
        GTEST["Google Test (tests)"]
    end
    
    SYSTEM --> ZLIB
    BUNDLED --> ZLIB
    HUNTER --> ZLIB
    
    SYSTEM --> UNZIP
    BUNDLED --> UNZIP
    
    BUNDLED --> DRACO
    HUNTER --> DRACO
    
    BUNDLED --> RAPIDJSON
    HUNTER --> RAPIDJSON
    
    BUNDLED --> GTEST
    HUNTER --> GTEST
    
    BUILD_ZLIB["ASSIMP_BUILD_ZLIB"] --> ZLIB
    BUILD_MINIZIP["ASSIMP_BUILD_MINIZIP"] --> UNZIP
    BUILD_DRACO["ASSIMP_BUILD_DRACO"] --> DRACO
    
    ZLIB --> ASSIMP["Assimp Library"]
    UNZIP --> ASSIMP
    DRACO --> ASSIMP
    RAPIDJSON --> TESTS["Tests"]
    GTEST --> TESTS
    PUGIXML --> X3D["X3D Importer"]
```

### Hunter Package Manager

- `ASSIMP_HUNTER_ENABLED` option toggles the use of the Hunter package manager [CMakeLists.txt:102]().
- If enabled, it includes `cmake-modules/HunterGate.cmake` and defines `ASSIMP_USE_HUNTER` [CMakeLists.txt:104-111]().

### zlib Handling

- Can use system zlib if available.
- Can build from bundled sources if `ASSIMP_BUILD_ZLIB=ON` [Build.md:68]().
- The `contrib/zlib/CMakeLists.txt` defines how zlib is built, including assembly implementations for `ASM686` and `AMD64` [contrib/zlib/CMakeLists.txt:20-22]().

### Test Dependencies

- GoogleTest is used for the test suite [test/CMakeLists.txt:48]().
- `pugixml` is also included for tests [test/CMakeLists.txt:51]().

Sources: [CMakeLists.txt:102](), [CMakeLists.txt:104-111](), [Build.md:68](), [contrib/zlib/CMakeLists.txt:20-22](), [test/CMakeLists.txt:48](), [test/CMakeLists.txt:51]()

## Build Outputs

The build system generates various outputs depending on the configuration:

### Library Files

- Static libraries (.a/.lib) if `BUILD_SHARED_LIBS=OFF` [Build.md:62]().
- Shared libraries (.so/.dll/.dylib) if `BUILD_SHARED_LIBS=ON` [Build.md:62]().
- Debug versions with 'd' suffix if `ASSIMP_INJECT_DEBUG_POSTFIX=ON` [Build.md:81]().

### Output Directories

By default, build outputs are organized as follows:

- `<build_dir>/bin` - Executable binaries and DLLs
- `<build_dir>/lib` - Static libraries (.a/.lib)
- `<build_dir>/include` - Public headers

These can be customized through CMake variables.

Sources: [Build.md:62](), [Build.md:81]()

## Installation and Integration

### Installation

When `ASSIMP_INSTALL=ON` [CMakeLists.txt:165](), the build system generates installation targets that will:

1. Install library files to the lib directory (`ASSIMP_LIB_INSTALL_DIR`)
2. Install headers to the include directory (`ASSIMP_INCLUDE_INSTALL_DIR`)
3. Install tools to the bin directory (`ASSIMP_BIN_INSTALL_DIR`)
4. Install CMake configuration files for `find_package()` support

The installation paths can be customized through CMake variables. For details, see [Installation and Packaging](#2.1).

### Integration with Other Projects

Assimp can be integrated into other CMake projects in several ways:

1. Using `find_package()` with an installed Assimp.
2. As a submodule/subdirectory:
   ```cmake
   # Set ASSIMP_INSTALL=OFF to prevent installation
   add_subdirectory(path/to/assimp)
   target_link_libraries(your_target assimp)
   ```
3. Using Hunter package manager:
   ```cmake
   hunter_add_package(assimp)
   find_package(assimp CONFIG REQUIRED)
   target_link_libraries(your_target assimp::assimp)
   ```

Sources: [CMakeLists.txt:165](), [Build.md:75]()

## Package Generation

Assimp supports generating distributable packages via CPack:

- Set `ASSIMP_OPT_BUILD_PACKAGES=ON` to enable package generation [CMakeLists.txt:132-135]().
- Debian packages are supported with customizable metadata.
- Windows installer packages can be created using the scripts in the `packaging/windows-innosetup` directory. For details, see [Installation and Packaging](#2.1).

Sources: [CMakeLists.txt:132-135]()

## Tools and Supplementary Builds

Setting `ASSIMP_BUILD_ASSIMP_TOOLS=ON` [CMakeLists.txt:144]() enables building:

1. Assimp command-line tool (`assimp_cmd`) - for all platforms [tools/assimp_cmd/CMakeLists.txt:50]().
2. Assimp viewer (`assimp_viewer`) - Windows only, requires DirectX [tools/assimp_view/CMakeLists.txt:62]().

Setting `ASSIMP_BUILD_SAMPLES=ON` [CMakeLists.txt:148]() builds the sample applications, such as `SimpleTexturedOpenGL` [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:125]() and `SimpleOpenGL` [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:62]().

Setting `ASSIMP_BUILD_TESTS=ON` [CMakeLists.txt:154]() builds the test suite, which uses GoogleTest for validation [test/CMakeLists.txt:48]().

Setting `ASSIMP_BUILD_DOCS=ON` [CMakeLists.txt:180]() builds the documentation using Doxygen.

Sources: [CMakeLists.txt:144](), [CMakeLists.txt:148](), [CMakeLists.txt:154](), [CMakeLists.txt:180](), [tools/assimp_cmd/CMakeLists.txt:50](), [tools/assimp_view/CMakeLists.txt:62](), [samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp:125](), [samples/SimpleOpenGL/Sample_SimpleOpenGL.c:62](), [test/CMakeLists.txt:48]()

## Importer and Exporter Configuration

Assimp has a flexible system for enabling or disabling specific format importers and exporters:

### Importers

By default, all importers are enabled when `ASSIMP_BUILD_ALL_IMPORTERS_BY_DEFAULT=ON`.
Individual importers can be controlled with options like:
- `ASSIMP_BUILD_M3D_IMPORTER` [CMakeLists.txt:59]()
- `ASSIMP_BUILD_USD_IMPORTER` [CMakeLists.txt:66]()
- `ASSIMP_BUILD_VRML_IMPORTER` [CMakeLists.txt:72]()
- And so on for each supported format.

### Exporters

Similarly, exporters can be enabled/disabled with:
- `ASSIMP_BUILD_M3D_EXPORTER` [CMakeLists.txt:60]()
- And so on for each supported format.

Disabling unused importers/exporters can significantly reduce library size and build time.

Sources: [CMakeLists.txt:59-60](), [CMakeLists.txt:66](), [CMakeLists.txt:72]()

## Debugging and Testing Support

Several options help with debugging and testing:

- `ASSIMP_ASAN=ON` enables AddressSanitizer for memory error detection [CMakeLists.txt:173]().
- `ASSIMP_UBSAN=ON` enables UndefinedBehaviorSanitizer [CMakeLists.txt:177]().
- `ASSIMP_COVERALLS=ON` enables test coverage reporting [CMakeLists.txt:160]().
- `ASSIMP_WARNINGS_AS_ERRORS=ON` treats compiler warnings as errors [CMakeLists.txt:169]().
- The test suite is built if `ASSIMP_BUILD_TESTS=ON` [CMakeLists.txt:154](). For details, see [Testing Framework](#7.2).

Sources: [CMakeLists.txt:154](), [CMakeLists.txt:160](), [CMakeLists.txt:169](), [CMakeLists.txt:173](), [CMakeLists.txt:177]()

## Troubleshooting Common Build Issues

- Missing dependencies: Make sure zlib is available or enable `ASSIMP_BUILD_ZLIB` [Build.md:68]().
- Compiler errors: Check compiler version requirements [Build.md:7]().
- MinGW issues: Older versions (e.g., 5.1.0) may not support `-mbig_obj` flag, version 7.3.0 or later is recommended [Build.md:44-46]().

Sources: [Build.md:7](), [Build.md:44-46](), [Build.md:68]()

---

