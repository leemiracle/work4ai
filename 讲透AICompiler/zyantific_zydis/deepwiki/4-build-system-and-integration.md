<!-- source: DeepWiki mcp.deepwiki.com · repo zyantific/zydis · page 4 Build System and Integration · fetched 2026-11-17 -->

# Build System and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Doxyfile](Doxyfile)
- [Doxyfile.meson.in](Doxyfile.meson.in)
- [Makefile](Makefile)
- [assets/amalgamate.py](assets/amalgamate.py)
- [assets/version-bump-checklist.txt](assets/version-bump-checklist.txt)
- [dependencies/zycore.wrap](dependencies/zycore.wrap)
- [examples/meson.build](examples/meson.build)
- [files.dox](files.dox)
- [include/Zydis/Zydis.h](include/Zydis/Zydis.h)
- [man/meson.build](man/meson.build)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [msvc/dependencies/zycore/Zycore.vcxproj](msvc/dependencies/zycore/Zycore.vcxproj)
- [msvc/examples/ZydisPerfTest.vcxproj](msvc/examples/ZydisPerfTest.vcxproj)
- [msvc/examples/ZydisWinKernel.vcxproj](msvc/examples/ZydisWinKernel.vcxproj)
- [msvc/tools/ZydisDisasm.vcxproj](msvc/tools/ZydisDisasm.vcxproj)
- [msvc/tools/ZydisInfo.vcxproj](msvc/tools/ZydisInfo.vcxproj)
- [msvc/zydis/Zydis.vcxproj](msvc/zydis/Zydis.vcxproj)
- [src/Zydis.c](src/Zydis.c)

</details>



This document provides a comprehensive guide to building, configuring, and integrating the Zydis library into your projects. It covers the available build systems, configuration options, integration methods, and distribution formats.

For information about using the Zydis API after integration, refer to other wiki pages such as [Architecture Overview](#2) and [Decoder](#2.1).

## Supported Build Systems

Zydis offers multiple build systems to accommodate different development environments and platforms.

```mermaid
flowchart TD
    subgraph "Primary Build Systems"
        direction LR
        CMake["CMake\nMain build system"]
        MSBuild["Visual Studio/MSBuild\nWindows-specific build"]
        Meson["Meson\nAlternative build system"]
    end
    
    subgraph "Helper Systems"
        Makefile["Makefile\nSimple wrapper for CMake"]
        Amalgamation["Amalgamation\nSingle file distribution"]
    end
    
    CMake --> BuildLibrary["Static/Shared\nLibrary Build"]
    CMake --> BuildExamples["Example\nApplications"]
    CMake --> BuildTools["Command-line\nTools"]
    CMake --> BuildDocs["Documentation\n(Doxygen/Man pages)"]
    
    MSBuild --> VSLibrary["Static/Shared\nLibrary Build"]
    MSBuild --> VSKernel["Kernel Mode\nLibrary Build"]
    MSBuild --> VSExamples["Example\nApplications"]
    MSBuild --> VSTools["Command-line\nTools"]
    
    Meson --> MesonLibrary["Static/Shared\nLibrary Build"] 
    Meson --> MesonExamples["Example\nApplications"]
    Meson --> MesonTools["Command-line\nTools"]
    Meson --> MesonDocs["Documentation\n(Doxygen/Man pages)"]
    
    Makefile --> CMake
    
    Amalgamation --> AmalgamatedLib["Single Header/Source\nDistribution"]
```

Sources: [CMakeLists.txt:1-562](), [.github/workflows/main.yml:1-170](), [Makefile:1-43](), [msvc/zydis/Zydis.vcxproj:1-565](), [assets/amalgamate.py:1-177](), [meson.build:1-340]()

## CMake Build System

CMake is the primary build system for Zydis. It requires version 3.9 or newer and supports a wide range of configuration options.

### Prerequisites

- CMake 3.9 or newer
- C compiler with C11 support
- Git (optional, for automatically cloning submodules)

### Basic Build Process

```mermaid
flowchart TD
    Clone["Clone Repository"] --> ConfigureCMake["Configure with CMake\n(cmake -B build)"]
    ConfigureCMake --> BuildProject["Build Project\n(cmake --build build)"]
    BuildProject --> InstallLibrary["Install Library\n(cmake --install build)"]
    
    subgraph "Dependency Resolution"
        CheckZycore["Check for Zycore"]
        CheckZycore -->|"Found in specified path"| UseLocalZycore["Use Zycore from path"]
        CheckZycore -->|"Found as system library"| UseSystemZycore["Use system Zycore"]
        CheckZycore -->|"Not found, but git available"| CloneZycore["Clone Zycore submodule"]
        CheckZycore -->|"Not found, no git"| Error["Error: Zycore not found"]
    end
    
    ConfigureCMake --> CheckZycore
```

Sources: [CMakeLists.txt:83-141]()

### Configuration Options

Zydis offers many configuration options to customize the build according to your needs:

| Option | Default | Description |
|--------|---------|-------------|
| `ZYDIS_MINIMAL_MODE` | OFF | Enable minimal mode (forces ZYDIS_DECODER_MODE_MINIMAL runtime option) |
| `ZYDIS_FEATURE_DECODER` | ON | Enable instruction decoding functionality |
| `ZYDIS_FEATURE_ENCODER` | ON | Enable instruction encoding functionality |
| `ZYDIS_FEATURE_FORMATTER` | ON | Enable instruction formatting functionality |
| `ZYDIS_FEATURE_AVX512` | ON | Enable support for AVX-512 instructions |
| `ZYDIS_FEATURE_KNC` | ON | Enable support for KNC instructions |
| `ZYDIS_FEATURE_SEGMENT` | ON | Enable instruction segment API |
| `ZYDIS_BUILD_SHARED_LIB` | OFF | Build shared library instead of static library |
| `ZYDIS_BUILD_EXAMPLES` | Auto | Build examples (ON if root project) |
| `ZYDIS_BUILD_TOOLS` | Auto | Build tools (ON if root project) |
| `ZYDIS_BUILD_MAN` | OFF | Build manpages for the tools (requires Ronn-NG) |
| `ZYDIS_BUILD_DOXYGEN` | Auto | Build doxygen documentation (ON if root project) |
| `ZYDIS_BUILD_TESTS` | Auto | Build tests (ON if root project) |
| `ZYAN_SYSTEM_ZYCORE` | OFF | Force using system installed Zycore library |
| `ZYAN_ZYCORE_PATH` | "./dependencies/zycore" | The path to look for Zycore |

Sources: [CMakeLists.txt:19-80]()

### Feature Dependencies and Constraints

Some features depend on others being enabled:

```mermaid
flowchart TD
    Decoder["ZYDIS_FEATURE_DECODER"] -->|"required by"| Formatter["ZYDIS_FEATURE_FORMATTER"]
    Decoder -->|"required by"| Encoder["ZYDIS_FEATURE_ENCODER"]
    AVX512["ZYDIS_FEATURE_AVX512"] -->|"required by"| Encoder
    KNC["ZYDIS_FEATURE_KNC"] -->|"required by"| Encoder
    
    FullMode["Full Mode\n(MINIMAL_MODE disabled)"] -->|"required by"| Encoder
```

Sources: [CMakeLists.txt:170-186]()

### Example Usage

To configure and build Zydis as a static library with default options:

```bash
# Clone the repository with submodules
git clone --recursive https://github.com/zyantific/zydis.git
cd zydis

# Configure the project
cmake -B build

# Build the project
cmake --build build

# Install the library
cmake --install build
```

To build a shared library with minimal feature set:

```bash
cmake -B build-minimal -DZYDIS_BUILD_SHARED_LIB=ON -DZYDIS_MINIMAL_MODE=ON -DZYDIS_FEATURE_FORMATTER=OFF -DZYDIS_FEATURE_ENCODER=OFF
cmake --build build-minimal
```

Sources: [CMakeLists.txt:143-152](), [.github/workflows/main.yml:43-48]()

## Makefile Wrapper

A convenience `Makefile` is provided as a thin wrapper around CMake commands:

| Target | Description |
|--------|-------------|
| `make` or `make build` | Build the project |
| `make configure` | Configure the project |
| `make install` | Install the library |
| `make amalgamate` | Create an amalgamated distribution |
| `make clean` | Clean the build directory |
| `make test` | Run tests |
| `make doc` | Generate documentation |
| `make clangd` | Create compilation database for clangd |

Sources: [Makefile:1-43]()

## Visual Studio / MSBuild Integration

Zydis includes Visual Studio project files for building on Windows platforms. The solution supports multiple configurations for different platforms and runtime libraries.

### Project Structure

```mermaid
flowchart LR
    ZydisVS["Zydis.sln\nVisual Studio Solution"]
    
    subgraph "Libraries"
        ZydisLib["Zydis.vcxproj\nZydis Library"]
        ZycoreLib["Zycore.vcxproj\nZycore Library"]
    end
    
    subgraph "Tools"
        ZydisInfo["ZydisInfo.vcxproj\nZydisInfo Tool"]
        ZydisDisasm["ZydisDisasm.vcxproj\nZydisDisasm Tool"]
    end
    
    subgraph "Examples"
        Examples["Various Example Projects"]
        KernelExample["ZydisWinKernel.vcxproj\nKernel Mode Example"]
    end
    
    ZydisVS --> ZydisLib
    ZydisVS --> ZycoreLib
    ZydisVS --> ZydisInfo
    ZydisVS --> ZydisDisasm
    ZydisVS --> Examples
    ZydisVS --> KernelExample
    
    ZydisLib --> ZycoreLib
    ZydisInfo --> ZydisLib
    ZydisDisasm --> ZydisLib
    Examples --> ZydisLib
    KernelExample --> ZydisLib
```

Sources: [msvc/zydis/Zydis.vcxproj:1-565](), [msvc/examples/ZydisWinKernel.vcxproj:1-279](), [msvc/tools/ZydisInfo.vcxproj:1-368](), [msvc/tools/ZydisDisasm.vcxproj:1-368](), [msvc/dependencies/zycore/Zycore.vcxproj:1-416]()

### Configuration Matrix

The Visual Studio project supports a comprehensive configuration matrix:

| Platform | Runtime Library | Library Type | Configuration Type |
|----------|----------------|--------------|-------------------|
| x86 (Win32) | MD (MultiThreadedDLL) | Static | Debug / Release |
| x86 (Win32) | MD (MultiThreadedDLL) | DLL | Debug / Release |
| x86 (Win32) | MT (MultiThreaded) | Static | Debug / Release |
| x86 (Win32) | MT (MultiThreaded) | DLL | Debug / Release |
| x86 (Win32) | Kernel | Static | Debug / Release |
| x64 | MD (MultiThreadedDLL) | Static | Debug / Release |
| x64 | MD (MultiThreadedDLL) | DLL | Debug / Release |
| x64 | MT (MultiThreaded) | Static | Debug / Release |
| x64 | MT (MultiThreaded) | DLL | Debug / Release |
| x64 | Kernel | Static | Debug / Release |

Sources: [msvc/zydis/Zydis.vcxproj:4-83]()

### Building with Visual Studio

1. Open the solution file `msvc/Zydis.sln` in Visual Studio
2. Select the desired configuration and platform
3. Build the solution

### Building with MSBuild from Command Line

```bash
# Build user-mode library for x64 with release configuration and multithreaded DLL runtime
cd msvc
msbuild Zydis.sln /m /t:Rebuild /p:Configuration="Release MD" /p:Platform=X64

# Build kernel-mode library for x64
msbuild Zydis.sln /m /t:Rebuild /p:Configuration="Release Kernel" /p:Platform=X64
```

Sources: [.github/workflows/main.yml:120-126]()

## Meson Build System

Meson is provided as an alternative build system with similar configuration options to CMake.

### Prerequisites

- Meson 1.3 or newer
- Ninja build system
- C compiler with C11 support

### Configuration Options

The Meson build system offers configuration options similar to CMake:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `minimal` | feature | disabled | Enable minimal mode |
| `decoder` | feature | auto | Enable instruction decoding functionality |
| `encoder` | feature | auto | Enable instruction encoding functionality |
| `formatter` | feature | auto | Enable instruction formatting functionality |
| `avx512` | feature | auto | Enable support for AVX-512 instructions |
| `knc` | feature | auto | Enable support for KNC instructions |
| `segment` | feature | auto | Enable instruction segment API |
| `examples` | feature | auto | Build examples |
| `tools` | feature | auto | Build tools |
| `man` | feature | auto | Build manpages for the tools |
| `doc` | feature | auto | Build doxygen documentation |
| `tests` | feature | auto | Build tests |
| `nolibc` | boolean | false | Do not use any C standard library functions |

Sources: [meson_options.txt:1-88](), [meson.build:1-340]()

### Example Usage

```bash
# Configure the project with default options
meson setup build

# Build the project
meson compile -C build

# Run tests
meson test -C build

# Install the library
meson install -C build
```

To build with specific options:

```bash
meson setup build-minimal -Dminimal=enabled -Dencoder=disabled -Davx512=disabled
meson compile -C build-minimal
```

Sources: [.github/workflows/main.yml:96-107]()

## Amalgamated Distribution

Zydis provides a script to create an amalgamated (single-file) distribution, which can simplify integration into certain projects.

### How it Works

```mermaid
flowchart TD
    amalgamate["assets/amalgamate.py Script"] --> header["Generate Single Header File\n(Zydis.h)"]
    amalgamate --> source["Generate Single Source File\n(Zydis.c)"]
    
    subgraph "Header Processing"
        processZydisH["Process Zydis/Zydis.h"]
        processZydisH --> resolveIncludes["Resolve All Includes"]
        resolveIncludes --> mergeHeaders["Merge All Headers\nRecursively"]
    end
    
    subgraph "Source Processing"
        scanSources["Scan All .c Files in src/"]
        scanSources --> mergeSourceFiles["Merge Source Files"]
        mergeSourceFiles --> replaceIncludes["Replace Includes with\nInline Content"]
    end
    
    header --> processZydisH
    source --> scanSources
```

Sources: [assets/amalgamate.py:1-177]()

### Using the Amalgamated Distribution

1. Generate the amalgamated distribution:

```bash
./assets/amalgamate.py
```

2. The output is placed in the `amalgamated-dist` directory and consists of:
   - `Zydis.h` - Single header file containing all Zydis headers
   - `Zydis.c` - Single source file containing all Zydis source code

3. To use in your project, simply include these two files:

```c
#include "Zydis.h"

// Compile Zydis.c along with your project
```

Sources: [.github/workflows/main.yml:136-141](), [assets/amalgamate.py:151-171]()

## Feature Compatibility Matrix

The following table shows which features can be combined:

| Features | Minimal Mode | Full Mode |
|----------|--------------|-----------|
| Decoder | ✓ | ✓ |
| Formatter | Limited | ✓ |
| Encoder | ✗ | ✓ |
| AVX-512 Support | Optional | Required for Encoder |
| KNC Support | Optional | Required for Encoder |
| Segment | Optional | Optional |

Sources: [CMakeLists.txt:170-208](), [include/Zydis/Zydis.h:31-64]()

## Version Management

When upgrading Zydis, several files need to be updated to reflect the new version:

| File | Location of Version Information |
|------|--------------------------------|
| `CMakeLists.txt` | `project(Zydis VERSION 4.0.0.0 LANGUAGES C)` |
| `Doxyfile` | `PROJECT_NUMBER = v4.0.0` |
| `resources/VersionInfo.rc` | Multiple locations in the file |
| `include/Zydis/Zydis.h` | `#define ZYDIS_VERSION (ZyanU64)0x0004000000000000` |
| `dependencies/zycore.wrap` | Revision should match the tagged release |
| `meson.build` | `version: '4.0.0'` |

Sources: [assets/version-bump-checklist.txt:1-8]()

## Continuous Integration

Zydis uses GitHub Actions for continuous integration, testing builds with various configurations:

- CMake builds on Windows, macOS, and Linux with different configurations
- Meson builds on Windows, macOS, and Linux with different configurations
- MSBuild builds for Windows (user-mode and kernel-mode)
- Amalgamated distribution build
- Fuzzing with different sanitizers

Sources: [.github/workflows/main.yml:1-170]()

## Integration Best Practices

### Static Library Integration

1. Add Zydis as a submodule or copy the source code to your project.
2. Add the Zydis directory to your build system.
3. Configure the desired features.
4. Link against the Zydis static library.
5. Include the necessary headers: `#include <Zydis/Zydis.h>`
6. Define `ZYDIS_STATIC_BUILD` and `ZYCORE_STATIC_BUILD` in your project.

### Dynamic Library Integration

1. Build Zydis as a shared library.
2. Install the library and headers to your system.
3. Link against the shared library.
4. Include the necessary headers: `#include <Zydis/Zydis.h>`

### Amalgamated Distribution Integration

1. Generate the amalgamated distribution using `assets/amalgamate.py`.
2. Copy `Zydis.h` and `Zydis.c` to your project.
3. Include the header: `#include "Zydis.h"`
4. Compile `Zydis.c` along with your project.

### Windows Kernel Mode Integration

1. Use the Visual Studio solution with the "Kernel" configuration.
2. Define `ZYAN_NO_LIBC` and `ZYDIS_NO_LIBC` in your project.
3. Link against the kernel-mode library.

Sources: [msvc/examples/ZydisWinKernel.vcxproj:124-148]()

## Troubleshooting Common Issues

### Missing Zycore Dependency

If you get errors about missing Zycore, ensure you:
1. Cloned the repository with `--recursive` flag, or
2. Ran `git submodule update --init --recursive`, or
3. Set `ZYAN_ZYCORE_PATH` to the correct path, or
4. Installed Zycore as a system library and set `ZYAN_SYSTEM_ZYCORE=ON`

### Incompatible Feature Combinations

Some feature combinations are incompatible. For example:
- Encoder requires Decoder, AVX512, and KNC to be enabled
- Formatter requires Decoder to be enabled

If you get errors about incompatible features, check your configuration against the feature compatibility matrix.

---

