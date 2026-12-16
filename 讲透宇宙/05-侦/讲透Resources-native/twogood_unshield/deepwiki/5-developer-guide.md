<!-- source: DeepWiki mcp.deepwiki.com · repo twogood/unshield · page 5 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)

</details>



This guide provides information for developers who want to build, test, or contribute to the unshield project. It covers the development environment setup, project structure, key workflows, and contribution guidelines.

For detailed information about the build system configuration, see [Build System](#5.1). For testing procedures and continuous integration, see [Testing and CI](#5.2). For information about external dependencies, see [Dependencies](#5.3).

## Project Structure Overview

The unshield project follows a standard C library structure with clear separation between the core library (`libunshield`) and command-line tools. The codebase is organized into distinct modules, each with specific responsibilities.

### Repository Layout

```mermaid
graph TD
    ROOT["unshield/"]
    SRC["src/"]
    LIB["lib/"]
    TEST["test/"]
    MAN["man/"]
    CMAKE["CMakeLists.txt"]
    GITHUB[".github/"]
    
    CLI["unshield.c"]
    DEOBF["unshield-deobfuscate.c"]
    
    LIBCORE["libunshield.c"]
    LIBHEADER["libunshield.h"]
    INTERNAL["internal.h"]
    CABFILE["cabfile.h"]
    COMPONENT["component.c"]
    DIRECTORY["directory.c"]
    FILE["file.c"]
    FILEGROUP["file_group.c"]
    HELPER["helper.c"]
    LOG["log.c"]
    MD5DIR["md5/"]
    
    TESTFILES["test_*.c"]
    WORKFLOWS["workflows/"]
    
    ROOT --> SRC
    ROOT --> LIB
    ROOT --> TEST
    ROOT --> MAN
    ROOT --> CMAKE
    ROOT --> GITHUB
    
    SRC --> CLI
    SRC --> DEOBF
    
    LIB --> LIBCORE
    LIB --> LIBHEADER
    LIB --> INTERNAL
    LIB --> CABFILE
    LIB --> COMPONENT
    LIB --> DIRECTORY
    LIB --> FILE
    LIB --> FILEGROUP
    LIB --> HELPER
    LIB --> LOG
    LIB --> MD5DIR
    
    TEST --> TESTFILES
    GITHUB --> WORKFLOWS
```

Sources: [lib/CMakeLists.txt:5-22]()

### Core Library Module Organization

The `libunshield` library is structured around functional modules, each handling specific aspects of InstallShield cabinet processing:

```mermaid
graph TD
    LIBUNSHIELD_H["libunshield.h<br/>Public API"]
    LIBUNSHIELD_C["libunshield.c<br/>Archive Management"]
    
    FILE_C["file.c<br/>File Extraction"]
    HELPER_C["helper.c<br/>I/O Utilities"]
    COMPONENT_C["component.c<br/>Component Management"]
    DIRECTORY_C["directory.c<br/>Directory Management"]
    FILE_GROUP_C["file_group.c<br/>File Group Management"]
    LOG_C["log.c<br/>Logging System"]
    
    INTERNAL_H["internal.h<br/>Internal Structures"]
    CABFILE_H["cabfile.h<br/>CAB Format Definitions"]
    
    LIBUNSHIELD_H --> LIBUNSHIELD_C
    LIBUNSHIELD_C --> FILE_C
    LIBUNSHIELD_C --> HELPER_C
    LIBUNSHIELD_C --> COMPONENT_C
    LIBUNSHIELD_C --> DIRECTORY_C
    LIBUNSHIELD_C --> FILE_GROUP_C
    
    FILE_C --> LOG_C
    HELPER_C --> LOG_C
    COMPONENT_C --> LOG_C
    DIRECTORY_C --> LOG_C
    FILE_GROUP_C --> LOG_C
    
    LIBUNSHIELD_C --> INTERNAL_H
    FILE_C --> INTERNAL_H
    HELPER_C --> INTERNAL_H
    COMPONENT_C --> INTERNAL_H
    DIRECTORY_C --> INTERNAL_H
    FILE_GROUP_C --> INTERNAL_H
    
    FILE_C --> CABFILE_H
    HELPER_C --> CABFILE_H
    LIBUNSHIELD_C --> CABFILE_H
```

Sources: [lib/CMakeLists.txt:5-22]()

## Development Environment Setup

### Prerequisites

The project requires a C compiler, CMake build system, and several dependencies. The build system automatically handles most dependency resolution.

### Required Tools

| Tool | Purpose | Version |
|------|---------|---------|
| CMake | Build system | 3.5+ |
| C Compiler | GCC, Clang, or MSVC | C99 compatible |
| ZLIB | Compression library | System package |
| OpenSSL | MD5 implementation (optional) | System package |

### Build Configuration

The build system supports multiple configuration options through CMake variables:

```mermaid
graph TD
    CMAKE_CMD["cmake"]
    BUILD_STATIC["BUILD_STATIC"]
    USE_OUR_OWN_MD5["USE_OUR_OWN_MD5"]
    
    STATIC_LIB["libunshield STATIC"]
    SHARED_LIB["libunshield SHARED"]
    
    INTERNAL_MD5["md5/ internal"]
    OPENSSL_MD5["OpenSSL::Crypto"]
    
    CMAKE_CMD --> BUILD_STATIC
    CMAKE_CMD --> USE_OUR_OWN_MD5
    
    BUILD_STATIC --> STATIC_LIB
    BUILD_STATIC --> SHARED_LIB
    
    USE_OUR_OWN_MD5 --> INTERNAL_MD5
    USE_OUR_OWN_MD5 --> OPENSSL_MD5
```

Sources: [lib/CMakeLists.txt:24-43]()

### Basic Build Commands

```bash
# Configure build
cmake -B build -S .

# Build all targets
cmake --build build

# Install library and tools
cmake --install build
```

## Key Development Workflows

### Library Development

When working on the core library, developers primarily interact with the source files in `lib/` and their corresponding headers. The library follows a modular design where each `.c` file implements a specific functional area.

### CMake Target Configuration

The build system defines the library through specific CMake variables and targets:

```mermaid
graph TD
    LIBUNSHIELD_HEADERS["LIBUNSHIELD_HEADERS<br/>Header Files"]
    LIBUNSHIELD_SOURCES["LIBUNSHIELD_SOURCES<br/>Source Files"]
    
    LIBUNSHIELD_TARGET["libunshield target"]
    
    ZLIB_DEP["ZLIB::ZLIB"]
    MD5_DEP["MD5 Implementation"]
    
    INCLUDE_DIRS["Include Directories"]
    COMPILE_DEFS["Compile Definitions"]
    
    LIBUNSHIELD_HEADERS --> LIBUNSHIELD_TARGET
    LIBUNSHIELD_SOURCES --> LIBUNSHIELD_TARGET
    
    ZLIB_DEP --> LIBUNSHIELD_TARGET
    MD5_DEP --> LIBUNSHIELD_TARGET
    
    LIBUNSHIELD_TARGET --> INCLUDE_DIRS
    LIBUNSHIELD_TARGET --> COMPILE_DEFS
```

Sources: [lib/CMakeLists.txt:5-37]()

### Testing Changes

The project includes comprehensive testing infrastructure. After making changes to library code, developers should run the test suite to ensure compatibility.

### Adding New Features

When adding new functionality:

1. **Header Files**: Update `libunshield.h` for public API changes
2. **Implementation**: Add or modify appropriate `.c` files in `lib/`
3. **Internal Structures**: Update `internal.h` if new data structures are needed
4. **Build System**: Modify `CMakeLists.txt` if new files are added
5. **Testing**: Add corresponding test cases

## Code Organization Patterns

### Header File Structure

The library uses a clear header hierarchy:

- `libunshield.h`: Public API exposed to users
- `internal.h`: Internal data structures and utilities
- `cabfile.h`: InstallShield cabinet format definitions
- `log.h`: Logging system interface

### Module Interdependencies

Each module in the library has specific dependencies and responsibilities:

| Module | Primary Function | Dependencies |
|--------|------------------|--------------|
| `libunshield.c` | Archive lifecycle management | `helper.c`, `component.c` |
| `file.c` | File extraction and decompression | `helper.c`, `log.c` |
| `helper.c` | I/O and utility functions | `log.c` |
| `component.c` | Component management | `log.c` |
| `directory.c` | Directory structure handling | `log.c` |
| `file_group.c` | File group management | `log.c` |

### Build System Integration

The CMake configuration automatically handles library compilation, dependency linking, and installation:

```mermaid
graph TD
    CMAKE_CONFIGURE["cmake configure"]
    
    STATIC_OPTION["BUILD_STATIC option"]
    MD5_OPTION["USE_OUR_OWN_MD5 option"]
    
    TARGET_CREATION["add_library()"]
    DEPENDENCIES["target_link_libraries()"]
    PROPERTIES["set_target_properties()"]
    INSTALLATION["install()"]
    
    CMAKE_CONFIGURE --> STATIC_OPTION
    CMAKE_CONFIGURE --> MD5_OPTION
    
    STATIC_OPTION --> TARGET_CREATION
    MD5_OPTION --> TARGET_CREATION
    
    TARGET_CREATION --> DEPENDENCIES
    DEPENDENCIES --> PROPERTIES
    PROPERTIES --> INSTALLATION
```

Sources: [lib/CMakeLists.txt:24-46]()

## Contributing Guidelines

### Code Style

The project follows standard C conventions with consistent formatting and naming patterns. Function names use the `unshield_` prefix for public API functions.

### Submission Process

1. **Fork and Clone**: Create a personal fork of the repository
2. **Feature Branch**: Create a branch for your changes
3. **Implementation**: Make changes following existing code patterns
4. **Testing**: Ensure all tests pass
5. **Documentation**: Update relevant documentation
6. **Pull Request**: Submit changes for review

### CI/CD Integration

The project uses GitHub Actions for continuous integration, automatically building and testing changes across multiple platforms and compiler configurations.

Sources: [lib/CMakeLists.txt:1-47]()

---

