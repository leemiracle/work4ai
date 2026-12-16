<!-- source: DeepWiki mcp.deepwiki.com · repo hedge-dev/XenonRecomp · page 2 Project Structure and Setup · fetched 2026-11-16 -->

# Project Structure and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This document outlines the organization of the XenonRecomp project, explains the build system configuration, and provides instructions for setting up the development environment. For information about the recompilation process itself, see [Recompilation System](#3).

## Project Organization

The XenonRecomp project is structured as a collection of specialized components that work together to provide Xbox 360 code recompilation capabilities:

```mermaid
graph TD
    subgraph "Project Structure"
        Root["Repository Root"]
        XR["XenonRecomp/"]
        XA["XenonAnalyse/"]
        XU["XenonUtils/"]
        XT["XenonTests/"]
        TP["thirdparty/"]
        
        Root --> XR
        Root --> XA
        Root --> XU
        Root --> XT
        Root --> TP
        
        subgraph "Third-Party Dependencies"
            TP --> xxHash["xxHash"]
            TP --> FMT["fmt"]
            TP --> TOML["tomlplusplus"]
            TP --> MSPACK["libmspack"]
            TP --> AES["tiny-AES-c"]
        end
    end
```

The project is divided into several key components:

- **XenonRecomp**: The core recompiler that transforms PowerPC instructions to C++
- **XenonAnalyse**: A tool for analyzing Xbox 360 executables to detect jump tables
- **XenonUtils**: Common utilities shared between components, particularly for XEX file handling
- **XenonTests**: Test suite for validating functionality (only included in top-level builds)
- **thirdparty**: External libraries and dependencies used by the project

Sources: [CMakeLists.txt:17-29](), [.gitmodules:1-15]()

## Build System

XenonRecomp uses CMake as its build system, providing cross-platform build support and dependency management.

```mermaid
graph TD
    subgraph "Build Process"
        CMake["CMake Configuration"]
        TP_Build["Third-party Libraries Build"]
        XU_Build["XenonUtils Build"]
        XA_Build["XenonAnalyse Build"]
        XR_Build["XenonRecomp Build"]
        Tests["XenonTests Build<br/>(Optional)"]
        
        CMake --> TP_Build
        TP_Build --> XU_Build
        XU_Build --> XA_Build
        XU_Build --> XR_Build
        XA_Build --> Tests
        XR_Build --> Tests
    end
```

### CMake Configuration

The project uses a multi-component CMake setup with the following key configurations:

- CMake minimum version: 3.20
- C++ standard: C++17
- Static library builds (no DLLs/shared objects)
- MSVC-specific optimizations including hot reload support
- Multi-threaded runtime libraries

The main CMakeLists.txt file defines the overall project structure, while each component has its own CMakeLists.txt file that defines specific build requirements.

Sources: [CMakeLists.txt:1-15]()

### Build Hierarchy

The build process follows a specific order to ensure dependencies are built first:

1. Third-party libraries are built first
2. XenonUtils is built next (as it's needed by other components)
3. XenonAnalyse and XenonRecomp are built in parallel
4. XenonTests is built only for top-level projects

Sources: [CMakeLists.txt:16-30]()

## Dependencies

XenonRecomp relies on several third-party libraries, managed as Git submodules:

| Library | Purpose | Location |
|---------|---------|----------|
| xxHash | Fast hashing algorithm | thirdparty/xxHash |
| fmt | Modern string formatting | thirdparty/fmt |
| tomlplusplus | TOML configuration parsing | thirdparty/tomlplusplus |
| libmspack | LZX decompression for XEX files | thirdparty/libmspack |
| tiny-AES-c | AES decryption for XEX files | thirdparty/tiny-AES-c |

These dependencies are automatically downloaded and built when building the project through Git submodules. To initialize and update the submodules, run:

```
git submodule update --init --recursive
```

Sources: [.gitmodules:1-15]()

## Cross-Platform Support

XenonRecomp is designed to work across different operating systems, with platform-specific implementations where necessary.

### Memory-Mapped File Implementation

The `MemoryMappedFile` class demonstrates this cross-platform approach:

```mermaid
graph TD
    subgraph "Memory-Mapped File Class"
        MMF["MemoryMappedFile"]
        
        subgraph "Windows Implementation"
            Win_Handle["fileHandle: HANDLE"]
            Win_Mapping["fileMappingHandle: HANDLE"]
            Win_View["fileView: LPVOID"]
            Win_Size["fileSize: LARGE_INTEGER"]
            
            Win_Open["open() - Uses:<br/>CreateFileW<br/>GetFileSizeEx<br/>CreateFileMappingW<br/>MapViewOfFile"]
            Win_Close["close() - Uses:<br/>UnmapViewOfFile<br/>CloseHandle"]
        end
        
        subgraph "POSIX Implementation"
            POSIX_Handle["fileHandle: int"]
            POSIX_View["fileView: void*"]
            POSIX_Size["fileSize: off_t"]
            
            POSIX_Open["open() - Uses:<br/>open<br/>lseek<br/>mmap"]
            POSIX_Close["close() - Uses:<br/>munmap<br/>close"]
        end
        
        MMF --> Win_Handle
        MMF --> Win_Mapping
        MMF --> Win_View
        MMF --> Win_Size
        MMF --> POSIX_Handle
        MMF --> POSIX_View
        MMF --> POSIX_Size
        
        MMF --> Win_Open
        MMF --> Win_Close
        MMF --> POSIX_Open
        MMF --> POSIX_Close
    end
```

The implementation uses preprocessor directives to select platform-specific code:
- On Windows, the Win32 API (`CreateFileW`, `CreateFileMappingW`, etc.) is used
- On POSIX systems (Linux, macOS, etc.), standard POSIX functions (`open`, `mmap`, etc.) are used

This approach provides a consistent interface for memory mapping files, which is important for efficiently processing large XEX files.

Sources: [XenonUtils/memory_mapped_file.h:1-33](), [XenonUtils/memory_mapped_file.cpp:1-170]()

## Development Environment Setup

### Prerequisites

To build and work with XenonRecomp, you'll need:

1. A C++17 compatible compiler:
   - Visual Studio 2019 or newer (Windows)
   - GCC 7+ or Clang 5+ (Linux/macOS)

2. CMake 3.20 or newer

3. Git (for managing submodules)

### Setup Steps

1. Clone the repository:
   ```
   git clone https://github.com/hedge-dev/XenonRecomp
   cd XenonRecomp
   ```

2. Initialize the submodules:
   ```
   git submodule update --init --recursive
   ```

3. Create a build directory:
   ```
   mkdir build
   cd build
   ```

4. Configure with CMake:
   ```
   cmake ..
   ```

5. Build the project:
   - On Windows with Visual Studio:
     ```
     cmake --build . --config Release
     ```
   - On Linux/macOS:
     ```
     cmake --build . -j$(nproc)
     ```

### Code Style

The project uses a consistent code style defined in the `.editorconfig` file:

- UTF-8 encoding
- 4-space indentation
- Unix-style line endings (LF)
- Files end with a newline

Sources: [.editorconfig:1-11]()

## Integration with Build Systems

XenonRecomp is designed to be easily integrated into other projects. You can include it as a subdirectory in your CMake project:

```cmake
add_subdirectory(path/to/XenonRecomp)
target_link_libraries(your_target XenonRecomp)
```

This will make the XenonRecomp libraries available to your project without building the tests.

Sources: [CMakeLists.txt:27-30]()

---

