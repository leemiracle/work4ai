<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [vendor/CMakeLists.txt](vendor/CMakeLists.txt)

</details>



This guide provides essential information for developers who want to contribute to ZenKit or integrate it into their build systems. It covers the build infrastructure, testing framework, continuous integration pipeline, and development workflows. For installation and usage instructions, see [Installation and Building](#1.1). For API-level documentation, refer to the [API Reference](#6) section.

Child pages provide detailed documentation for specific topics:
- [Build System](#5.1) - CMake configuration, options, and dependency management
- [Testing](#5.2) - Test suite structure and writing tests
- [CI/CD Pipeline](#5.3) - Continuous integration and multi-platform builds

## Project Structure

ZenKit follows a standard C++ library layout with CMake-based build configuration:

```
ZenKit/
├── CMakeLists.txt          # Root build configuration
├── include/                # Public API headers
│   ├── phoenix/            # Legacy phoenix API compatibility
│   └── zenkit/             # Modern ZenKit API
├── src/                    # Implementation files
│   ├── world/              # World format implementations
│   ├── vobs/               # VOB implementations
│   ├── archive/            # Archive format parsers
│   └── addon/              # Helper utilities
├── tests/                  # Test suite
├── examples/               # Example programs
├── vendor/                 # Third-party dependencies
│   └── CMakeLists.txt      # Dependency management
└── .github/                # CI/CD workflows
    └── workflows/
        ├── build.yml       # Multi-platform build
        └── lint.yml        # Code formatting checks
```

**Sources:** [CMakeLists.txt:1-174](), project directory structure

## Development Workflow Overview

```mermaid
graph TB
    subgraph "Local Development"
        Clone["Clone Repository<br/>(git clone)"]
        Config["Configure Build<br/>(cmake -B build)"]
        Build["Compile<br/>(cmake --build build)"]
        Test["Run Tests<br/>(ctest)"]
        Format["Check Format<br/>(clang-format)"]
    end
    
    subgraph "Contribution"
        Branch["Create Branch"]
        Commit["Commit Changes"]
        Push["Push to Fork"]
        PR["Open Pull Request"]
    end
    
    subgraph "Automated Checks"
        CI_Build["CI Build<br/>(Linux/macOS/Windows)"]
        CI_Lint["Lint Check<br/>(clang-format)"]
        CI_Test["Test Execution<br/>(ctest)"]
    end
    
    Clone --> Config
    Config --> Build
    Build --> Test
    Test --> Format
    
    Format --> Branch
    Branch --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> CI_Build
    PR --> CI_Lint
    CI_Build --> CI_Test
    
    CI_Lint -.->|passes| Merge["Merge to main"]
    CI_Test -.->|passes| Merge
```

**Sources:** [.github/workflows/build.yml:1-70](), [.github/workflows/lint.yml:1-20]()

## Build System Architecture

The build system is implemented using CMake with a modular structure that supports multiple configurations and platforms.

### Build Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Phase"
        CMake["CMakeLists.txt<br/>Project: ZenKit 1.3.0<br/>C++ Standard: 20"]
        Options["Build Options<br/>ZK_BUILD_SHARED<br/>ZK_BUILD_TESTS<br/>ZK_BUILD_EXAMPLES<br/>ZK_ENABLE_MMAP<br/>ZK_ENABLE_ZIPPED_VDF<br/>ZK_ENABLE_ASAN"]
        PlatformCheck["Platform Detection<br/>bs_check_posix_mmap<br/>bs_check_win32_mmap"]
    end
    
    subgraph "Dependency Resolution"
        VendorCMake["vendor/CMakeLists.txt<br/>px_add_dependency()"]
        Fetch["FetchContent<br/>(doctest, libsquish, miniz)"]
        Submodules["Git Submodules<br/>(fallback)"]
    end
    
    subgraph "Target Generation"
        LibTarget["zenkit (library)<br/>Static or Shared"]
        TestTarget["test-zenkit<br/>(executable)"]
        ExampleTarget["examples/*<br/>(executables)"]
    end
    
    CMake --> Options
    Options --> PlatformCheck
    CMake --> VendorCMake
    VendorCMake --> Fetch
    VendorCMake --> Submodules
    
    PlatformCheck --> LibTarget
    Fetch --> LibTarget
    Submodules --> LibTarget
    
    LibTarget --> TestTarget
    LibTarget --> ExampleTarget
```

**Sources:** [CMakeLists.txt:1-17](), [CMakeLists.txt:94-100](), [vendor/CMakeLists.txt:13-32]()

### Build Options

ZenKit provides several CMake options to customize the build:

| Option | Default | Description | Impact |
|--------|---------|-------------|--------|
| `ZK_BUILD_SHARED` | `OFF` | Build shared library | Produces `.so`/`.dll` instead of `.a`/`.lib` |
| `ZK_BUILD_TESTS` | `ON` | Build test suite | Enables `test-zenkit` target and CTest integration |
| `ZK_BUILD_EXAMPLES` | `OFF` | Build example programs | Enables `examples/` subdirectory |
| `ZK_ENABLE_MMAP` | `ON` | Memory-mapping support | Adds `MmapPosix.cc` or `MmapWin32.cc` source |
| `ZK_ENABLE_ZIPPED_VDF` | `OFF` | Compressed VDF support | Links `miniz` library, defines `_ZK_WITH_ZIPPED_VDF` |
| `ZK_ENABLE_ASAN` | `ON` | AddressSanitizer in debug | Adds sanitizer compiler/linker flags |
| `ZK_ENABLE_DEPRECATION` | `ON` | Deprecation warnings | Controls `ZKNO_REM` macro |
| `ZK_ENABLE_INSTALL` | `ON` | CMake install targets | Enables `install()` commands |
| `ZK_ENABLE_FUTURE` | `OFF` | Breaking changes preview | Defines `ZK_FUTURE` macro |

**Sources:** [CMakeLists.txt:6-15]()

### Library Source Organization

The library is composed of organized source files grouped by functionality:

```mermaid
graph TB
    subgraph "World Systems"
        W1["src/world/BspTree.cc"]
        W2["src/world/VobTree.cc"]
        W3["src/world/WayNet.cc"]
    end
    
    subgraph "VOB Systems"
        V1["src/vobs/VirtualObject.cc"]
        V2["src/vobs/Camera.cc"]
        V3["src/vobs/Light.cc"]
        V4["src/vobs/Sound.cc"]
        V5["src/vobs/Trigger.cc"]
        V6["src/vobs/Zone.cc"]
        V7["src/vobs/MovableObject.cc"]
        V8["src/vobs/Misc.cc"]
    end
    
    subgraph "Archive Formats"
        A1["src/archive/ArchiveAscii.cc"]
        A2["src/archive/ArchiveBinary.cc"]
        A3["src/archive/ArchiveBinsafe.cc"]
    end
    
    subgraph "3D Assets"
        M1["src/Mesh.cc"]
        M2["src/Model.cc"]
        M3["src/ModelAnimation.cc"]
        M4["src/ModelHierarchy.cc"]
        M5["src/ModelMesh.cc"]
        M6["src/ModelScript.cc"]
        M7["src/ModelScriptDsl.cc"]
        M8["src/MorphMesh.cc"]
        M9["src/MultiResolutionMesh.cc"]
        M10["src/SoftSkinMesh.cc"]
    end
    
    subgraph "Scripting"
        S1["src/DaedalusScript.cc"]
        S2["src/DaedalusVm.cc"]
    end
    
    subgraph "Core Systems"
        C1["src/Stream.cc"]
        C2["src/Vfs.cc"]
        C3["src/Archive.cc"]
        C4["src/Object.cc"]
    end
    
    Core["zenkit library target"] --> W1
    Core --> V1
    Core --> A1
    Core --> M1
    Core --> S1
    Core --> C1
```

**Sources:** [CMakeLists.txt:22-70]()

## Testing Infrastructure

ZenKit uses [doctest](https://github.com/doctest/doctest) as its testing framework, integrated with CTest for test discovery and execution.

### Test Suite Structure

```mermaid
graph TB
    subgraph "Test Executable"
        TestMain["test-zenkit<br/>(executable)"]
    end
    
    subgraph "Test Sources"
        T1["tests/TestArchive.cc"]
        T2["tests/TestCutsceneLibrary.cc"]
        T3["tests/TestDaedalusScript.cc"]
        T4["tests/TestFont.cc"]
        T5["tests/TestMaterial.cc"]
        T6["tests/TestModel.cc"]
        T7["tests/TestModelAnimation.cc"]
        T8["tests/TestModelHierarchy.cc"]
        T9["tests/TestModelMesh.cc"]
        T10["tests/TestModelScript.cc"]
        T11["tests/TestMorphMesh.cc"]
        T12["tests/TestMultiResolutionMesh.cc"]
        T13["tests/TestSaveGame.cc"]
        T14["tests/TestStream.cc"]
        T15["tests/TestTexture.cc"]
        T16["tests/TestVfs.cc"]
        T17["tests/TestVobsG1.cc"]
        T18["tests/TestVobsG2.cc"]
        T19["tests/TestWorld.cc"]
    end
    
    subgraph "Dependencies"
        ZenKit["zenkit library"]
        Doctest["doctest_with_main"]
    end
    
    subgraph "Test Execution"
        CTest["CTest Runner<br/>doctest_discover_tests()"]
    end
    
    T1 --> TestMain
    T2 --> TestMain
    T3 --> TestMain
    T4 --> TestMain
    T5 --> TestMain
    T6 --> TestMain
    T7 --> TestMain
    T8 --> TestMain
    T9 --> TestMain
    T10 --> TestMain
    T11 --> TestMain
    T12 --> TestMain
    T13 --> TestMain
    T14 --> TestMain
    T15 --> TestMain
    T16 --> TestMain
    T17 --> TestMain
    T18 --> TestMain
    T19 --> TestMain
    
    ZenKit --> TestMain
    Doctest --> TestMain
    
    TestMain --> CTest
```

**Sources:** [CMakeLists.txt:72-92](), [CMakeLists.txt:158-168]()

### Test Execution

Tests are automatically discovered by CTest using doctest's CMake integration. The test suite can be executed with:

```bash
# Run all tests
ctest --output-on-failure

# Run specific test suite
ctest -R "TestVfs" --output-on-failure

# Verbose output
ctest -V
```

Test discovery excludes specific test cases that require external data files:

```cmake
doctest_discover_tests(test-zenkit 
    EXTRA_ARGS -tse=CutsceneLibrary,DaedalusScript,World 
    WORKING_DIRECTORY ${CMAKE_CURRENT_LIST_DIR}/tests
)
```

**Sources:** [CMakeLists.txt:167]()

## Dependency Management

ZenKit uses a hybrid approach for managing dependencies: FetchContent for automatic downloads with git submodules as fallback.

```mermaid
graph TB
    subgraph "Dependency Resolution Strategy"
        Check["Check local submodule<br/>(vendor/NAME/CMakeLists.txt)"]
        Local["Use Local Submodule<br/>(add_subdirectory)"]
        Fetch["Download via FetchContent<br/>(FetchContent_Populate)"]
    end
    
    subgraph "Core Dependencies"
        D1["doctest v2.4.9<br/>Testing framework<br/>Always fetched"]
        D2["libsquish<br/>Texture decompression<br/>Always linked"]
        D3["miniz 3.1.1<br/>ZIP compression<br/>Conditional (ZK_ENABLE_ZIPPED_VDF)"]
    end
    
    subgraph "Optional Dependencies"
        O1["GLM<br/>Math library<br/>Header-only"]
        O2["fmt<br/>Formatting<br/>Header-only"]
    end
    
    px_add_dependency["px_add_dependency()<br/>Custom CMake function"] --> Check
    Check -->|exists| Local
    Check -->|missing| Fetch
    
    px_add_dependency --> D1
    px_add_dependency --> D2
    px_add_dependency --> D3
    
    Local --> zenkit["zenkit target"]
    Fetch --> zenkit
    D2 --> zenkit
    D3 -.->|if enabled| zenkit
```

**Sources:** [vendor/CMakeLists.txt:13-38](), [.gitmodules:1-10]()

### Dependency Configuration

The `px_add_dependency` function provides flexible dependency resolution:

```cmake
function(px_add_dependency NAME URL URL_HASH)
    if (EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/${NAME}/CMakeLists.txt)
        # Use local submodule if available
        add_subdirectory(${CMAKE_CURRENT_SOURCE_DIR}/${NAME} EXCLUDE_FROM_ALL)
    else ()
        # Download using FetchContent
        FetchContent_Declare(${NAME} URL ${URL} URL_HASH SHA1=${URL_HASH})
        FetchContent_Populate(${NAME})
        add_subdirectory(${${NAME}_SOURCE_DIR} ${${NAME}_BINARY_DIR} EXCLUDE_FROM_ALL)
    endif ()
endfunction()
```

**Sources:** [vendor/CMakeLists.txt:13-32]()

## Continuous Integration

ZenKit's CI pipeline validates builds across multiple platforms and compilers using GitHub Actions.

### CI Build Matrix

```mermaid
graph TB
    subgraph "Linux Builds"
        L1["clang-17<br/>Debug + Release"]
        L2["clang-18<br/>Debug + Release"]
        L3["gcc-14<br/>Debug + Release"]
        L4["gcc-15<br/>Debug + Release"]
    end
    
    subgraph "macOS Builds"
        M1["Xcode latest-stable<br/>Debug + Release<br/>SSE2 disabled"]
    end
    
    subgraph "Windows Builds"
        W1["Visual Studio 2022<br/>Release only"]
    end
    
    subgraph "Build Steps"
        S1["Checkout Code<br/>(actions/checkout@v3)"]
        S2["Configure CMake<br/>(-DZK_BUILD_EXAMPLES=ON<br/>-DZK_BUILD_TESTS=ON)"]
        S3["Build<br/>(cmake --build)"]
        S4["Test<br/>(ctest --output-on-failure)"]
    end
    
    subgraph "Lint Pipeline"
        Lint1["Install Dependencies<br/>(clang-format)"]
        Lint2["Check Formatting<br/>(clang-format --dry-run)"]
    end
    
    Trigger["Push / Pull Request"] --> L1
    Trigger --> L2
    Trigger --> L3
    Trigger --> L4
    Trigger --> M1
    Trigger --> W1
    Trigger --> Lint1
    
    L1 --> S1
    M1 --> S1
    W1 --> S1
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    
    Lint1 --> Lint2
```

**Sources:** [.github/workflows/build.yml:6-70](), [.github/workflows/lint.yml:6-20]()

### Platform-Specific Configuration

Each platform has specific requirements:

| Platform | Container/Runner | Compiler | Special Flags | Test Exclusions |
|----------|-----------------|----------|---------------|-----------------|
| Linux | `ghcr.io/lmichaelis/images:clang-17/18` | Clang 17/18 | Standard | None |
| Linux | `ghcr.io/lmichaelis/images:gcc-14/15` | GCC 14/15 | Standard | None |
| macOS | `macos-latest` | Xcode latest-stable | `-DBUILD_SQUISH_WITH_SSE2=OFF` | `ModelAnimation.load` |
| Windows | `windows-latest` | VS 2022 | `-G "Visual Studio 17 2022"` | `Material.dump` |

**Sources:** [.github/workflows/build.yml:8-70]()

### Special Environment Variables

```bash
# macOS: Disable ASAN container overflow detection
ASAN_OPTIONS: 'detect_container_overflow=0'
```

**Sources:** [.github/workflows/build.yml:40-41]()

## Code Style and Formatting

ZenKit enforces consistent code style using clang-format with a custom configuration.

### Formatting Rules

Key formatting conventions defined in `.clang-format`:

| Rule | Value | Description |
|------|-------|-------------|
| `IndentWidth` | `4` | Spaces per indentation level |
| `TabWidth` | `4` | Tab character width |
| `UseTab` | `ForIndentation` | Use tabs for indentation, spaces for alignment |
| `ColumnLimit` | `120` | Maximum line length |
| `NamespaceIndentation` | `All` | Indent namespace contents |
| `PointerAlignment` | `Left` | `Type* var` style |
| `Language` | `Cpp` | C++ language rules |
| `Standard` | `Cpp11` (implied) | C++11+ features |
| `BreakBeforeBraces` | `Attach` | Opening brace on same line |
| `AlignTrailingComments` | `true` | Align comments |

**Sources:** [.clang-format:1-57]()

### Format Checking

The lint workflow validates formatting on all source files:

```bash
find include src tests examples \
    -iname "*.hh" -or -iname "*.cc" \
    | xargs clang-format --dry-run --style=file --Werror
```

**Sources:** [.github/workflows/lint.yml:17-19]()

## Compiler and Sanitizer Configuration

### Sanitizer Integration

AddressSanitizer (ASAN) is enabled by default in debug builds when `ZK_ENABLE_ASAN=ON`:

```mermaid
graph LR
    BuildSupport["support/BuildSupport.cmake<br/>bs_select_cflags()"]
    CompilerFlags["_ZK_COMPILE_FLAGS"]
    LinkerFlags["_ZK_LINK_FLAGS"]
    
    ZK_ENABLE_ASAN["ZK_ENABLE_ASAN<br/>(default: ON)"]
    
    ZK_ENABLE_ASAN --> BuildSupport
    BuildSupport --> CompilerFlags
    BuildSupport --> LinkerFlags
    
    CompilerFlags --> zenkit["zenkit target<br/>target_compile_options()"]
    LinkerFlags --> zenkit
    CompilerFlags --> test["test-zenkit target<br/>target_compile_options()"]
    LinkerFlags --> test
```

**Sources:** [CMakeLists.txt:110-117](), [CMakeLists.txt:139-140](), [CMakeLists.txt:164-165]()

### Platform Detection

Memory-mapping support is detected at configure time:

```cmake
bs_check_posix_mmap(_ZK_HAS_MMAP_POSIX)
bs_check_win32_mmap(_ZK_HAS_MMAP_WIN32)

if (ZK_ENABLE_MMAP AND (_ZK_HAS_MMAP_POSIX OR _ZK_HAS_MMAP_WIN32))
    if (_ZK_HAS_MMAP_POSIX)
        list(APPEND _ZK_SOURCES src/MmapPosix.cc)
        target_compile_definitions(zenkit PUBLIC _ZK_WITH_MMAP=1)
    elseif (_ZK_HAS_MMAP_WIN32)
        list(APPEND _ZK_SOURCES src/MmapWin32.cc)
        target_compile_definitions(zenkit PUBLIC _ZK_WITH_MMAP=1)
    endif ()
endif ()
```

**Sources:** [CMakeLists.txt:119-134]()

## Library Output Configuration

ZenKit can be built as either a static or shared library:

```mermaid
graph TB
    BuildOption["BUILD_SHARED_LIBS<br/>ZK_BUILD_SHARED"]
    
    StaticLib["Static Library<br/>libzenkit.a / zenkit.lib"]
    SharedLib["Shared Library<br/>libzenkit.so / zenkit.dll<br/>CXX_VISIBILITY_PRESET=hidden<br/>VISIBILITY_INLINES_HIDDEN=1<br/>ZKDYN=1"]
    
    DebugPostfix["Debug builds:<br/>libzenkitd.a / zenkitd.dll"]
    Version["Version: 1.3.0<br/>from PROJECT_VERSION"]
    
    BuildOption -->|OFF| StaticLib
    BuildOption -->|ON| SharedLib
    
    StaticLib --> DebugPostfix
    SharedLib --> DebugPostfix
    
    StaticLib --> Version
    SharedLib --> Version
```

**Sources:** [CMakeLists.txt:94-100](), [CMakeLists.txt:149]()

### Visibility and Export Macros

When building shared libraries, symbol visibility is controlled through:

```cmake
set_target_properties(zenkit PROPERTIES 
    CXX_VISIBILITY_PRESET hidden 
    VISIBILITY_INLINES_HIDDEN 1
)
target_compile_definitions(zenkit PRIVATE ZKDYN=1)
target_compile_definitions(zenkit PRIVATE _ZKEXPORT=1)
```

**Sources:** [CMakeLists.txt:96-97](), [CMakeLists.txt:138]()

## Installation Targets

When `ZK_ENABLE_INSTALL=ON`, CMake generates install targets for system-wide installation:

```cmake
install(TARGETS zenkit ARCHIVE LIBRARY RUNTIME)
install(DIRECTORY "include/phoenix" TYPE INCLUDE)
install(DIRECTORY "include/zenkit" TYPE INCLUDE)
```

This installs:
- The `zenkit` library (`.a`, `.so`, or `.dll`)
- Public headers from `include/phoenix/` (legacy API)
- Public headers from `include/zenkit/` (modern API)

**Sources:** [CMakeLists.txt:151-155]()

## Development Best Practices

### Building for Development

For active development, recommended configuration:

```bash
# Debug build with all checks enabled
cmake -B build \
    -DCMAKE_BUILD_TYPE=Debug \
    -DZK_BUILD_TESTS=ON \
    -DZK_BUILD_EXAMPLES=ON \
    -DZK_ENABLE_ASAN=ON \
    -DZK_ENABLE_MMAP=ON

# Build and test
cmake --build build
cd build && ctest --output-on-failure
```

### Building for Release

For production/distribution builds:

```bash
# Release build without tests
cmake -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DZK_BUILD_TESTS=OFF \
    -DZK_BUILD_EXAMPLES=OFF \
    -DZK_ENABLE_ASAN=OFF \
    -DZK_BUILD_SHARED=ON  # or OFF for static

cmake --build build --config Release
```

### Checking Code Format

Before committing, verify code formatting:

```bash
# Check all source files
find include src tests examples \
    -iname "*.hh" -or -iname "*.cc" \
    | xargs clang-format --dry-run --style=file --Werror

# Automatically fix formatting issues
find include src tests examples \
    -iname "*.hh" -or -iname "*.cc" \
    | xargs clang-format -i --style=file
```

**Sources:** [.github/workflows/lint.yml:17-19]()

## Next Steps

For detailed information on specific development topics:

- **Build System Details:** See [Build System](#5.1) for comprehensive CMake documentation, custom functions, and advanced configuration
- **Testing Guide:** See [Testing](#5.2) for writing and running tests, test data management, and doctest usage
- **CI/CD Documentation:** See [CI/CD Pipeline](#5.3) for GitHub Actions workflows, container images, and multi-platform testing strategies

For usage and API documentation:
- **Installation:** See [Installation and Building](#1.1) for end-user build instructions
- **API Reference:** See [Core Classes](#6.1) and other API Reference sections for detailed class documentation

---

