<!-- source: DeepWiki mcp.deepwiki.com · repo illera88/Ponce · page 7 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-linux.yml](.github/workflows/ci-linux.yml)
- [.github/workflows/ci-macos.yml](.github/workflows/ci-macos.yml)
- [.github/workflows/ci-windows.yml](.github/workflows/ci-windows.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/misc/building.md](docs/misc/building.md)
- [docs/misc/faq.md](docs/misc/faq.md)
- [docs/misc/ponce-limitations.md](docs/misc/ponce-limitations.md)

</details>



This document covers Ponce's build system architecture, including the CMake configuration, dependency management, continuous integration pipeline, and platform-specific build requirements. The build system supports cross-platform compilation for Windows, macOS, and Linux with multiple IDA SDK versions.

For information about installation and basic configuration, see [Getting Started](#2). For development-specific topics, see [Development and Troubleshooting](#8).

## Overview

Ponce uses CMake as its primary build system with vcpkg for dependency management and GitHub Actions for automated builds. The build system supports multiple IDA Pro SDK versions (7.0 through 8.1) and generates both 32-bit and 64-bit plugin binaries for each supported platform.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Source Control"
        GitHub["GitHub Repository<br/>illera88/Ponce"]
        Submodules["Git Submodules"]
    end
    
    subgraph "Build Configuration"
        CMakeLists["CMakeLists.txt<br/>Main build configuration"]
        VcpkgManifest["vcpkg.json<br/>Dependency manifest"]
        BuildOptions["Build Options<br/>-DBUILD_HEXRAYS_SUPPORT<br/>-DSTATICLIB<br/>-DIDASDK_ROOT_DIR"]
    end
    
    subgraph "Dependencies"
        TritonFramework["triton::triton<br/>Symbolic execution engine"]
        IDASdk["IDA SDK<br/>Multiple versions<br/>7.0 - 8.1"]
        HexRaysSDK["Hex-Rays SDK<br/>hexrays.hpp<br/>Optional"]
        Z3Solver["Z3 SMT Solver<br/>Via Triton dependency"]
    end
    
    subgraph "Build Targets"
        Ponce32["Ponce<br/>32-bit IDA plugin"]
        Ponce64["Ponce64<br/>64-bit IDA plugin"]
        Examples["Examples<br/>crackme_hash<br/>crackme_xor<br/>fread_SAGE<br/>long_time_to_solve"]
    end
    
    subgraph "Output Artifacts"
        WindowsDLL["Ponce.dll / Ponce64.dll<br/>Windows plugins"]
        LinuxSO["Ponce.so / Ponce64.so<br/>Linux plugins"]
        MacOSDylib["Ponce.dylib / Ponce64.dylib<br/>macOS plugins"]
        DebugSymbols["PDB files<br/>Windows debug symbols"]
    end
    
    GitHub --> CMakeLists
    CMakeLists --> BuildOptions
    CMakeLists --> TritonFramework
    CMakeLists --> IDASdk
    CMakeLists --> HexRaysSDK
    BuildOptions --> Ponce32
    BuildOptions --> Ponce64
    BuildOptions --> Examples
    Ponce32 --> WindowsDLL
    Ponce32 --> LinuxSO
    Ponce32 --> MacOSDylib
    Ponce64 --> WindowsDLL
    Ponce64 --> LinuxSO
    Ponce64 --> MacOSDylib
    Ponce32 --> DebugSymbols
    Ponce64 --> DebugSymbols
```

Sources: [CMakeLists.txt:1-207](), [.github/workflows/ci-windows.yml:1-98](), [.github/workflows/ci-macos.yml:1-195](), [.github/workflows/ci-linux.yml:1-195]()

## CMake Build Configuration

The primary build configuration is defined in `CMakeLists.txt`, which sets up a modern CMake project with C++17 standard requirements and cross-platform support. The build system creates two main targets: `Ponce` for 32-bit EA and `Ponce64` for 64-bit EA.

### Core Build Targets

| Target | Description | Preprocessor Definitions |
|--------|-------------|--------------------------|
| `Ponce` | 32-bit IDA plugin | `__X64__`, `__IDP__` |
| `Ponce64` | 64-bit IDA plugin | `__X64__`, `__IDP__`, `__EA64__` |

The build system automatically detects the target platform and applies appropriate compiler flags and library linking:

**CMake Target Configuration**

```mermaid
graph LR
    subgraph "Source Files"
        SourceGlob["file(GLOB PONCE_SOURCE_FILES src/*.cpp)"]
        HeaderGlob["file(GLOB PONCE_HEADER_FILES src/*.hpp)"]
    end
    
    subgraph "Build Targets"
        PonceTarget["add_library(Ponce SHARED)"]
        Ponce64Target["add_library(Ponce64 SHARED)"]
    end
    
    subgraph "Dependencies"
        TritonLink["target_link_libraries(triton::triton)"]
        IDASdkLink["IDA SDK Libraries<br/>idasdk_ea32<br/>idasdk_ea64"]
    end
    
    subgraph "Platform Definitions"
        WindowsDefs["__NT__<br/>Windows specific"]
        MacOSDefs["__MAC__<br/>USE_DANGEROUS_FUNCTIONS<br/>USE_STANDARD_FILE_FUNCTIONS"]
        LinuxDefs["__LINUX__<br/>USE_DANGEROUS_FUNCTIONS"]
    end
    
    SourceGlob --> PonceTarget
    HeaderGlob --> PonceTarget
    SourceGlob --> Ponce64Target
    HeaderGlob --> Ponce64Target
    
    PonceTarget --> TritonLink
    Ponce64Target --> TritonLink
    PonceTarget --> IDASdkLink
    Ponce64Target --> IDASdkLink
    
    PonceTarget --> WindowsDefs
    PonceTarget --> MacOSDefs
    PonceTarget --> LinuxDefs
    Ponce64Target --> WindowsDefs
    Ponce64Target --> MacOSDefs
    Ponce64Target --> LinuxDefs
```

Sources: [CMakeLists.txt:24-33](), [CMakeLists.txt:114-133](), [CMakeLists.txt:135-163]()

### Dependency Management

The build system requires several key dependencies:

1. **IDA SDK**: Specified via `IDASDK_ROOT_DIR` cache variable
2. **Triton Framework**: Located via `find_package(triton CONFIG REQUIRED)`
3. **Hex-Rays SDK** (optional): Found via `find_file(HEXRAYS_PATH hexrays.hpp)`

Platform-specific library paths are automatically resolved:

```cpp
// Windows
set(idasdk_ea32 "${IDASDK_ROOT_DIR}/lib/x64_win_vc_32/ida.lib")
set(idasdk_ea64 "${IDASDK_ROOT_DIR}/lib/x64_win_vc_64/ida.lib")

// macOS
set(idasdk_ea32 "${IDASDK_ROOT_DIR}/lib/x64_mac_gcc_32/libida.dylib")
set(idasdk_ea64 "${IDASDK_ROOT_DIR}/lib/x64_mac_gcc_64/libida64.dylib")

// Linux
set(idasdk_ea32 "${IDASDK_ROOT_DIR}/lib/x64_linux_gcc_32/libida.so")
set(idasdk_ea64 "${IDASDK_ROOT_DIR}/lib/x64_linux_gcc_64/libida64.so")
```

Sources: [CMakeLists.txt:38-60](), [CMakeLists.txt:75-76](), [CMakeLists.txt:100-108]()

## Platform-Specific Configurations

### Windows Configuration

Windows builds use Visual Studio 2019 with static runtime linking and MSVC-specific optimizations:

- **Runtime Library**: `MultiThreaded` (static)
- **Parallel Compilation**: `/MP` flag enabled
- **Output Extension**: `.dll`
- **Debug Symbols**: `.pdb` files generated

### macOS Configuration

macOS builds support both GCC and Clang compilers with specific optimizations:

- **Dead Code Stripping**: `-dead_strip` linker flag
- **Output Extension**: `.dylib`
- **Library Prefix**: Removed via `SET_TARGET_PROPERTIES(PREFIX "")`
- **Compiler Selection**: Automatic based on `USE_CLANG` option

### Linux Configuration

Linux builds include function and data section optimization:

- **Compiler Flags**: `-ffunction-sections -fdata-sections`
- **Linker Flags**: `-s -Wl,--gc-sections` for release builds
- **Output Extension**: `.so`
- **Position Independent Code**: Disabled via `CMAKE_POSITION_INDEPENDENT_CODE OFF`

Sources: [CMakeLists.txt:135-163](), [CMakeLists.txt:167-180]()

## Continuous Integration Pipeline

The CI/CD pipeline uses GitHub Actions with three platform-specific workflows that build Ponce for multiple IDA SDK versions simultaneously.

**CI/CD Workflow Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        PushEvent["git push<br/>Any branch"]
        PREvent["Pull Request<br/>Any target branch"]
        ReleaseEvent["GitHub Release<br/>created event"]
    end
    
    subgraph "Platform Workflows"
        WindowsCI[".github/workflows/ci-windows.yml<br/>windows-2019<br/>Visual Studio 16 2019"]
        MacOSCI[".github/workflows/ci-macos.yml<br/>macos-latest<br/>GCC/Clang"]
        LinuxCI[".github/workflows/ci-linux.yml<br/>ubuntu-latest<br/>GCC"]
    end
    
    subgraph "Build Process"
        VcpkgInstall["vcpkg install triton<br/>--triplet x64-windows-static"]
        SDKClone["git clone IDA-SDKs<br/>illera88/IDA-SDKs"]
        SDKExtract["Extract SDK versions<br/>idasdk70.zip - idasdk81.zip"]
        MultiSDKBuild["Build for all SDKs<br/>cmake -S . -B build_x64_X.Y<br/>cmake --build --config Release"]
    end
    
    subgraph "Artifacts"
        WindowsArtifacts["Ponce.dll<br/>Ponce64.dll<br/>build_x64_*/Release/"]
        MacOSArtifacts["Ponce.dylib<br/>Ponce64.dylib<br/>build_x64_*/"]
        LinuxArtifacts["Ponce.so<br/>Ponce64.so<br/>build_x64_*/"]
    end
    
    subgraph "Release Packaging"
        DownloadArtifacts["Download all artifacts<br/>actions/download-artifact@v2"]
        CreateZip["zip -r ponce-$VERSION-$PLATFORM.zip"]
        UploadRelease["actions/upload-release-asset@v1<br/>Attach to GitHub release"]
    end
    
    PushEvent --> WindowsCI
    PushEvent --> MacOSCI
    PushEvent --> LinuxCI
    PREvent --> WindowsCI
    PREvent --> MacOSCI
    PREvent --> LinuxCI
    ReleaseEvent --> WindowsCI
    ReleaseEvent --> MacOSCI
    ReleaseEvent --> LinuxCI
    
    WindowsCI --> VcpkgInstall
    MacOSCI --> VcpkgInstall
    LinuxCI --> VcpkgInstall
    
    VcpkgInstall --> SDKClone
    SDKClone --> SDKExtract
    SDKExtract --> MultiSDKBuild
    
    MultiSDKBuild --> WindowsArtifacts
    MultiSDKBuild --> MacOSArtifacts
    MultiSDKBuild --> LinuxArtifacts
    
    ReleaseEvent --> DownloadArtifacts
    DownloadArtifacts --> CreateZip
    CreateZip --> UploadRelease
```

Sources: [.github/workflows/ci-windows.yml:1-98](), [.github/workflows/ci-macos.yml:1-195](), [.github/workflows/ci-linux.yml:1-195]()

### Multi-SDK Build Strategy

Each CI workflow automatically detects and builds against all available IDA SDK versions:

```bash
# Extract SDK versions from zip files
for f in idasdk*.zip; do
  if [[ "$f" =~ idasdk([0-9])([0-9])\.zip ]]; then
    major="${BASH_REMATCH[1]}"
    minor="${BASH_REMATCH[2]}"
    versions+=("${major}.${minor}")
    # Build for each version
    cmake -S . -B build_x64_${major}.${minor} \
      -DIDASDK_ROOT_DIR="./idasdk${major}${minor}" \
      -DSTATICLIB=ON -DCMAKE_BUILD_TYPE=Release
  fi
done
```

This approach ensures compatibility across IDA Pro versions 7.0 through 8.1 without manual configuration.

Sources: [.github/workflows/ci-windows.yml:26-56](), [.github/workflows/ci-macos.yml:21-54](), [.github/workflows/ci-linux.yml:21-54]()

## Build Options and Configuration

### Key CMake Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_EXAMPLES` | `ON` | Build example executables |
| `BUILD_HEXRAYS_SUPPORT` | `ON` | Enable Hex-Rays decompiler integration |
| `STATICLIB` | `OFF` | Use static runtime libraries |
| `IDASDK_ROOT_DIR` | Required | Path to extracted IDA SDK |
| `IDA_INSTALLED_DIR` | Optional | Auto-copy plugins to IDA installation |

### Example Build Commands

**Windows (Visual Studio)**:
```bash
cmake -S . -B build -DIDASDK_ROOT_DIR="./idasdk80" -DSTATICLIB=ON \
  -DCMAKE_BUILD_TYPE=Release -G "Visual Studio 16 2019" -A x64 \
  -DVCPKG_TARGET_TRIPLET="x64-windows-static" \
  -DCMAKE_TOOLCHAIN_FILE="$VCPKG_INSTALLATION_ROOT/scripts/buildsystems/vcpkg.cmake"
cmake --build build --config Release --parallel 2
```

**macOS/Linux**:
```bash
cmake -S . -B build -DIDASDK_ROOT_DIR="./idasdk80" -DSTATICLIB=ON \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE="$VCPKG_INSTALLATION_ROOT/scripts/buildsystems/vcpkg.cmake"
cmake --build build --config Release --parallel 2
```

Sources: [CMakeLists.txt:8-11](), [.github/workflows/ci-windows.yml:53-54](), [.github/workflows/ci-macos.yml:52-53]()

### Post-Build Processing

The build system includes several post-build steps:

1. **Symbol Stripping** (Linux/macOS): Uses `strip -S` for release builds
2. **Automatic Installation**: Copies plugins to IDA installation directory if `IDA_INSTALLED_DIR` is set
3. **Debug Symbol Handling**: Copies `.pdb` files on Windows for debugging support

Sources: [CMakeLists.txt:167-206]()

## Advanced Build Features

### Example Projects

When `BUILD_EXAMPLES` is enabled, the build system compiles several demonstration programs:

- `crackme_hash`: Hash-based crackme example
- `crackme_xor`: XOR-based crackme example  
- `fread_SAGE`: File reading with SAGE technique
- `long_time_to_solve`: Performance testing example

These examples are organized in Visual Studio folders for better project management.

### Hex-Rays Integration

The optional Hex-Rays support requires `hexrays.hpp` to be present in the IDA SDK include directory. When enabled, it adds `BUILD_HEXRAYS_SUPPORT` preprocessor definition to both build targets.

Sources: [CMakeLists.txt:78-108]()

---

