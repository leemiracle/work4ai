<!-- source: DeepWiki mcp.deepwiki.com · repo avast/retdec · page 7 Dependency Management · fetched 2026-11-16 -->

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-THIRD-PARTY](LICENSE-THIRD-PARTY)
- [cmake/GetGitRevisionDescription.cmake](cmake/GetGitRevisionDescription.cmake)
- [cmake/GetGitRevisionDescription.cmake.in](cmake/GetGitRevisionDescription.cmake.in)
- [cmake/options.cmake](cmake/options.cmake)
- [deps/CMakeLists.txt](deps/CMakeLists.txt)
- [deps/capstone/CMakeLists.txt](deps/capstone/CMakeLists.txt)
- [deps/capstone/retdec-system-capstone-config.cmake](deps/capstone/retdec-system-capstone-config.cmake)
- [deps/elfio/CMakeLists.txt](deps/elfio/CMakeLists.txt)
- [deps/googletest/CMakeLists.txt](deps/googletest/CMakeLists.txt)
- [deps/keystone/CMakeLists.txt](deps/keystone/CMakeLists.txt)
- [deps/llvm/CMakeLists.txt](deps/llvm/CMakeLists.txt)
- [deps/rapidjson/CMakeLists.txt](deps/rapidjson/CMakeLists.txt)
- [deps/tinyxml2/CMakeLists.txt](deps/tinyxml2/CMakeLists.txt)
- [deps/yara/CMakeLists.txt](deps/yara/CMakeLists.txt)
- [deps/yaramod/CMakeLists.txt](deps/yaramod/CMakeLists.txt)

</details>



This page documents how RetDec manages its external dependencies, focusing on the technical mechanisms for configuration, build, and integration. Dependency management is a foundational part of the RetDec build system, ensuring reproducible and portable builds.

For instructions on building RetDec from source, see page [1.3].

## System Overview

RetDec uses CMake as its build system, with dependency management implemented via CMake's `ExternalProject_Add` and related mechanisms. Dependencies are defined, configured, built, and installed in a controlled and reproducible way. The system supports both remote (downloaded) and local (developer-supplied) dependency sources.

### Diagram: High-Level Dependency Management Flow

```mermaid
flowchart TD
    subgraph "DependencyManagement"
        CMake["CMakeLists.txt"]
        Options["cmake/options.cmake"]
        DepsCMake["cmake/deps.cmake"]
        DepsDir["deps/CMakeLists.txt"]
        ExternalProject["ExternalProject_Add"]
    end

    CMake --> Options
    CMake --> DepsCMake
    CMake --> DepsDir
    DepsDir --> ExternalProject

    subgraph "deps/"
        LLVM["deps/llvm/CMakeLists.txt"]
        Capstone["deps/capstone/CMakeLists.txt"]
        YARA["deps/yara/CMakeLists.txt"]
        YaraMod["deps/yaramod/CMakeLists.txt"]
        Keystone["deps/keystone/CMakeLists.txt"]
        GoogleTest["deps/googletest/CMakeLists.txt"]
        ELFIO["deps/elfio/CMakeLists.txt"]
        TinyXML2["deps/tinyxml2/CMakeLists.txt"]
        RapidJSON["deps/rapidjson/CMakeLists.txt"]
    end

    ExternalProject --> LLVM
    ExternalProject --> Capstone
    ExternalProject --> YARA
    ExternalProject --> YaraMod
    ExternalProject --> Keystone
    ExternalProject --> GoogleTest
    ExternalProject --> ELFIO
    ExternalProject --> TinyXML2
    ExternalProject --> RapidJSON
```
Sources: [deps/CMakeLists.txt:1-29](), [cmake/options.cmake:1-529](), [cmake/deps.cmake:1-67]()

## Dependency Definition and Version Pinning

All external dependencies are defined in `cmake/deps.cmake`. Each dependency is specified by a URL and a SHA256 hash, ensuring that builds are reproducible and use the intended version of each library.

### Example: Dependency Definition

```cmake
set(CAPSTONE_URL
    "https://github.com/capstone-engine/capstone/archive/refs/tags/5.0-rc2.zip"
    CACHE STRING "URL of Capstone archive to use."
)
set(CAPSTONE_ARCHIVE_SHA256
    "c47acdabb9ba4922a6d68b96eb7e14a431bfef7d7c57cea1e5881f87776228b2"
    CACHE STRING ""
)
```
This pattern is repeated for all major dependencies.

### Diagram: Dependency Definition Entities

```mermaid
classDiagram
    class "cmake/deps.cmake" {
        +CAPSTONE_URL : string
        +CAPSTONE_ARCHIVE_SHA256 : string
        +LLVM_URL : string
        +LLVM_ARCHIVE_SHA256 : string
        +YARA_URL : string
        +YARA_ARCHIVE_SHA256 : string
        +GOOGLETEST_URL : string
        +GOOGLETEST_ARCHIVE_SHA256 : string
        +YARAMOD_URL : string
        +YARAMOD_ARCHIVE_SHA256 : string
        ...
    }
    "cmake/deps.cmake" <|-- "deps/capstone/CMakeLists.txt"
    "cmake/deps.cmake" <|-- "deps/llvm/CMakeLists.txt"
    "cmake/deps.cmake" <|-- "deps/yara/CMakeLists.txt"
    "cmake/deps.cmake" <|-- "deps/googletest/CMakeLists.txt"
    "cmake/deps.cmake" <|-- "deps/yaramod/CMakeLists.txt"
```
Sources: [cmake/deps.cmake:1-67]()

## Dependency Configuration and Build Process

Each dependency is managed by a dedicated `CMakeLists.txt` file in the `deps/` directory. These files use `ExternalProject_Add` to automate the download, configuration, build, and installation steps.

### Diagram: ExternalProject_Add Workflow for a Dependency

```mermaid
flowchart TD
    "deps/<dep>/CMakeLists.txt"["deps/<dep>/CMakeLists.txt"] --> "ExternalProject_Add"
    "ExternalProject_Add" --> "DownloadSource"
    "ExternalProject_Add" --> "ConfigureBuild"
    "ExternalProject_Add" --> "BuildLibrary"
    "ExternalProject_Add" --> "InstallLibrary"
    "InstallLibrary" --> "add_library()"
    "add_library()" --> "target_include_directories()"
    "add_library()" --> "target_link_libraries()"
    "add_library()" --> "install()"
    "add_library()" --> "install(EXPORT ...)"
```
Sources: [deps/llvm/CMakeLists.txt:1-260](), [deps/capstone/CMakeLists.txt:1-187](), [deps/yara/CMakeLists.txt:1-225]()

### Common Configuration Pattern

The configuration pattern for each dependency is:

1. Check for a `*_LOCAL_DIR` variable to determine if a local source should be used.
2. If set, use the local directory; otherwise, download from the specified URL.
3. Configure the build with CMake arguments (e.g., install prefix, build type, static/shared options).
4. Build and install the dependency to a staging directory.
5. Create an interface library target for use by the rest of the build.
6. Export the target for downstream use.

Example (Capstone):

```cmake
ExternalProject_Add(capstone-project
    SOURCE_DIR ${CAPSTONE_SOURCE_DIR}
    URL ${_CAPSTONE_URL}
    URL_HASH SHA256=${CAPSTONE_ARCHIVE_SHA256}
    DOWNLOAD_NAME capstone.zip
    CMAKE_ARGS
        -DCMAKE_INSTALL_PREFIX=${CAPSTONE_INSTALL_DIR}
        -DCMAKE_BUILD_TYPE=Release
        -DCAPSTONE_BUILD_STATIC=ON
        -DCAPSTONE_BUILD_SHARED=OFF
        ...
    BUILD_BYPRODUCTS
        ${CAPSTONE_LIB}
)
```
Sources: [deps/capstone/CMakeLists.txt:63-103]()

## Local vs Remote Dependency Sources

RetDec supports both local and remote dependency sources. This is controlled by `*_LOCAL_DIR` CMake variables for each dependency. If set, the build uses the local directory; otherwise, it downloads the dependency from the specified URL.

### Diagram: Local/Remote Dependency Source Selection

```mermaid
flowchart TD
    "Configure" --> "Check *_LOCAL_DIR"
    "Check *_LOCAL_DIR" -->|Set| "Use Local Directory"
    "Check *_LOCAL_DIR" -->|Not Set| "Download from URL"
    "Use Local Directory" --> "Configure/Build"
    "Download from URL" --> "Configure/Build"

    subgraph "Example Variables"
        "LLVM_LOCAL_DIR"
        "CAPSTONE_LOCAL_DIR"
        "YARA_LOCAL_DIR"
        "GOOGLETEST_LOCAL_DIR"
    end
```
Sources: [deps/llvm/CMakeLists.txt:30-38](), [deps/capstone/CMakeLists.txt:53-61](), [deps/yara/CMakeLists.txt:90-98]()

Example (LLVM):

```cmake
if(LLVM_LOCAL_DIR)
    message(STATUS "LLVM: using local LLVM directory.")
    set(LLVM_SOURCE_DIR "${LLVM_LOCAL_DIR}")
    set(_LLVM_URL "")
else()
    message(STATUS "LLVM: using remote LLVM revision.")
    set(LLVM_SOURCE_DIR "")
    set(_LLVM_URL "${LLVM_URL}")
endif()
```
Sources: [deps/llvm/CMakeLists.txt:30-38]()

## Platform-Specific Configuration

RetDec's dependency management system includes logic for platform-specific configuration, especially for MSVC (Windows) versus Unix-like systems.

### Diagram: Platform-Specific Build Logic

```mermaid
flowchart TD
    "Configure Dependency" --> "Check Platform"
    "Check Platform" -->|MSVC| "Apply MSVC Settings"
    "Check Platform" -->|Unix| "Apply Unix Settings"
    "Apply MSVC Settings" --> "Static/Dynamic Runtime"
    "Static/Dynamic Runtime" -->|Static| "Use /MT"
    "Static/Dynamic Runtime" -->|Dynamic| "Use /MD"
    "Apply Unix Settings" --> "Set Compiler Flags"
    "Apply Unix Settings" --> "Set PIC"
```
Sources: [deps/llvm/CMakeLists.txt:20-26](), [deps/yara/CMakeLists.txt:19-52](), [deps/googletest/CMakeLists.txt:4-8]()

## Key Dependencies and Their Integration

RetDec's build system manages several core dependencies. The following diagrams map system names to code entities and configuration files.

### Diagram: LLVM Integration Entities

```mermaid
flowchart TD
    "deps/llvm/CMakeLists.txt"["deps/llvm/CMakeLists.txt"] --> "ExternalProject_Add(llvm-project)"
    "ExternalProject_Add(llvm-project)" --> "LLVM_INSTALL_DIR"
    "LLVM_INSTALL_DIR" --> "add_library(llvm INTERFACE)"
    "add_library(llvm INTERFACE)" --> "retdec::deps::llvm"
    "retdec::deps::llvm" --> "target_include_directories(llvm ...)"
    "retdec::deps::llvm" --> "target_link_libraries(llvm ...)"
    "retdec::deps::llvm" --> "install(TARGETS llvm ...)"
    "retdec::deps::llvm" --> "install(EXPORT llvm-targets ...)"
```
Sources: [deps/llvm/CMakeLists.txt:1-260]()

### Diagram: Capstone and YARA Integration Entities

```mermaid
flowchart TD
    "deps/capstone/CMakeLists.txt"["deps/capstone/CMakeLists.txt"] --> "ExternalProject_Add(capstone-project)"
    "ExternalProject_Add(capstone-project)" --> "CAPSTONE_INSTALL_DIR"
    "CAPSTONE_INSTALL_DIR" --> "add_library(capstone INTERFACE)"
    "add_library(capstone INTERFACE)" --> "retdec::deps::capstone"
    "retdec::deps::capstone" --> "target_include_directories(capstone ...)"
    "retdec::deps::capstone" --> "target_link_libraries(capstone ...)"

    "deps/yara/CMakeLists.txt"["deps/yara/CMakeLists.txt"] --> "ExternalProject_Add(yara)"
    "ExternalProject_Add(yara)" --> "YARA_INSTALL_DIR"
    "YARA_INSTALL_DIR" --> "add_library(libyara INTERFACE)"
    "add_library(libyara INTERFACE)" --> "retdec::deps::libyara"
    "retdec::deps::libyara" --> "target_include_directories(libyara ...)"
    "retdec::deps::libyara" --> "target_link_libraries(libyara ...)"
```
Sources: [deps/capstone/CMakeLists.txt:1-187](), [deps/yara/CMakeLists.txt:1-225]()

### Dependency Usage in RetDec

- **LLVM**: Used for IR generation and optimization. See [7.1] for details.
- **Capstone**: Used for disassembly and instruction translation. See [3.2].
- **YARA**: Used for pattern matching and tool detection. See [7.2], [6.2].
- **YaraMod**: Used for YARA rule parsing and manipulation.
- **Keystone**: Used for assembler support in development tools.
- **GoogleTest**: Used for unit testing.
- **ELFIO, TinyXML2, RapidJSON**: Used for file format parsing and serialization.

Sources: [deps/llvm/CMakeLists.txt:1-260](), [deps/capstone/CMakeLists.txt:1-187](), [deps/yara/CMakeLists.txt:1-225](), [deps/yaramod/CMakeLists.txt:1-144](), [deps/keystone/CMakeLists.txt:1-67](), [deps/googletest/CMakeLists.txt:1-131](), [deps/elfio/CMakeLists.txt:1-37](), [deps/tinyxml2/CMakeLists.txt:1-54](), [deps/rapidjson/CMakeLists.txt:1-43]()

## Enabling and Disabling Dependencies

Dependency enablement is controlled by CMake options in `cmake/options.cmake`. Enabling a component automatically enables its required dependencies.

### Diagram: CMake Option Dependency Resolution

```mermaid
flowchart TD
    "cmake/options.cmake" --> "RETDEC_ENABLE_ALL"
    "cmake/options.cmake" --> "RETDEC_ENABLE_<component>"
    "RETDEC_ENABLE_<component>" --> "RETDEC_ENABLE_<dependency>"
    "RETDEC_ENABLE_ALL" --> "RETDEC_ENABLE_<component>"
    "RETDEC_ENABLE_<dependency>" --> "cond_add_subdirectory(<dep>)"
    "cond_add_subdirectory(<dep>)" --> "deps/<dep>/CMakeLists.txt"
```
Sources: [cmake/options.cmake:1-529]()

Example:

```cmake
set_if_at_least_one_set(RETDEC_ENABLE_LLVM
    RETDEC_ENABLE_AR_EXTRACTOR
    RETDEC_ENABLE_BIN2LLVMIR
    RETDEC_ENABLE_CAPSTONE2LLVMIR
    RETDEC_ENABLE_DEMANGLER
    RETDEC_ENABLE_FILEFORMAT
    RETDEC_ENABLE_LLVM_SUPPORT
    RETDEC_ENABLE_LLVMIR_EMUL
    RETDEC_ENABLE_LLVMIR2HLL
    RETDEC_ENABLE_MACHO_EXTRACTOR
    RETDEC_ENABLE_CPDETECT
    RETDEC_ENABLE_DEBUGFORMAT)
```
Sources: [cmake/options.cmake:459-475]()

## Installation and Integration

After building, dependencies are installed to staging directories and integrated into the RetDec build via CMake interface libraries. This includes setting include directories, library paths, and exporting CMake targets.

### Diagram: Installation and Target Export

```mermaid
flowchart TD
    "Build Dependency" --> "add_library(<dep> INTERFACE)"
    "add_library(<dep> INTERFACE)" --> "target_include_directories(<dep> ...)"
    "add_library(<dep> INTERFACE)" --> "target_link_libraries(<dep> ...)"
    "add_library(<dep> INTERFACE)" --> "install(TARGETS <dep> ...)"
    "add_library(<dep> INTERFACE)" --> "install(EXPORT <dep>-targets ...)"
    "add_library(<dep> INTERFACE)" --> "install(FILES ...)"
```
Sources: [deps/llvm/CMakeLists.txt:172-259](), [deps/capstone/CMakeLists.txt:127-186](), [deps/yara/CMakeLists.txt:158-224]()

Example (Capstone):

```cmake
add_library(capstone INTERFACE)
add_library(retdec::deps::capstone ALIAS capstone)
add_dependencies(capstone capstone-project)

target_include_directories(capstone
    SYSTEM INTERFACE
        $<BUILD_INTERFACE:${source_dir}/arch>
        $<BUILD_INTERFACE:${CAPSTONE_INSTALL_DIR}/include>
        $<INSTALL_INTERFACE:${RETDEC_INSTALL_DEPS_INCLUDE_DIR}>
)

target_link_libraries(capstone INTERFACE
        $<BUILD_INTERFACE:${CAPSTONE_LIB}>
        $<INSTALL_INTERFACE:retdec::deps::capstone-libs>
)
```
Sources: [deps/capstone/CMakeLists.txt:127-142]()

## Dependency Licenses

All third-party dependencies are tracked in `LICENSE-THIRD-PARTY`. This file lists each dependency and its license.

| Dependency         | License                        | Description                  |
|--------------------|-------------------------------|------------------------------|
| Capstone Engine    | BSD 3-Clause                  | Disassembly framework        |
| ELFIO              | MIT                           | ELF file format library      |
| Google Test        | BSD 3-Clause                  | Testing framework            |
| Keystone Engine    | GPLv2 with FOSS exception     | Assembler framework          |
| LLVM               | Apache 2.0 with LLVM exception| Compiler infrastructure      |
| RapidJSON          | MIT                           | JSON parser/generator        |
| TinyXML-2          | zlib                          | XML processing library       |
| YARA               | BSD 3-Clause                  | Pattern matching library     |
| yaramod            | MIT                           | YARA module library          |

Sources: [LICENSE-THIRD-PARTY:1-641]()

## Conclusion

RetDec's dependency management system is designed to provide a consistent, reproducible build environment across different platforms. It uses CMake's ExternalProject functionality to handle the download, configuration, build, and installation of external dependencies. This system supports both remote and local dependencies, making it flexible for development and debugging purposes.

The dependency system also includes mechanisms for enabling or disabling specific components and their dependencies, allowing users to customize their RetDec build based on their needs. Each dependency is properly integrated into the RetDec build system, with clear separation and proper license acknowledgment.

---

